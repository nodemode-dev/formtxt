import { InputRule, inputRules, textblockTypeInputRule } from 'prosemirror-inputrules';
import { Plugin, PluginKey, type EditorState } from 'prosemirror-state';
import { Decoration, DecorationSet } from 'prosemirror-view';
import { schema } from './schema';

function newId(prefix = 'p_'): string {
  const a = new Uint8Array(6);
  crypto.getRandomValues(a);
  return prefix + Array.from(a, (b) => (b % 36).toString(36)).join('');
}

export const uniqueIds = new Plugin({
  appendTransaction(trs, _old, state) {
    if (!trs.some((t) => t.docChanged)) return null;
    const seen = new Set<string>();
    const tr = state.tr;
    let changed = false;
    state.doc.descendants((node, pos) => {
      if (node.type !== schema.nodes.paragraph && node.type !== schema.nodes.code_block && node.type !== schema.nodes.table && node.type !== schema.nodes.chart && node.type !== schema.nodes.diagram) return node.type.spec.tableRole !== undefined;
      const id = node.attrs.id as string | null;
      if (!id || seen.has(id)) { tr.setNodeMarkup(pos, undefined, { ...node.attrs, id: newId(node.type === schema.nodes.table ? 't_' : node.type === schema.nodes.chart ? 'c_' : node.type === schema.nodes.diagram ? 'g_' : 'p_') }); changed = true; }
      else seen.add(id);
      return node.type === schema.nodes.table;
    });
    return changed ? tr.setMeta('addToHistory', false) : null;
  },
});

const para = (attrs: Record<string, unknown>) => (state: EditorState, _m: RegExpMatchArray, start: number, end: number) => {
  const $s = state.doc.resolve(start);
  const node = $s.parent;
  if (node.type !== schema.nodes.paragraph) return null;
  return state.tr.delete(start, end).setNodeMarkup($s.before(), undefined, { ...node.attrs, ...attrs });
};

export const rules = inputRules({
  rules: [
    ...[1, 2, 3, 4, 5, 6].map((level) => new InputRule(new RegExp(`^#{${level}}\\s$`), para({ style: `Heading${level}` }))),
    new InputRule(/^[-*]\s$/, para({ list: 'bullet', level: 0 })),
    new InputRule(/^1[.)]\s$/, para({ list: 'number', level: 0 })),
    new InputRule(/^\[( |x)?\]\s$/, para({ list: 'check', level: 0, checked: false })),
    new InputRule(/^>\s$/, para({ style: 'Quote' })),
    textblockTypeInputRule(/^```$/, schema.nodes.code_block),
  ],
});

function headingLevel(node: { attrs: Record<string, unknown> }): number {
  const m = /^Heading([1-9])$/.exec(String(node.attrs.style ?? ''));
  return m ? Number(m[1]) : 0;
}

export const collapsePlugin = new Plugin({
  props: {
    decorations(state) {
      const decos: Decoration[] = [];
      let hideBelow = 0;
      state.doc.forEach((node, pos) => {
        const level = headingLevel(node);
        if (hideBelow && level && level <= hideBelow) hideBelow = 0;
        if (hideBelow) decos.push(Decoration.node(pos, pos + node.nodeSize, { class: 'ft-folded' }));
        else if (level && node.attrs.collapsed) hideBelow = level;
      });
      return decos.length ? DecorationSet.create(state.doc, decos) : null;
    },
  },
});

export interface FindState {
  query: string;
  regex: boolean;
  caseSensitive: boolean;
  matches: Match[];
  current: number;
  error: string;
  capped: boolean;
  ended: boolean;
}

export interface Match { from: number; to: number; hit: RegExpExecArray }

export const findKey = new PluginKey<FindState>('find');
const SHOWN_MATCHES = 5000;

export function findMatches(doc: EditorState['doc'], query: string, regex: boolean, caseSensitive: boolean, most = SHOWN_MATCHES): { matches: Match[]; error: string; capped: boolean } {
  const out: Match[] = [];
  let capped = false;
  if (!query) return { matches: out, error: '', capped };
  let re: RegExp;
  try {
    re = new RegExp(regex ? query : query.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), caseSensitive ? 'g' : 'gi');
  } catch (e) {
    return { matches: out, error: (e as Error).message, capped };
  }
  doc.descendants((node, pos) => {
    if (capped) return false;
    if (!node.isTextblock) return true;
    let text = '';
    const map: number[] = [];
    node.forEach((child, offset) => {
      const t = child.isText ? child.text ?? '' : '\n';
      for (let i = 0; i < t.length; i++) map.push(pos + 1 + offset + i);
      text += t;
    });
    re.lastIndex = 0;
    let m: RegExpExecArray | null;
    while ((m = re.exec(text))) {
      if (m[0].length === 0) { re.lastIndex++; continue; }
      if (out.length >= most) { capped = true; break; }
      out.push({ from: map[m.index], to: map[m.index + m[0].length - 1] + 1, hit: m });
    }
    return false;
  });
  return { matches: out, error: '', capped };
}

export function expandMatch(template: string, m: RegExpExecArray, code: boolean): string {
  const words = (v: string | undefined): string => (code ? v ?? '' : (v ?? '').replace(/\n/g, ''));
  return template.replace(/\$(\$|&|`|'|<[^>]*>|\d{1,2})/g, (all: string, k: string) => {
    if (k === '$') return '$';
    if (k === '&') return words(m[0]);
    if (k === '`') return words(m.input.slice(0, m.index));
    if (k === "'") return words(m.input.slice(m.index + m[0].length));
    if (k[0] === '<') return m.groups ? words(m.groups[k.slice(1, -1)]) : all;
    const n = Number(k);
    if (n > 0 && n < m.length) return words(m[n]);
    const one = Number(k[0]);
    return k.length === 2 && one > 0 && one < m.length ? words(m[one]) + k[1] : all;
  });
}

export const findPlugin = new Plugin<FindState>({
  key: findKey,
  state: {
    init: () => ({ query: '', regex: false, caseSensitive: false, matches: [], current: -1, error: '', capped: false, ended: false }),
    apply(tr, value, _old, state) {
      const meta = tr.getMeta(findKey) as (Partial<FindState> & { after?: number }) | undefined;
      if (!meta && !tr.docChanged) return value;
      const { after, ...set } = meta ?? {};
      const next = { ...value, ...set };
      const found = findMatches(state.doc, next.query, next.regex, next.caseSensitive);
      const at = value.matches[value.current];
      const from = after ?? (!meta && at ? tr.mapping.map(at.from, 1) : undefined);
      const later = from === undefined ? -1 : found.matches.findIndex((m) => m.from >= from);
      const ended = found.matches.length > 0 && (after !== undefined ? later < 0 : !meta && value.ended);
      const current = found.matches.length ? Math.min(Math.max(later < 0 ? next.current : later, 0), found.matches.length - 1) : -1;
      return { ...next, matches: found.matches, error: found.error, capped: found.capped, ended, current };
    },
  },
  props: {
    decorations(state) {
      const f = findKey.getState(state);
      if (!f || !f.matches.length) return null;
      return DecorationSet.create(state.doc, f.matches.map((m, i) => Decoration.inline(m.from, m.to, { class: i === f.current ? 'ft-find-hit is-current' : 'ft-find-hit' })));
    },
  },
});
