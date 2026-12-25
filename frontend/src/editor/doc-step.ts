import type { Node as PMNode, Schema } from 'prosemirror-model';
import { Step, StepMap, StepResult } from 'prosemirror-transform';
import type { FtxtDocument, Section, Style } from '../engine/model';

const PARTS = ['styles', 'sections', 'settings'] as const;
const PAGE_SETTINGS = new Set(['pageless', 'watermark', 'lineNumbers', 'evenOdd']);

type Part = (typeof PARTS)[number];
type Change = [unknown, unknown];
type Changes = Partial<Record<Part, Record<string, Change>>>;

function valuesOf(doc: FtxtDocument, part: Part): Record<string, unknown> {
  if (part === 'sections') return Object.fromEntries(doc.sections.map((s) => [s.id, s]));
  if (part === 'styles') return doc.styles;
  return Object.fromEntries(Object.entries(doc.settings).filter(([k]) => PAGE_SETTINGS.has(k)));
}

function patched(cur: Record<string, unknown>, changes: Record<string, Change>): Record<string, unknown> {
  const next = { ...cur };
  for (const [k, [, to]] of Object.entries(changes)) if (to === null) delete next[k]; else next[k] = to;
  return next;
}

export class DocStep extends Step {
  constructor(readonly changes: Changes) { super(); }

  static between(before: FtxtDocument, after: FtxtDocument): DocStep | null {
    const changes: Changes = {};
    for (const part of PARTS) {
      const a = valuesOf(before, part);
      const b = valuesOf(after, part);
      for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
        if (JSON.stringify(a[k]) !== JSON.stringify(b[k])) (changes[part] ??= {})[k] = [a[k] ?? null, b[k] ?? null];
      }
    }
    return Object.keys(changes).length ? new DocStep(changes) : null;
  }

  on(doc: FtxtDocument): FtxtDocument {
    const { styles, sections, settings } = this.changes;
    const next = { ...doc };
    if (styles) next.styles = patched(doc.styles, styles) as Record<string, Style>;
    if (settings) next.settings = patched(doc.settings, settings) as FtxtDocument['settings'];
    if (sections) next.sections = Object.values(patched(valuesOf(doc, 'sections'), sections)) as Section[];
    return next;
  }

  apply(doc: PMNode): StepResult { return StepResult.ok(doc); }
  getMap(): StepMap { return StepMap.empty; }
  map(): DocStep { return this; }

  invert(): DocStep {
    const back: Changes = {};
    for (const part of PARTS) if (this.changes[part]) back[part] = Object.fromEntries(Object.entries(this.changes[part]).map(([k, [from, to]]) => [k, [to, from] as Change]));
    return new DocStep(back);
  }

  toJSON(): { stepType: string; changes: Changes } { return { stepType: 'ftDoc', changes: this.changes }; }

  static fromJSON(_schema: Schema, json: { changes?: Changes }): DocStep {
    if (!json.changes || typeof json.changes !== 'object') throw new RangeError('Invalid input for DocStep.fromJSON');
    return new DocStep(json.changes);
  }
}

Step.jsonID('ftDoc', DocStep);
