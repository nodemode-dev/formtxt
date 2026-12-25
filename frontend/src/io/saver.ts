import { fromPM, toPM } from '../editor/convert';
import { type Writer, sharedTab } from '../editor/ext/collab/session';
import { CLIENT_ID } from '../editor/ext/collab/util';
import { mergeDocuments } from '../engine/merge';
import type { Block, DocSummary, FtxtDocument } from '../engine/model';
import { EngineError, api } from './api';
import { keyHeaders } from './window-key';

export interface SaverHooks {
  current(): FtxtDocument | null;
  adopt(doc: FtxtDocument): void;
  clash(): void;
}

export class SaveClash extends Error {
  constructor() {
    super('The same text was changed in another window, so this copy was not saved over it.');
  }
}

const KEEPALIVE_MAX = 60000;
const TRIES = 5;

let hooks: SaverHooks | null = null;
let seen: { id: string; modified: number; doc: FtxtDocument } | null = null;
let clashed = '';
let line: Promise<unknown> = Promise.resolve();

export function bindSaver(h: SaverHooks): void {
  hooks = h;
}

export function noteOpened(doc: FtxtDocument): void {
  seen = { id: doc.id, modified: doc.meta.modified, doc };
  clashed = '';
}

export function clashing(id: string): boolean {
  return !!id && clashed === id;
}

const address = (id: string): string => `/documents/${encodeURIComponent(id)}`;

function newest(doc: FtxtDocument): FtxtDocument {
  const cur = hooks?.current();
  return cur && cur.id === doc.id ? cur : doc;
}

function written(doc: FtxtDocument, tab: string): Block[] {
  return fromPM(toPM(doc, doc.tabs.findIndex((t) => t.id === tab)), doc.sections[0].id);
}

async function send(path: string, doc: FtxtDocument, keep: boolean): Promise<DocSummary> {
  const body = keep ? JSON.stringify(doc) : '';
  if (!body || new Blob([body]).size >= KEEPALIVE_MAX) return api.put<DocSummary>(path, doc);
  const res = await fetch(`/api${path}`, { method: 'PUT', keepalive: true, headers: { 'content-type': 'application/json', ...keyHeaders() }, body });
  if (!res.ok) throw new EngineError(res.statusText, res.status);
  return (await res.json()) as DocSummary;
}

async function reconcile(doc: FtxtDocument, base: FtxtDocument, writers: Writer[] | null): Promise<FtxtDocument> {
  const theirs = await api.get<FtxtDocument>(address(doc.id));
  const { doc: merged, clash } = mergeDocuments(base, newest(doc), theirs, sharedTab(writers), written);
  if (clash) {
    clashed = doc.id;
    hooks?.clash();
    throw new SaveClash();
  }
  seen = { id: doc.id, modified: theirs.meta.modified, doc: theirs };
  if (hooks?.current()?.id !== doc.id) return merged;
  hooks.adopt(merged);
  return newest(merged);
}

async function put(doc: FtxtDocument, by: string, keep: boolean): Promise<DocSummary> {
  let next = newest(doc);
  for (let tries = 1; ; tries++) {
    if (clashing(next.id)) { hooks?.clash(); throw new SaveClash(); }
    const base = seen?.id === next.id ? seen : null;
    const q = new URLSearchParams({ window: CLIENT_ID });
    if (by) q.set('by', by);
    if (base?.modified) q.set('base', String(base.modified));
    try {
      const s = await send(`${address(next.id)}?${q.toString()}`, next, keep);
      if (seen?.id === next.id) seen = { id: next.id, modified: s.modified, doc: next };
      return s;
    } catch (e) {
      if (!(e instanceof EngineError) || e.status !== 412 || !base || keep || tries >= TRIES) throw e;
      next = await reconcile(next, base.doc, Array.isArray(e.body.writers) ? e.body.writers as Writer[] : null);
    }
  }
}

export function saveDocument(doc: FtxtDocument, by = '', keep = false): Promise<DocSummary> {
  const run = line.then(() => put(doc, by, keep));
  line = run.catch(() => undefined);
  return run;
}
