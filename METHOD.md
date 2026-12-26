# How the list is made

This describes the method, not the code. The input is a very large pile of catalogue records: each has a title, usually a name and a year, often a language, and
describes one edition of something. The output is one line for each original work.

## What counts

Two questions decide about every record.

1. **Is this the content of a book that already exists?** Then it joins that book. Editions, translations, abridgments, single volumes and retellings for children all do.
2. **Is this the first time this content was put together as a book?** Then it is a new line. A sequel is new, and so is a book about another book.

What is neither is left out: a letter, a form, one issue of a magazine. The year is that of the earliest complete edition on record, not the year of writing.
A book without a named person stays in the list, without a name.

## The steps

```
records  = read(pile), keeping books only
entries  = group(records, by = (last name, plain title))        # exact, no model
for entry in entries:
    entry.english = the English title of one of its own editions
                    or translate(entry.title)
entries  = group(entries, by = (last name, plain english title)) # translations meet here

pairs    = for each entry, the few others most like it
           (shared rare words in title, name and notes; years and volume numbers may differ)
for a, b in pairs:
    p = same_work(a, b)                                          # small model, 0 to 1
    if p > 0.9 and nothing contradicts: join(a, b)
    if the titles carry different numbers: ask for more, p > 0.95

for work in works:
    work.year = earliest believable year of a complete edition
    work.line = last name, year, english title, (language when translated)
```

**Plain title** means small letters, no accents or punctuation, and no words about the edition, such as "2nd ed., revised".

**Translating.** Most titles are short, and short titles are hard: a title can be a name, or the known English title can differ from a literal translation. So a title that an English
edition already gives comes first. The rest is translated by models: hosted ones for part of it, small open translation models on ordinary home computers for the rest. The most
reprinted books get a second look, for the title that readers know.

**Same work or not.** Asking a large model about every pair would cost far too much. A large model judged a sample of pairs instead, and a small multilingual one learned from those
answers. It runs on a home graphics card and reads each pair as two short entries, in either order. On pairs kept aside, about 95 of 100 joins above the limit agreed with the large
model. It finds well under half of the hard duplicates: the limit is set so that it would rather leave two lines for one book than put two books on one line.

**Joining** makes groups: if A is B and B is C, all three are one book. That goes wrong when one link is wrong, so a group that also holds two entries the model finds clearly
different, or that grows too large, is taken apart and put together again from its surest pairs, and never across that difference. Entries more than 120 years apart aren't joined.

## What went wrong, and how it showed

- **Books went missing while every total was right.** Counting records before and after each step proves that none got lost on the way. It says nothing about those that were turned away
  at the door. Looking up a hundred and fifty famous books by hand found the gap at once.
- **A year in another calendar.** One edition dated 1347 for 1968 made a modern novel look medieval, and each half of the work left it to the other half. Such years are now
  found by how far they lie from those of the other editions.
- **An omnibus joins its contents.** One volume with two novels in it links both, and everything linked to either. Mixed lines like that are now found and split again.
- **Numbers are not decoration.** "Part 1" and "Part 2" look nearly alike to a model and are different books for a reader, except where they are volumes of one.
- **A model's answers are not a measure of themselves.** The 95 in 100 is agreement with another model, not with a librarian. Random samples of the joins are read as well.

## What it can't tell

The list is only as good as the catalogues: languages with few catalogued books have few lines. Some books still have two lines, some titles are translated clumsily, and
a few years are those of a later edition. The score says how much was catalogued, not how good a book is.
