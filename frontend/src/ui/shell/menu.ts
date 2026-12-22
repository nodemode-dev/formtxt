import { el, isMac, q, setClass, setDisabled, setText } from '../dom';
import { icon } from '../icons';
import type { Commands } from './cmd';
import type { MenuDef, MenuItem, ParamItem, SubMenu } from './types';

export type { MenuDef, MenuItem, ParamItem, SubMenu };

const isSub = (i: MenuItem): i is SubMenu => typeof i === 'object' && 'items' in i;
const isParam = (i: MenuItem): i is ParamItem => typeof i === 'object' && 'cmd' in i;
const MENU_SHARE = 0.75, MENU_PAD = 4;
export const menuCap = (top: number): number => Math.max(0, Math.min(Math.floor(window.innerHeight * MENU_SHARE), Math.floor(window.innerHeight - top - MENU_PAD)));
export const barFloor = (): number => { const r = document.querySelector('header.ft-titlebar > .ft-menubar')?.getBoundingClientRect(); return r && r.height > 0 ? r.bottom + MENU_PAD : MENU_PAD; };
export const moreHint = (): string => `<div class="ft-pm-more" aria-hidden="true">${icon('menuMore', 12)}</div>`;
const menuCard = (): HTMLElement => el(`<div class="ft-popm ft-pm-card" role="menu" hidden><div class="ft-pm-list" role="none"></div>${moreHint()}</div>`);
export const showMore = (panel: HTMLElement, list: HTMLElement, instant = false): void => {
  const more = !panel.hidden && list.scrollHeight - list.clientHeight - list.scrollTop > 1;
  if (instant) setClass(panel, 'no-fade', true);
  setClass(panel, 'has-more', more);
  if (instant) { void getComputedStyle(panel.lastElementChild ?? panel).opacity; setClass(panel, 'no-fade', false); }
};

interface Row { item: string | ParamItem; id: string; node: HTMLButtonElement }

export class PopupMenu {
  readonly panel: HTMLElement;
  private readonly list: HTMLElement;
  private rows: Row[] = [];
  private subs: Array<{ sub: SubMenu; node: HTMLButtonElement; menu: PopupMenu }> = [];
  private key = '';
  private openSub: PopupMenu | null = null;
  private subTop = 0;
  private floor: number | null = null;
  onClose: (() => void) | null = null;

  constructor(private readonly commands: Commands, private readonly parent: PopupMenu | null = null, standalone = false) {
    this.panel = menuCard();
    this.list = q(this.panel, '.ft-pm-list');
    (document.getElementById('overlay-root') ?? document.body).appendChild(this.panel);
    this.panel.addEventListener('contextmenu', (e) => e.preventDefault());
    this.list.addEventListener('scroll', () => { if (this.list.scrollTop !== this.subTop) this.closeSub(); showMore(this.panel, this.list); }, { passive: true });
    this.panel.addEventListener('keydown', (e) => this.onKey(e));
    if (standalone) document.addEventListener('pointerdown', (e) => { if (this.isOpen && !this.contains(e.target as Node)) this.close(); }, true);
    if (standalone) window.addEventListener('resize', () => this.close());
  }

  get isOpen(): boolean { return !this.panel.hidden; }

  contains(t: Node): boolean { return this.panel.contains(t) || !!this.openSub?.contains(t); }

