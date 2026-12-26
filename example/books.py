"""Asks Wikidata for well-known books and writes books.tsv: last name, year, English title, number of wiki pages.   books.py [HOW MANY]"""
import csv
import io
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Works with an author and pages in many languages, in slices, because one question may take a minute at most.
SLICES = [(100, 1000), (70, 99), (55, 69), (45, 54), (38, 44), (33, 37), (29, 32), (26, 28), (24, 25)]
# A name may stand under "mul" (all languages) instead of "en", as Jane Austen's does. Authors must be people (Homer: "existence is disputed";
# the Strugatskys: "sibling duo"), which leaves out laws and websites.
ASK = """SELECT ?book (MAX(?links) AS ?pages) (MIN(?p) AS ?published) (MIN(?i) AS ?begun) (GROUP_CONCAT(DISTINCT ?tt; separator="|") AS ?titles)
 (GROUP_CONCAT(DISTINCT ?w; separator="|") AS ?authors) (GROUP_CONCAT(DISTINCT ?l; separator="|") AS ?languages)
 (GROUP_CONCAT(DISTINCT ?k; separator="|") AS ?kinds) WHERE {
 ?book wikibase:sitelinks ?links . hint:Prior hint:rangeSafe true . FILTER(?links >= %d && ?links <= %d)
 ?book wdt:P50 ?who .
 { ?book rdfs:label ?t . FILTER(LANG(?t) IN ("en", "mul")) BIND(CONCAT(LANG(?t), "~", ?t) AS ?tt) }
 UNION { ?who wikibase:sitelinks ?fame ; rdfs:label ?a . FILTER(LANG(?a) IN ("en", "mul")) FILTER EXISTS { VALUES ?person { wd:Q5 wd:Q21070568 wd:Q14073567 } ?who wdt:P31 ?person }
  OPTIONAL { ?who wdt:P734/rdfs:label ?f . FILTER(LANG(?f) IN ("en", "mul")) } OPTIONAL { ?who wdt:P103/rdfs:label ?n . FILTER(LANG(?n) = "en") }
  BIND(CONCAT(STR(?fame), "~", LANG(?a), "~", ?a, "~", COALESCE(?f, ""), "~", COALESCE(?n, "")) AS ?w) }
 UNION { ?book wdt:P577 ?when BIND(YEAR(?when) AS ?p) }
 UNION { ?book wdt:P571 ?made BIND(YEAR(?made) AS ?i) }
 UNION { ?book wdt:P407/rdfs:label ?l . FILTER(LANG(?l) = "en") }
 UNION { ?book wdt:P31/rdfs:label ?k . FILTER(LANG(?k) = "en") }
 UNION { ?book wdt:P7937/rdfs:label ?k . FILTER(LANG(?k) = "en") }
} GROUP BY ?book"""
# Kinds that make a work a book, then kinds that rule it out all the same (epics and collections are looked at first).
STILL_BOOKS = re.compile(r"(national |heroic )?epic( poem)?|(short story|poetry|essay|novella) collection|collection of (short stories|fairy tales|essays|poems)", re.I)
BOOKS = re.compile(r"book|novel|literary work|written work|\bplay\b|dramatic work|drama\b|prose|dialogue|treatise|encyclop|dictionary|reference work|"
                   r"philosophical work|religious text|chronicle|monograph|memoir|diary|textbook|atlas|Chinese classics|academic work|Gospel$", re.I)
NOT_BOOKS = re.compile(r"poem|short stor|song|article|speech|oration|harangue|sermon|quot|phrase|slogan|essay$|letter|epistle|series|trilogy|tetralogy|pentalogy|"
                       r"cycle|film|painting|manga|comic|graphic novel|fairy tale|folk tale|tale type|M[aä]rchen|short fiction|hymn|anthem|prayer|character|magazine|"
                       r"newspaper|journal|periodical|parable|fable$|lyrics|document|website|online|wiki|database|software|game|television|musical|ballet|opera|music|"
                       r"album|franchise|constitution|encyclical|bull$|edict|treaty|agreement|declaration|law$|legal|court|act of|executive order|directive|decree|"
                       r"theory|theme|concept|equation|paradox|artefact|artifact|inscription|tablet|map$|catalogue|part of a work|excerpt|episode|book of the Bible|"
                       r"announcement|telegram|report|creed|motto|company|project|forgery|hoax|serialized fiction|Erz[aä]hlung|soliloquy|group of", re.I)
# One of these exactly is a book, also when it came out in parts or is called a short story too. Not when it is a film or a comic as well.
SURELY = {"novel", "novella", "short novel", "three-volume novel", "play", "children's book", "treatise", "essay collection"}
OTHER_MEDIA = re.compile(r"film|manga|comic|graphic novel|television|game|musical|opera|website", re.I)
# Wikidata calls these poems, as it does The Raven, but they are books.
LONG_POEMS = {"Iliad", "Odyssey", "Aeneid", "Georgics", "Metamorphoses", "Works and Days", "Ramayana", "Masnavi", "Parzival", "The Song of Roland",
              "Le Roman de la Rose", "The Canterbury Tales", "Orlando Furioso", "Paradise Lost", "Pan Tadeusz", "Sir Gawain and the Green Knight"}
# Years that Wikidata has wrong, and a book that is not out (None).
YEARS = {"In Search of Lost Time": 1913, "The Witches": 1983, "The 100: A Ranking of the Most Influential Persons in History": 1978,
         "The Winds of Winter": None}
