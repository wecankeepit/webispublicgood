# webispublicgood

Every original book by a human author, one line each, from the oldest to the newest: last name, year, title in English, and a number from 1 to 100.

Try it: [webispublicgood-wecankeepit.web.app](https://webispublicgood-wecankeepit.web.app), a small example with well-known books from Wikidata.

The same novel can stand in library catalogues thousands of times: every edition, translation, volume and reprint has a record of its own. This
project asks how many books people have really written. It folds all of those records into one line for each work, at the year the work first appears.

## What is in this copy

```
METHOD.md   how the list is made, in plain words and pseudocode
web/        the site: a page that opens a list of any length, and the program that prepares its files
example/    the small list, the program that asks Wikidata for it, and the prompt box at the foot of the page
```

The full list and the records it was made from are not in this copy, and neither is the code that made it: METHOD.md describes that part instead.

## How the site works

There is no database and no search server. `web/build.py` sorts the list three ways, by year, author and title, and cuts each into packed files of 5,000 lines.
Three short index files hold the first entry of every file. The page finds a place by halving: once in the index, once in the one file it then loads. So any
year, name or title in a list of any length is two small downloads away, and the whole site is plain files on any host.

    python3 web/build.py LIST.tsv.zst OUT      # needs zstd and sort; LIST has the columns last name, year, title, number
    python3 web/check.py LIST.tsv.zst OUT      # every line is in all three orders, once, and in order

The number in the last column becomes a score from 1 to 100 on a scale where every doubling counts the same.

## The example

    python3 example/make.py                    # builds example/dist from example/books.tsv
    python3 -m http.server -d example/dist     # then open localhost:8000
    python3 example/books.py                   # asks Wikidata for the list again

In the example the score comes from the number of Wikipedia languages and sister projects with a page on the book. The names, years and titles are Wikidata's,
which anyone may use freely (CC0). A few were corrected or left out by hand; `example/books.py` says which. Books with no named author, such as the Bible, and books
without a year in Wikidata, such as The Art of War, are missing from the example.

The prompt box asks and answers through the function in `example/functions`; `example/site.json` says where that is. Without it the page works, without the box.

## License

[CC0](LICENSE.md): do what you like with it.