  private onKey(e: KeyboardEvent): void {
    const items = Array.from(this.panel.querySelectorAll<HTMLButtonElement>('.ft-pm-item:not(:disabled)'));
    const at = items.indexOf(document.activeElement as HTMLButtonElement);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      e.stopPropagation();
      if (!items.length) return;
      items[(at + (e.key === 'ArrowDown' ? 1 : items.length - 1) + (at < 0 ? 1 : 0)) % items.length].focus();
    } else if (e.key === 'ArrowRight' && document.activeElement?.classList.contains('ft-pm-sub')) {
      e.preventDefault();
      e.stopPropagation();
      (document.activeElement as HTMLElement).click();
      this.openSub?.focusFirst();
    } else if (e.key === 'ArrowLeft' && this.parent) {
      e.preventDefault();
      e.stopPropagation();
      this.close();
      this.parent.panel.querySelector<HTMLElement>('.ft-pm-sub.is-open, .ft-pm-sub')?.focus();
    } else if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      this.root().close();
    }
  }

  focusFirst(): void { this.panel.querySelector<HTMLButtonElement>('.ft-pm-item:not(:disabled)')?.focus(); }

  setItems(items: MenuItem[]): void {
    const key = JSON.stringify(items);
    if (key === this.key) return;
    this.key = key;
    this.closeSub();
    for (const s of this.subs) s.menu.panel.remove();
    this.list.textContent = '';
    this.rows = [];
    this.subs = [];
    this.panel.classList.toggle('has-checks', items.some((i) => typeof i === 'string' && i !== '-' && !!this.commands.get(i)?.checked));
    for (const item of items) {
      if (item === '-') { this.list.appendChild(el('<div class="ft-pm-sep" role="separator"></div>')); continue; }
      if (isSub(item)) {
        const node = el<HTMLButtonElement>(`<button class="ft-pm-item ft-pm-sub" role="menuitem" aria-haspopup="menu" type="button"><span class="ft-pm-check"></span><span class="ft-pm-label"></span><span class="ft-pm-keys">${icon('chevronRight', 12)}</span></button>`);
        setText(q(node, '.ft-pm-label'), item.label);
        const menu = new PopupMenu(this.commands, this);
        menu.setItems(item.items);
        node.addEventListener('pointerenter', () => this.showSub(menu, node));
        node.addEventListener('click', () => this.showSub(menu, node));
        this.subs.push({ sub: item, node, menu });
        this.list.appendChild(node);
        continue;
      }
      const id = isParam(item) ? item.cmd : item;
      const cmd = this.commands.get(id);
      if (!cmd) continue;
      const node = el<HTMLButtonElement>(`<button class="ft-pm-item" role="menuitem" type="button" data-cmd="${id}"><span class="ft-pm-check">${icon('check', 14)}</span><span class="ft-pm-label"></span><span class="ft-pm-keys"></span></button>`);
      if (isParam(item)) setText(q(node, '.ft-pm-label'), item.label);
      else setText(q(node, '.ft-pm-keys'), this.commands.keyLabel(cmd));
      node.addEventListener('pointerenter', () => this.closeSub());
      node.addEventListener('click', () => { this.root().close(); this.commands.run(id, isParam(item) ? item.params : undefined); });
      this.rows.push({ item, id, node });
      this.list.appendChild(node);
    }
  }

  private root(): PopupMenu { let m: PopupMenu = this; while (m.parent) m = m.parent; return m; }

  private showSub(menu: PopupMenu, row: HTMLElement): void {
    if (this.openSub === menu && menu.isOpen) return;
    this.closeSub();
    this.openSub = menu;
    this.subTop = this.list.scrollTop;
    setClass(row, 'is-open', true);
    menu.onClose = () => setClass(row, 'is-open', false);
    menu.openBeside(row.getBoundingClientRect());
  }

  private closeSub(): void {
    const s = this.openSub;
    this.openSub = null;
    s?.close();
  }

  openAt(x: number, y: number, below = false): void {
    this.floor = below ? y : barFloor();
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.style.maxHeight = `${menuCap(this.floor)}px`;
    this.panel.hidden = false;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    const fitsRight = x + w <= window.innerWidth - 4, fitsBelow = y + h <= window.innerHeight - 4;
    const left = Math.max(4, Math.min(fitsRight ? x : x - w, window.innerWidth - w - 4));
    const top = below ? y : Math.max(this.floor, Math.min(fitsBelow ? y : y - h, window.innerHeight - h - 4));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(top)}px`;
    showMore(this.panel, this.list, true);
    this.panel.style.visibility = '';
  }

  private openBeside(row: DOMRect): void {
    this.refresh();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    const floor = this.root().floor, pad = MENU_PAD;
    this.panel.style.maxHeight = floor === null ? '' : `${menuCap(floor)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    const right = row.right - 2, left = row.left - w + 2;
    const x = right + w <= window.innerWidth - pad ? right : Math.max(pad, left);
    const y = Math.max(floor ?? pad, Math.min(row.top - pad, window.innerHeight - h - pad));
    this.panel.style.left = `${Math.round(x)}px`;
    this.panel.style.top = `${Math.round(y)}px`;
    showMore(this.panel, this.list, true);
    this.panel.style.visibility = '';
  }

  private refresh(): void {
    for (const r of this.rows) {
      const cmd = this.commands.get(r.id);
      if (!cmd) continue;
      if (typeof r.item === 'string') setText(q(r.node, '.ft-pm-label'), this.commands.label(cmd));
      setDisabled(r.node, !this.commands.enabled(cmd));
      setClass(r.node, 'is-checked', typeof r.item === 'string' && !!cmd.checked?.());
    }
    for (const s of this.subs) s.menu.refresh();
  }

  close(): void {
    this.closeSub();
    if (this.panel.hidden) return;
    this.panel.hidden = true;
    this.onClose?.();
  }
}

