/** The example's one function: the prompt box. */
const { onRequest } = require('firebase-functions/v2/https');
require('firebase-admin').initializeApp();

const site = require('./wikiware/site');
exports.webispublicgoodBox = onRequest(site.options, site.handler);