# By the title in the list: single tales and short texts that Wikidata calls books, and books whose author or year there is no use.
LEFT_OUT = {"hansel and gretel", "mother hulda", "rumplestiltskin", "the fisherman and his wife", "the golden goose", "the valiant little tailor",
            "the story of the youth who went forth to learn what fear was", "the wolf and the seven young goats", "town musicians of bremen",
            "the princess and the pea", "thumbelina", "the emperors new clothes", "the steadfast tin soldier", "the ugly duckling",
            "the little match girl", "the necklace", "letter from an unknown woman", "allegory of the cave", "theses on feuerbach", "dictatus papae",
            "answering the question what is enlightenment", "three character classic", "gesta hungarorum", "chronicon paschale", "cratylus"}
# Better names and years for a few, by the title in the list.
BETTER = {"encyclopédie": ("diderot", 1751), "encyclopædia britannica": ("smellie", 1768), "the black book of communism": ("courtois", 1997),
          "the guide for the perplexed": ("maimonides", 1190), "de administrando imperio": ("constantine", 950),
          "metaphysics": ("aristotle", -350), "politics": ("aristotle", -350)}
# Names whose first word is the one people look under, and Wikidata does not say so.
FIRST = {"Murasaki Shikibu", "Sei Shōnagon"}


def ask(low, high):
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": ASK % (low, high)})
    for again in range(4):
        try:
            req = urllib.request.Request(url, headers={"Accept": "text/csv", "User-Agent": "webispublicgood-example/1.0 (https://wecankeepit.org)"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode())))
        except OSError as e:
            print(f"  {low} to {high}: {e}, trying again", file=sys.stderr)
            time.sleep(20 * (again + 1))
    raise SystemExit("Wikidata did not answer")


def plain(s):
    """Small letters, no punctuation. Accents stay, as in the list itself."""
    s = re.sub(r"\s*\([^)]*\)$", "", unicodedata.normalize("NFC", s)).lower().replace("’", "'")
    return " ".join(re.findall(r"[^\W_]+", s.replace("'", "")))


def last_name(name, families, spanish):
    """The name a book is looked up under: Rowling and not the legal Murray, García Márquez whole, Pliny and not Elder."""
    if name in FIRST:
        return name.split()[0]
    name = re.sub(r"^(Pope|Saint|St\.|Dr\.) ", "", re.sub(r",.*| (the|of) .*| (Jr|Sr)\.?$", "", name))
    name = re.sub(r"( [IVX]+)+$", "", name)
    for f in sorted(filter(None, families), key=len, reverse=True):
        if name.endswith(" " + f) or name.startswith(f + " "):
            return re.sub(r"^(de la|de|von) ", "", f)
        if spanish and f" {f} " in name:
            return name[name.index(f" {f} ") + 1:]
    return name.split()[-1]


def line(row):
    titles = sorted(row["titles"].split("|"))
    title = titles[0].partition("~")[2]
    kinds = STILL_BOOKS.sub("book", row["kinds"])
    surely = title in LONG_POEMS or (SURELY & set(row["kinds"].split("|")) and not OTHER_MEDIA.search(kinds))
    if not row["authors"] or not (surely or (BOOKS.search(kinds) and not NOT_BOOKS.search(kinds))):
        return None
    # The first publication; for old works the writing, since "published" is then a later edition.
    published, begun = (int(row[k]) if row[k] else None for k in ("published", "begun"))
    year = begun if published is None or (begun is not None and begun < 1500) else published
    year = YEARS.get(title, year)
    if year is None or year > time.gmtime().tm_year:
        return None
    # The best-known author, by number of wiki pages, with every family name and first language Wikidata gives.
    who = [w.split("~") for w in row["authors"].split("|")]
    fame = max(int(w[0]) for w in who)
    who = sorted(w for w in who if int(w[0]) == fame)
    languages = [x for x in row["languages"].split("|") if x]
    family = last_name(who[0][2], {w[3] for w in who}, any("Spanish" in x for x in languages))
    title = plain(title)
    if not title or not plain(family) or who[0][2].lower() in ("anonymous", "various authors"):
        return None
    if languages and not any("English" in x for x in languages):
        own = [x for x in languages if x in {w[4] for w in who}] or languages
        title += f" ({min(own, key=len)[0].upper()}{min(own, key=len)[1:]})"
    return better((plain(family), year, title, int(row["pages"])))


def better(x):
    """The line with what is known better here, or None for one that is left out."""
    title = re.sub(r" \([A-Z][^()]*\)$", "", x[2])
    shown = re.sub(r"\((?:[^()]*[ -])?(Greek|Latin|Chinese|Japanese|Italian|Spanish|French|German)(?: language)?\)$", r"(\1)", x[2])   # Attic Greek is Greek here
    shown = shown.replace("(Beijing dialect)", "(Chinese)").replace(" (Uncoded language)", "")
    return None if title in LEFT_OUT else (*BETTER.get(title, x[:2]), shown, x[3])


def main(most):
    found = {}
    for low, high in SLICES:
        rows = ask(low, high)
        for row in rows:
            if (x := line(row)) and (x[0], x[2]) not in found:
                found[x[0], x[2]] = x
        print(f"{low} to {high} pages: {len(rows)} works, {len(found)} books so far", file=sys.stderr)
        if len(found) >= most:
            break
        time.sleep(2)
    best = sorted(sorted(found.values(), key=lambda x: -x[3])[:most], key=lambda x: (x[1], x[0], x[2]))
    with (HERE / "books.tsv").open("w", encoding="utf-8", newline="\n") as f:
        f.write("last name\tyear\ttitle\tpages\n")
        f.writelines("\t".join(map(str, x)) + "\n" for x in best)
    print(len(best), "books")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1200)
