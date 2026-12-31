"""Builds the example site into example/dist: the page and its files from ../web, a line that says what this is, and the prompt box."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "web"))
import build  # noqa: E402

CODE = "https://github.com/wecankeepit/webispublicgood"
STYLE = """<style>
body{height:calc(100vh - var(--wikiware-room,0px));height:calc(100dvh - var(--wikiware-room,0px))}
#about{margin:4px 0 0;color:var(--dim);font-size:13px}#about a{color:inherit}
</style>"""
ICON = """<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Cpath \
d='M16 8C12 5 7 5 3 6v19c4-1 9-1 13 2 4-3 9-3 13-2V6c-4-1-9-1-13 2z' fill='%23fff' stroke='%23a33' stroke-width='2.5' stroke-linejoin='round'/%3E\
%3Cpath d='M16 8v19' stroke='%23a33' stroke-width='2.5'/%3E%3C/svg%3E">
"""


def rows(table):
    """As build.rows, from a plain file."""
    with open(table, encoding="utf-8") as f:
        next(f)
        for line in f:
            s, y, t, n = line.rstrip("\n").split("\t")
            yield s, int(y), t, build.score(int(n))


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def main():
    dist, site = HERE / "dist", json.loads((HERE / "site.json").read_text())
    shutil.rmtree(dist, ignore_errors=True)
    dist.mkdir()
    build.rows = rows
    build.PER = 50   # small files, because the marks on the line are only as exact as a file is short
    build.main(str(HERE / "books.tsv"), str(dist), 2)

    page = (dist / "index.html").read_text(encoding="utf-8")
    script = re.search(r"<script>\n(.*?)</script>", page, re.S)
    (dist / "list.js").write_text(script.group(1), encoding="utf-8")   # a file of its own, so that the page needs no permission for scripts inside it
    page = page.replace(script.group(0), '<script src="list.js"></script>' + ('\n<script type="module" src="page.js"></script>' if site["server"] else ""))
    page = once(page, "</head>", ICON + STYLE + "</head>")
    page = once(page, '<div id="say" role="status"></div>', '<div id="say" role="status"></div>\n<p id="about">An example: '
                f'well-known books from <a href="https://www.wikidata.org" target="_blank" rel="noopener">Wikidata</a>. The number after a book says how many wikis have a page about it. <a href="{CODE}" target="_blank" rel="noopener">How the list is made, and the code</a></p>')
    (dist / "index.html").write_text(page, encoding="utf-8")

    if site["server"]:
        page = once((HERE / "page.js").read_text(), "@SERVER@", site["server"])
        (dist / "page.js").write_text(once(page, "@GATEWAY@", "yes" if site.get("gateway") else ""))
        (dist / "wikiware").mkdir()
        for f in (HERE / "wikiware").glob("*.js"):
            shutil.copy(f, dist / "wikiware")
        # How the site came to be, for the question marks beside its parts.
        subprocess.run(["node", "functions/wikiware/story.js", "../annotations.json", "story.parts.json", "dist/story.json"], cwd=HERE, check=True)
    shutil.copy(HERE / "site.json", HERE / "functions" / "site.json")


if __name__ == "__main__":
    main()
