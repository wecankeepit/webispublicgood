export type Provider = 'openrouter' | 'copilot' | 'plans';
export interface AccountState { signedIn: boolean; provider?: string; remaining?: number | null; limit?: number | null }
export interface OwnAccount<L = unknown> {
  readonly on: boolean;
  readonly busy: boolean;
  readonly using: string;
  readonly state: AccountState;
  readonly luggage: L | null;
  readonly expected: boolean;
  readonly line: { text: string; button: string };
  start(): Promise<void>;
  leave(provider: Provider, luggage?: L | null): Promise<void>;
  signOut(): Promise<void>;
  pass(): Promise<string>;
  spent(cost?: number | null): void;
  lost(): void;
}
export function ownAccount<L = unknown>(options: {
  label: string;
  copilot?: { clientId: string } | null;
  free?: boolean;
  back?: string | null;
  call?: ((what: string, body: object) => Promise<Record<string, unknown>>) | null;
  pages?: { openrouter?: string; copilot?: string };
  changed?: () => void;
  problem?: (words: string) => void;
}): OwnAccount<L>;
export function accountWindow(options: {
  copilot?: { clientId: string } | null;
  gateway?: { title: string; icon: string; lead?: string } | null;
  free?: boolean;
  pick: (provider: Provider) => void;
}): { open(): void; close(): void; host: HTMLElement };
