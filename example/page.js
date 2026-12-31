/** The shared prompt box at the foot of the example. The list never ends for a reader, so the answers open above the field instead of below it. */
import { startSite } from './wikiware/site.js';
import { BLOOMWINNOW } from './wikiware/account.js';

const gateway = '@GATEWAY@' ? BLOOMWINNOW : null;   // only for an address that Bloomwinnow knows, which is the case where site.json has a gateway
startSite({
  name: 'webispublicgood',
  server: '@SERVER@',
  tab: gateway?.tab,
  gateway,
  room: 'site',
  story: 'story.json',
  protect: ['#about'],
  suggestions: ['What are the oldest books here?', 'How do you tell two editions from two books?', 'Make the titles larger'],
});