const itemsOf = (def: MenuDef): MenuItem[] => (typeof def.items === 'function' ? def.items() : def.items);

export class MenuBar {
  private readonly menus: Array<{ btn: HTMLButtonElement; menu: PopupMenu; def: MenuDef }> = [];
  private openIndex = -1;

  constructor(host: HTMLElement, commands: Commands, defs: MenuDef[], private readonly tipsTake: () => boolean = () => false) {
    defs.forEach((def, i) => {
      const btn = el<HTMLButtonElement>('<button class="ft-mb-btn" type="button" aria-haspopup="menu"></button>');
      btn.textContent = def.label;
      host.appendChild(btn);
      const menu = new PopupMenu(commands);
      menu.setItems(itemsOf(def));
      menu.onClose = () => { if (this.openIndex === i) { this.openIndex = -1; setClass(btn, 'is-open', false); } };
      btn.addEventListener('pointerdown', (e) => { if (e.button !== 0) return; e.preventDefault(); if (this.openIndex === i) this.close(); else this.open(i); });
      btn.addEventListener('pointerenter', () => { if (this.openIndex >= 0 && this.openIndex !== i) this.open(i); });
      this.menus.push({ btn, menu, def });
    });
    document.addEventListener('pointerdown', (e) => {
      if (this.openIndex < 0) return;
      const m = this.menus[this.openIndex];
      const t = e.target as Node;
      if (!m.menu.contains(t) && !m.btn.contains(t)) this.close();
    }, true);
    window.addEventListener('blur', () => this.close());
    window.addEventListener('resize', () => this.close());
    document.addEventListener('keydown', (e) => this.onKey(e), true);
    document.addEventListener('keyup', (e) => this.altUp(e), true);
    document.addEventListener('pointerdown', () => { this.altLone = false; }, true);
    window.addEventListener('blur', () => { this.altLone = false; setClass(document.documentElement, 'is-menu-mnemonics', false); });
  }

  get isOpen(): boolean { return this.openIndex >= 0; }

  private altLone = false;
  private barBack: HTMLElement | null = null;
  private typed = '';
  private typedAt = 0;

  private free(): boolean {
    return !isMac && !document.querySelector('.ft-dialog-scrim:not([hidden]), .ft-scrim:not([hidden]), .ft-prefs-scrim:not([hidden])') && !document.activeElement?.closest('.ft-dock, .ft-consent, .ft-tour');
  }

  private altUp(e: KeyboardEvent): void {
    if (e.key !== 'Alt') return;
    setClass(document.documentElement, 'is-menu-mnemonics', false);
    if (!this.altLone) return;
    this.altLone = false;
    if (this.openIndex >= 0 || !this.free() || this.tipsTake()) return;
    e.preventDefault();
    this.keepBack();
    this.menus[0]?.btn.focus();
  }

  private keepBack(): void {
    const from = document.activeElement;
    if (from instanceof HTMLElement && !this.menus.some((m) => m.btn === from)) this.barBack = from;
  }

  private openKeyed(i: number): void {
    this.keepBack();
    this.open(i);
    this.returnTo = this.barBack;
    this.menus[i].menu.focusFirst();
  }

