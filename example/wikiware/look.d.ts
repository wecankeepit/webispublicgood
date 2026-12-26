export type Words = 'controls' | 'public' | 'all';
export type Measures = Map<Element, { ok: boolean; partly: boolean; y: number | null; whole: boolean; away: boolean; see: number; size: number; small: boolean; ink: number }>;
export const CONTROLS: string;
export function safeRules(text: string, options?: { protect?: string[] | null }): { css: string; refused: string[] };
export function lineOf(el: Element, words?: Words, most?: number): string;
export function outline(options?: { host?: Element | null; words?: Words; closed?: string; theme?: string }): string;
export function measure(elements: Iterable<Element>, host?: Element | null): Measures;
export function lost(before: Measures, after: Measures, options?: { firm?: boolean; scroll?: boolean }): boolean;
export function inkOf(color: string): number[] | null;
