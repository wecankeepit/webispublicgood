# How the list is made

This describes the method, not the code. The input is a very large pile of catalogue records: each has a title, usually a name and a year, often a language, and
describes one edition of something. The output is one line for each original work.

It is written the way we would do it if we started again today, on home computers and an ordinary AI subscription. The first list took months and many detours to get here.
With what is below we would expect about a week.

## What counts

Two questions decide about every record.

1. **Is this the content of a book that already exists?** Then it joins that book. Editions, translations, abridgments, single volumes and retellings for children all do.
2. **Is this the first time this content was put together as a book?** Then it is a new line. A sequel is new, and so is a book about another book.

What is neither is left out: a letter, a form, one issue of a magazine. The year is that of the earliest complete edition on record, not the year of writing.
A book without a named person stays in the list, without a name.

## The steps

```
0. exam, before anything else
   famous = about 150 books everybody knows, looked up by name after every step
   judged = a few thousand pairs answered by the best model: easy ones, hard ones, random ones
   every step reports two numbers: wrong joins AND missed joins

1. read the pile once
   keep every field: all names, title, original title, year, pages, language, ISBN
   set nothing aside silently: count it, and say why

2. clean, then collapse
   names  = one form for each: scripts, spellings, surname first or last, no comma
   rows   = group(records, by = (name, plain title))                 # exact, no model

3. translate
   row.english = the English title of one of its own editions
                 or translate(row.title)

4. much printed authors
   for each of several thousand authors:
       a large model sorts the author's most catalogued rows into works
       a small one places the remaining rows into those works, or into none

5. candidates: for EVERY row, also those that arrive late
   pairs  = same title, about the same year, ANY author
          + same author, similar title
          + same original title
          + same ISBN                                                # not tried yet

6. judge, cheapest first
   labels = a large model answers a sample of pairs, from every period and every route
   small network on plain facts (pages, years, rare words, names)    # settles about two thirds
   small language model on home computers                            # settles most of the rest
   large model                                                       # only for unsure pairs of well-known books

7. join, the surest pairs first
   if p > 0.85 and nothing between the two groups was judged different: join
   if A = B and B = C: judge A and C as well
   a weakly tied row may leave a large group; its main row may not
   work.year = the earliest year that holds a real share, about a tenth, of its records
   work.line = last name, year, english title, (language when translated)

8. check the finished table, not the steps
   look up the famous books again
   search for the same author and title on two lines
   a large model judges random joins and random pairs left apart
   repair, build again, and only then publish
```

**Plain title** means small letters, no accents or punctuation, and no words about the edition, such as "2nd ed., revised".

**Translating.** Most titles are short, and short titles are hard: a title can be a name, or the known English title can differ from a literal translation. So a title that an English
edition already gives comes first. Models translate the rest: small open ones on home computers for most of it, hosted ones for the remainder, many titles in one plain request.

**Same work or not.** Asking a large model about every pair would cost far too much. It answers a sample instead, and small models learn from those answers. Agreement with the large
model, on pairs kept aside: about 97 of 100 direct joins are right, and about 95 of 100 where two rows meet only through a third.

## What we would do differently

- **Everything roughly, then better.** We spent months on the oldest books alone and on a separate list of their authors. A rough pass over the whole pile would have shown the real problems in days.
- **Measure what is missed.** Counting only wrong joins rewards never joining. One early step was right 92 times in 100 and found about one in six of the matches it should have.
- **Never require the last name to match.** A name written without a comma, or in another script, looks like another person. Those pairs were never compared, so no model could find them.
- **The large model is the teacher, not the worker.** One question for each record would have taken decades with free services. A small, well-chosen set of answers was enough to teach models that run at home.
- **Teach from the whole range.** At the same limit, a small model taught on old books found 54 of 100 duplicates in the exam. Taught again on all periods, it found 95.

## What went wrong, and how it showed

- **Books went missing while every total was right.** Counting records before and after each step proves that none got lost on the way. It says nothing about those that were turned away
  at the door. Looking up a hundred and fifty famous books by hand found the gap at once.
- **A side door.** Those missing books were then added at the end, after the comparison. So Alice in Wonderland stood in the list twice, once under its author's Chinese name.
- **A year in another calendar.** One edition dated 1347 for 1968 made a modern novel look medieval. More generally, one badly dated row can move a famous book by decades: hence the share of the records a year needs.
- **An omnibus joins its contents.** One volume with two novels in it links both, and everything linked to either. Mixed lines like that have to be found and split again.
- **A safeguard did harm.** A check that splits doubtful groups first threw the main editions of some of the best-known books out of their own groups. It showed only because the most catalogued lines were read afterwards.
- **Numbers are not decoration.** "Part 1" and "Part 2" look nearly alike to a model. They can be volumes of one work or two different books.
- **A model's answers are not a measure of themselves.** The 97 in 100 is agreement with another model, not with a librarian. Random samples of the joins are read as well.

## What it can't tell

The list is only as good as the catalogues: languages with few catalogued books have few lines. Some books still have two lines, mostly rare ones with little to compare. A few joins are wrong,
some titles are translated clumsily, and a few years are those of a later edition. The score says how much was catalogued, not how good a book is.