  private barKey(e: KeyboardEvent): void {
    if (e.key === 'Alt') {
      if (!e.repeat && !e.ctrlKey && !e.metaKey && !e.shiftKey && this.free()) { this.altLone = true; setClass(document.documentElement, 'is-menu-mnemonics', true); }
      return;
    }
    this.altLone = false;
    if (e.ctrlKey || e.metaKey || e.shiftKey || !this.free()) return;
    const stop = (): void => { e.preventDefault(); e.stopPropagation(); };
    const n = this.menus.length, at = this.menus.findIndex((m) => m.btn === document.activeElement);
    const named = (letter: string): number => this.menus.findIndex((m) => (m.btn.textContent ?? '').trim().charAt(0).toLowerCase() === letter);
    if (at >= 0 && !e.altKey) {
      const to = e.key === 'ArrowRight' ? at + 1 : e.key === 'ArrowLeft' ? at - 1 : e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : NaN;
      if (!Number.isNaN(to)) { stop(); this.menus[(to + n) % n].btn.focus(); return; }
      if (['ArrowDown', 'ArrowUp', 'Enter', ' '].includes(e.key)) { stop(); this.openKeyed(at); return; }
      if (e.key === 'Escape') {
        stop();
        const back = this.barBack;
        this.barBack = null;
        if (back?.isConnected && back !== document.body) back.focus(); else this.menus[at].btn.blur();
        return;
      }
      const hit = e.key.length === 1 ? named(e.key.toLowerCase()) : -1;
      if (hit >= 0) { stop(); this.openKeyed(hit); return; }
    }
    if (e.key === 'F10' && !e.altKey && !this.tipsTake()) { stop(); this.openKeyed(0); return; }
    if (!e.altKey || !/^Key[A-Z]$/.test(e.code)) return;
    const hit = named(e.code.slice(3).toLowerCase());
    if (hit >= 0) { stop(); this.openKeyed(hit); }
  }

  private menuKey(e: KeyboardEvent): boolean {
    const row = document.activeElement as HTMLElement | null, card = row?.closest<HTMLElement>('.ft-popm') ?? this.menus[this.openIndex].menu.panel;
    const rows = Array.from(card.querySelectorAll<HTMLButtonElement>('.ft-pm-item:not(:disabled)')), at = rows.findIndex((r) => r === row);
    if (e.key === 'Home') { rows[0]?.focus(); return true; }
    if (e.key === 'End') { rows[rows.length - 1]?.focus(); return true; }
    if (e.key === 'Tab') { const back = this.returnTo; this.close(); if (back?.isConnected) back.focus(); return true; }
    if (e.key.length !== 1 || !/\S/.test(e.key) || e.shiftKey) return false;
    const now = performance.now(), word = now - this.typedAt < 700 ? this.typed + e.key.toLowerCase() : e.key.toLowerCase();
    this.typed = word;
    this.typedAt = now;
    const from = word.length === 1 ? at + 1 : Math.max(0, at);
    for (let k = 0; k < rows.length; k++) {
      const r = rows[(from + k) % rows.length];
      if ((r.querySelector('.ft-pm-label')?.textContent ?? '').trim().toLowerCase().startsWith(word)) { r.focus(); break; }
    }
    return true;
  }

  private onKey(e: KeyboardEvent): void {
    if (this.openIndex < 0) { this.barKey(e); return; }
    if (e.ctrlKey || e.metaKey || e.altKey) {
      if (!['Control', 'Meta', 'Alt', 'Shift'].includes(e.key)) this.close();
      return;
    }
    const m = this.menus[this.openIndex];
    const t = e.target as HTMLElement;
    const inside = m.menu.contains(t);
    const swallow = (): void => { e.preventDefault(); e.stopPropagation(); };
    if (this.menuKey(e)) { swallow(); return; }
    if (e.key === 'Escape') {
      swallow();
      const back = this.returnTo;
      this.close();
      if (back && back.isConnected) back.focus();
      return;
    }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (inside) return;
      swallow();
      const items = Array.from(m.menu.panel.querySelectorAll<HTMLButtonElement>('.ft-pm-item:not(:disabled)'));
      (e.key === 'ArrowDown' ? items[0] : items[items.length - 1])?.focus();
      return;
    }
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      if (inside) {
        const onSub = document.activeElement?.classList.contains('ft-pm-sub');
        const nested = (document.activeElement as HTMLElement | null)?.closest('.ft-popm') !== m.menu.panel;
        if (e.key === 'ArrowRight' ? onSub : nested) return;
      }
      swallow();
      const n = this.menus.length;
      this.open((this.openIndex + (e.key === 'ArrowRight' ? 1 : n - 1)) % n);
      m.btn.blur();
      this.menus[this.openIndex].menu.focusFirst();
    }
  }

  private returnTo: HTMLElement | null = null;

  open(i: number): void {
    const was = document.activeElement as HTMLElement | null;
    if (this.openIndex < 0 && was && !was.closest('.ft-popm, .ft-menubar')) this.returnTo = was;
    this.close();
    const m = this.menus[i];
    m.menu.setItems(itemsOf(m.def));
    const b = m.btn.getBoundingClientRect();
    this.openIndex = i;
    setClass(m.btn, 'is-open', true);
    m.menu.openAt(b.left, b.bottom + 4, true);
  }

  close(): void {
    if (this.openIndex < 0) return;
    const m = this.menus[this.openIndex];
    this.openIndex = -1;
    setClass(m.btn, 'is-open', false);
    m.menu.close();
  }
}

