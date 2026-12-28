import type { Block, DocTab, FtxtDocument } from './model';

type Loose = Record<string, unknown>;
type Item = Loose & { id: string };

const BREAKS = new Set(['pageBreak', 'columnBreak', 'sectionBreak']);
const COMPUTED: Record<string, string[]> = {
  field: ['result', 'error'], noteRef: ['n', 'text'], sequence: ['n', 'text'], crossRef: ['text'], citation: ['text'],
  toc: ['entries'], tableOfFigures: ['entries'], index: ['entries'], bibliography: ['entries'], notes: ['entries'],
};
const plain = (v: unknown): v is Loose => !!v && typeof v === 'object' && !Array.isArray(v);

export function alike(a: unknown, b: unknown): boolean {
  if (a === b) return true;
  if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((v, i) => alike(v, b[i]));
  if (!plain(a) || !plain(b)) return false;
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]);
  for (const k of keys) if (!alike(a[k], b[k])) return false;
  return true;
}

function keyed(v: unknown): v is Item[] {
  if (!Array.isArray(v) || !v.every((x) => plain(x) && typeof x.id === 'string' && !!x.id)) return false;
  return new Set((v as Item[]).map((x) => x.id)).size === v.length;
}

function mergeKeys<T>(base: Map<string, T>, mine: Map<string, T>, theirs: Map<string, T>, join: (b: T | undefined, m: T, t: T) => T, same: (a: T, b: T) => boolean): T[] {
  const out = new Map<string, T>();
  for (const [k, m] of mine) {
    const t = theirs.get(k), b = base.get(k);
    if (t !== undefined) out.set(k, same(m, t) ? m : join(b, m, t));
    else if (b === undefined || !same(b, m)) out.set(k, m);
  }
  const order = [...out.keys()];
  const known = [...theirs.keys()];
  known.forEach((k, i) => {
    if (out.has(k)) return;
    const b = base.get(k), t = theirs.get(k) as T;
    if (b !== undefined && same(b, t)) return;
    let at = 0;
    for (let j = i - 1; j >= 0; j--) { const p = order.indexOf(known[j]); if (p >= 0) { at = p + 1; break; } }
    out.set(k, t);
    order.splice(at, 0, k);
  });
  return order.map((k) => out.get(k) as T);
}

function merge(base: unknown, mine: unknown, theirs: unknown): unknown {
  if (alike(mine, theirs) || alike(base, theirs)) return mine;
  if (alike(base, mine)) return theirs;
  if (plain(mine) && plain(theirs)) {
    const from = plain(base) ? base : {};
    const out: Loose = {};
    for (const k of new Set([...Object.keys(mine), ...Object.keys(theirs)])) {
      const v = merge(from[k], mine[k], theirs[k]);
      if (v !== undefined) out[k] = v;
    }
    return out;
  }
  if (keyed(mine) && keyed(theirs)) {
    const map = (v: Item[]): Map<string, Item> => new Map(v.map((x) => [x.id, x]));
    return mergeKeys(keyed(base) ? map(base) : new Map<string, Item>(), map(mine), map(theirs), (b, m, t) => merge(b, m, t) as Item, alike);
  }
  return mine;
}

function blockMap(body: Block[]): Map<string, Block> | null {
  const out = new Map<string, Block>();
  let last = '';
  for (const b of body) {
    const next = (b as unknown as { next?: string }).next;
    const id = b.type === 'sectionBreak' && next ? `section:${next}` : BREAKS.has(b.type) ? `${b.type}:${last}` : b.id;
    if (!id || out.has(id)) return null;
    out.set(id, b);
    last = id;
  }
  return out;
}

function authored(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(authored);
  if (!plain(v)) return v;
  const skip = COMPUTED[String(v.type)] ?? [];
  return Object.fromEntries(Object.entries(v).filter(([k]) => !skip.includes(k)).map(([k, x]) => [k, authored(x)]));
}

const sameBlock = (a: Block, b: Block): boolean => a === b || (BREAKS.has(a.type) ? a.type === b.type : alike(a, b) || alike(authored(a), authored(b)));

function mergeBody(base: Block[], mine: Block[], theirs: Block[]): { body: Block[]; clash: boolean } {
  const b = blockMap(base), m = blockMap(mine), t = blockMap(theirs);
  if (!b || !m || !t) return { body: mine, clash: true };
  let clash = false;
  const body = mergeKeys(b, m, t, (was, own, other) => {
    if (was && sameBlock(was, own)) return other;
    if (!was || !sameBlock(was, other)) clash = true;
    return own;
  }, sameBlock);
  return { body, clash };
}

export interface Merged { doc: FtxtDocument; clash: boolean }

export function mergeDocuments(base: FtxtDocument, mine: FtxtDocument, theirs: FtxtDocument, live: string, written: (doc: FtxtDocument, tab: string) => Block[]): Merged {
  let clash = false;
  const bare = (d: FtxtDocument): Loose => ({ ...d, meta: { ...d.meta, modified: 0 }, tabs: d.tabs.map((t) => ({ ...t, body: null })) });
  const out = merge(bare(base), bare(mine), bare(theirs)) as unknown as FtxtDocument;
  const tab = (d: FtxtDocument, id: string): DocTab | undefined => d.tabs.find((t) => t.id === id);
  const left = (d: FtxtDocument, id: string): boolean => !!tab(base, id) && !tab(d, id);
  const changed = (d: FtxtDocument, id: string): boolean => { const t = tab(d, id), b = tab(base, id); return !!t && !!b && !alike(b.body, t.body) && !alike(written(base, id), written(d, id)); };
  const kept = [...out.tabs];
  for (const d of [mine, theirs]) for (const t of d.tabs) if (!kept.some((x) => x.id === t.id) && left(d === mine ? theirs : mine, t.id) && changed(d, t.id)) kept.push(t);
  const tabs = kept.map((t) => {
    const b = tab(base, t.id), m = tab(mine, t.id), o = tab(theirs, t.id);
    const own = (m ?? o)!.body;
    if (!m || !o || t.id === live || alike(m.body, o.body) || (b && alike(b.body, o.body))) return { ...t, body: own };
    if (b && alike(b.body, m.body)) return { ...t, body: o.body };
    const r = mergeBody(b ? written(base, t.id) : [], written(mine, t.id), written(theirs, t.id));
    const nameless = [...(b?.body ?? []), ...o.body].some((x) => !x.id && !BREAKS.has(x.type));
    clash ||= r.clash || nameless;
    return { ...t, body: r.body };
  });
  return { doc: { ...out, meta: { ...out.meta, modified: theirs.meta.modified }, tabs: tabs.length ? tabs : mine.tabs }, clash };
}
