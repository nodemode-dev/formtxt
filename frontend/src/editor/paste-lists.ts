import { Fragment, Slice } from 'prosemirror-model';
import type { EditorView } from 'prosemirror-view';
import { type ListFmt, NUMBER_FORMATS, schema } from './schema';

const LISTS = new Set(['OL', 'UL']);
const WHOLE = new Set(['TABLE', 'PRE', 'HR', 'FIGURE']);
const BLOCKS = new Set(['P', 'DIV', 'SECTION', 'ARTICLE', 'BLOCKQUOTE', 'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'DL', 'DT', 'DD']);
const TYPE_FORMATS: Record<string, string> = { '1': 'decimal', a: 'lower-alpha', A: 'upper-alpha', i: 'lower-roman', I: 'upper-roman', 'lower-latin': 'lower-alpha', 'upper-latin': 'upper-alpha' };
const LEVEL_FORMATS = ['decimal', 'lower-alpha', 'lower-roman'];
const BREAKS = new Set(['page_break', 'column_break', 'section_break']);
const ROMAN: Record<string, number> = { i: 1, v: 5, x: 10, l: 50, c: 100, d: 500, m: 1000 };

function letters(text: string): number {
  return [...text.toLowerCase()].reduce((n, c) => n * 26 + c.charCodeAt(0) - 96, 0);
}

function roman(text: string): number {
  const v = [...text.toLowerCase()].map((c) => ROMAN[c] ?? 0);
  return v.reduce((n, x, i) => (x < (v[i + 1] ?? 0) ? n - x : n + x), 0);
}

class ListReader {
  private readonly counts: number[] = [];
  private readonly romans = new Map<string, boolean>();
  private last: Element | null = null;
  private near = false;
  private numbered = false;

  constructor(private readonly doc: Document) {}

  read(): void {
    for (const n of Array.from(this.doc.querySelectorAll<HTMLElement>('ol, ul, p[style*="mso-list"]'))) {
      if (n.parentElement?.closest('ol, ul')) continue;
      const word = n.nodeName === 'P' ? /mso-list:\s*l(\d+)\s+level(\d+)/i.exec(n.getAttribute('style') ?? '') : null;
      if (n.nodeName === 'P' && !word) continue;
      this.near = this.follows(n);
      if (!this.near) this.counts.length = 0;
      if (word) { this.wordItem(n, word[1], Number(word[2]) - 1); this.last = n; continue; }
      const out = this.items(n, 0);
      n.replaceWith(...out);
      this.last = out[out.length - 1] ?? this.last;
    }
  }

  private follows(n: Element): boolean {
    if (!this.last?.isConnected) return false;
    const between = this.doc.createRange();
    between.setStartAfter(this.last);
    between.setEndBefore(n);
    return !between.toString().trim();
  }

  private number(p: HTMLElement, level: number, value: number | null, fmt: ListFmt): void {
    const next = (this.counts[level] ?? 0) + 1;
    const n = value ?? next;
    const apart = !this.near && this.numbered && this.counts.length === 0;
    if (n !== next || apart) fmt.start = n;
    if (fmt.format === LEVEL_FORMATS[level % 3]) delete fmt.format;
    this.counts.length = Math.min(this.counts.length, level + 1);
    for (let i = this.counts.length; i < level; i++) this.counts[i] = 0;
    this.counts[level] = n;
    this.numbered = true;
    if (Object.keys(fmt).length) p.dataset.listFmt = JSON.stringify(fmt);
  }

  private place(p: HTMLElement, kind: string, level: number): void {
    p.dataset.list = kind;
    p.dataset.level = String(level);
    if (kind !== 'number') this.counts.length = Math.min(this.counts.length, level);
  }

  private wordItem(p: HTMLElement, list: string, at: number): void {
    const level = Math.max(0, Math.min(8, at));
    const mark = Array.from(p.querySelectorAll<HTMLElement>('[style*="mso-list"]')).find((s) => /mso-list:\s*ignore/i.test(s.getAttribute('style') ?? ''));
    const label = (mark?.textContent ?? '').replace(/[\s\u00a0]+/g, '');
    mark?.remove();
    const m = /^(\(?)(?:\d+\.)*(\d+|[a-z]{1,6}|[A-Z]{1,6})([.):]?)$/.exec(label);
    if (!m || (!m[3] && !/\d/.test(m[2]))) { this.place(p, 'bullet', level); return; }
    const [, open, value, close] = m;
    const fmt: ListFmt = {};
    let n = Number(value);
    if (/\d/.test(value)) fmt.format = value.length > 1 && value.startsWith('0') ? 'decimal-leading-zero' : 'decimal';
    else {
      const key = `${list}.${level}`;
      const isRoman = this.romans.get(key) ?? (/^[ivxlcdm]+$/i.test(value) && (value.length > 1 || value.toLowerCase() === 'i'));
      this.romans.set(key, isRoman);
      fmt.format = `${value === value.toLowerCase() ? 'lower' : 'upper'}-${isRoman ? 'roman' : 'alpha'}`;
      n = isRoman ? roman(value) : letters(value);
    }
    if (open) fmt.prefix = open;
    if (close !== '.') fmt.suffix = close;
    this.place(p, 'number', level);
    this.number(p, level, n, fmt);
  }

  private items(list: Element, level: number): Element[] {
    const out: Element[] = [];
    let first = true;
    for (const c of Array.from(list.children) as HTMLElement[]) {
      if (LISTS.has(c.nodeName)) { out.push(...this.items(c, level + 1)); continue; }
      const holder = Array.from(c.childNodes).every((x) => LISTS.has(x.nodeName) || !x.textContent?.trim()) && Array.from(c.children).some((x) => LISTS.has(x.nodeName));
      if (holder) { for (const x of Array.from(c.children)) if (LISTS.has(x.nodeName)) out.push(...this.items(x, level + 1)); continue; }
      out.push(...this.item(c, list, level, first));
      first = false;
    }
    return out;
  }

  private item(li: HTMLElement, list: Element, depth: number, first: boolean): Element[] {
    const told = Number(li.getAttribute('aria-level') ?? li.dataset.ariaLevel);
    const level = Math.max(0, Math.min(8, told > 0 ? told - 1 : depth));
    const box = li.querySelector<HTMLInputElement>(':scope > input[type="checkbox"], :scope > label > input[type="checkbox"], :scope > p > input[type="checkbox"]');
    const out: Element[] = [];
    const add = (): HTMLElement => { const p = this.doc.createElement('p'); out.push(p); return p; };
    const p = add();
    if (li.hasAttribute('style')) p.setAttribute('style', li.getAttribute('style') ?? '');
    if (box || li.getAttribute('role') === 'checkbox') {
      this.place(p, 'check', level);
      p.dataset.checked = String(box ? box.hasAttribute('checked') : li.getAttribute('aria-checked') === 'true');
    } else if (list.nodeName === 'UL') this.place(p, 'bullet', level);
    else {
      const type = li.style.listStyleType || (list as HTMLElement).style.listStyleType || list.getAttribute('type') || '';
      const format = TYPE_FORMATS[type] ?? type;
      const told2 = li.getAttribute('value') ?? (first ? list.getAttribute('start') ?? '1' : null);
      this.place(p, 'number', level);
      this.number(p, level, told2 === null || !Number.isFinite(Number(told2)) ? null : Number(told2), (NUMBER_FORMATS as readonly string[]).includes(format) ? { format } : {});
    }
    let open: HTMLElement | null = p;
    const walk = (node: Element): void => {
      for (const c of Array.from(node.childNodes)) {
        const name = c.nodeName;
        if (LISTS.has(name)) { out.push(...this.items(c as Element, level + 1)); open = null; }
        else if (WHOLE.has(name)) { out.push(c as Element); open = null; }
        else if (BLOCKS.has(name)) {
          if (!open || open.textContent?.trim()) open = add();
          const align = (c as HTMLElement).style.textAlign;
          if (align) open.style.textAlign = align;
          walk(c as Element);
          open = null;
        } else if (open || c.textContent?.trim()) { open ??= add(); open.appendChild(c); }
      }
    };
    walk(li);
    return out;
  }
}

export function pastedLists(html: string): string {
  if (!/<li[\s>]|mso-list/i.test(html)) return html;
  const doc = new DOMParser().parseFromString(html, 'text/html');
  new ListReader(doc).read();
  return doc.body.innerHTML;
}

export function pastedSlice(slice: Slice, view: EditorView, lists: boolean): Slice {
  const { $from, empty } = view.state.selection;
  if ($from.depth > 1) {
    const kept: Fragment[] = [];
    slice.content.forEach((n) => { if (!BREAKS.has(n.type.name)) kept.push(Fragment.from(n)); });
    if (kept.length < slice.content.childCount) return new Slice(kept.reduce((a, b) => a.append(b), Fragment.empty), slice.openStart, slice.openEnd);
  }
  const first = slice.content.firstChild;
  const at = $from.parent;
  if (!lists || !empty || slice.openStart !== 1 || !first?.attrs.list || at.type !== schema.nodes.paragraph || at.content.size) return slice;
  return new Slice(slice.content, 0, slice.openEnd);
}