export interface MenuRow { label: string; run?: () => void; checked?: boolean; disabled?: boolean; sep?: boolean }

export class ActionMenu {
  private readonly panel = menuCard();
  private readonly list = q(this.panel, '.ft-pm-list');
  private opener: HTMLElement | null = null;

  constructor() {
    (document.getElementById('overlay-root') ?? document.body).appendChild(this.panel);
    this.panel.addEventListener('contextmenu', (e) => e.preventDefault());
    this.list.addEventListener('scroll', () => showMore(this.panel, this.list), { passive: true });
    document.addEventListener('pointerdown', (e) => { if (!this.panel.hidden && !this.panel.contains(e.target as Node) && !this.opener?.contains(e.target as Node)) this.close(false); }, true);
    window.addEventListener('blur', () => this.close(false));
    window.addEventListener('resize', () => this.close(false));
    this.panel.addEventListener('keydown', (e) => {
      const rows = Array.from(this.panel.querySelectorAll<HTMLButtonElement>('button:not(:disabled)'));
      const at = rows.indexOf(document.activeElement as HTMLButtonElement);
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); this.close(true); return; }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); e.stopPropagation(); rows[(at + (e.key === 'ArrowDown' ? 1 : rows.length - 1) + (at < 0 ? 1 : 0)) % rows.length]?.focus(); }
    });
  }

  get isOpen(): boolean { return !this.panel.hidden; }

  contains(t: Node): boolean { return this.panel.contains(t); }

  open(rows: MenuRow[], x: number, y: number, opener: HTMLElement | null = null): void {
    this.opener = opener;
    this.list.textContent = '';
    this.panel.classList.toggle('has-checks', rows.some((r) => r.checked !== undefined));
    for (const r of rows) {
      if (r.sep) { this.list.appendChild(el('<div class="ft-pm-sep" role="separator"></div>')); continue; }
      const b = el<HTMLButtonElement>(`<button class="ft-pm-item${r.checked ? ' is-checked' : ''}" role="menuitem" type="button"><span class="ft-pm-check">${icon('check', 14)}</span><span class="ft-pm-label"></span><span class="ft-pm-keys"></span></button>`);
      setText(q(b, '.ft-pm-label'), r.label);
      b.disabled = !!r.disabled;
      b.addEventListener('click', () => { this.close(false); r.run?.(); });
      this.list.appendChild(b);
    }
    const floor = barFloor();
    this.panel.style.visibility = 'hidden';
    this.panel.hidden = false;
    this.panel.style.maxHeight = `${menuCap(floor)}px`;
    this.list.scrollTop = 0;
    const w = this.panel.offsetWidth, h = this.panel.offsetHeight;
    const left = Math.max(4, Math.min(x, window.innerWidth - w - 4));
    const top = Math.max(floor, Math.min(y + h <= window.innerHeight - 4 ? y : y - h, window.innerHeight - h - 4));
    this.panel.style.left = `${Math.round(left)}px`;
    this.panel.style.top = `${Math.round(top)}px`;
    showMore(this.panel, this.list, true);
    this.panel.style.visibility = '';
    this.panel.querySelector<HTMLButtonElement>('button:not(:disabled)')?.focus();
  }

  close(restore: boolean): void {
    if (this.panel.hidden) return;
    this.panel.hidden = true;
    if (restore) this.opener?.focus();
  }
}
