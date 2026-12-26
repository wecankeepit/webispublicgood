/** Settings of the shared prompt box. What differs per host is in ../site.json, which make.py copies here. */
const site = require('./site.json');

module.exports = {
  site: { address: site.address, label: new URL(site.address).host, origins: [site.address], back: '/' },
  marks: { ip: 'webispublicgood-ip', work: 'webispublicgood', seal: 'webispublicgood-seal' },
  secrets: ['OPENROUTER_SEAL'],
  limits: site.limits,
  ...(site.gateway ? { gateway: site.gateway } : {}),
  copilot: { clientId: '' },
  web: { agent: 'webispublicgood-example/1.0 (https://wecankeepit.org)' },
  box: {
    // The sealing words are in functions/.env, not in Secret Manager.
    secrets: [],
    ...(site.database ? { database: site.database } : {}),
    ...(site.report ? { report: site.report } : {}),
    source: { repo: 'wecankeepit/webispublicgood', files: /^(README\.md|METHOD\.md|web\/[\w.]+|example\/(books\.(tsv|py)|make\.py|page\.js))$/ },
    about: `The site is the example of webispublicgood, a project that lists every original book by a human author once, however many editions and translations \
it has. This example holds about a thousand well-known books from Wikidata; the full list is not public. The code, and a description of how the full list is made \
(METHOD.md), are at github.com/wecankeepit/webispublicgood. Contact: ionoff.com@proton.me.

Each line has the author's last name, the year the book first appeared, its title in English, with the original language in brackets when it is a translation, and a \
score from 1 to 100. In this example the score comes from the number of Wikipedia languages and sister projects with a page on the book.

Parts of the page: the order (year, author, title), a field that goes to a year, name or title, the line under them that jumps to any place in the list, and the \
list itself. The page text holds only the lines on screen; all of them are in example/books.tsv, in order of year. You can't scroll or reorder the list \
yourself; say where the visitor finds it.`,
    look: 'Colors are variables on :root: --bg, --ink, --dim (quiet text), --line, --rubric (years and the place marker), --field. A line of the list is .r, with p for the text, em for the year and data for the score. The heading is h1.',
  },
};
