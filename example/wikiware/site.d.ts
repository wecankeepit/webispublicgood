import type { Options, Box } from './box.js';
import type { ownAccount } from './account.js';
export function startSite(options: Omit<Options, 'site' | 'ask' | 'account'> & {
  /** The function's own address. */ server: string;
  mark?: string; site?: string; back?: string;
  copilot?: { clientId: string };
  /** BLOOMWINNOW of account.js, for the choice to ask one's own subscriptions. */ gateway?: { title: string; window: string; icon: string; lead?: string; needs?: string } | null;
  watch?: Record<string, unknown>;
  /** Called when the visitor's AI account changes. */ changed?: () => void;
}): Box & { own: ReturnType<typeof ownAccount>; /** Opens the window to pick an account. */ choose(): void };
