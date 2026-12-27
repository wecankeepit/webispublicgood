import type { Options, Box } from './box.js';
import type { ownAccount } from './account.js';
export function startSite(options: Omit<Options, 'site' | 'ask' | 'account'> & {
  /** The function's own address. */ server: string;
  mark?: string; site?: string; back?: string;
  copilot?: { clientId: string };
  /** BLOOMWINNOW of account.js, for the choice to ask one's own subscriptions. */ gateway?: { title: string; window: string; icon: string; lead?: string } | null;
  watch?: Record<string, unknown>;
}): Box & { own: ReturnType<typeof ownAccount> };
