import type { FtxtDocument } from '../../../engine/model';
import { Dialog } from '../../../ui/dialog';
import { el, setText } from '../../../ui/dom';

type Obj = Record<string, unknown>;
interface Found { comments: Set<string>; changes: boolean; formatting: boolean; rows: boolean; shapes: boolean }

const WORD_KEEPS = 'A Word document (.docx) keeps them.';

const isObj = (v: unknown): v is Obj => !!v && typeof v === 'object' && !Array.isArray(v);

function look(value: unknown, shape: boolean, found: Found): void {
  if (Array.isArray(value)) { for (const v of value) look(v, shape, found); return; }
  if (!isObj(value)) return;
  const marks = isObj(value.marks) ? value.marks : {};
  const props = isObj(value.props) ? value.props : {};
  const ids = (Array.isArray(marks.comment) ? marks.comment : [marks.comment]).filter((c): c is string => typeof c === 'string');
  const changed = [marks.ins, marks.del, props.rvSplit, props.rvJoin].some(isObj);
  for (const id of ids) found.comments.add(id);
  if (changed) found.changes = true;
  if (isObj(marks.fmt) || isObj(props.rvFmt)) found.formatting = true;
  if (isObj(value.rvIns) || isObj(value.rvDel)) found.rows = true;
  if (shape && (changed || ids.length)) found.shapes = true;
  for (const key of ['content', 'body', 'rows', 'cells']) look(value[key], shape || value.type === 'shape', found);
}

export function notKept(doc: FtxtDocument, format: string): string[] {
  if (format === 'docx' || format === 'dotx') return [];
  const found: Found = { comments: new Set(), changes: false, formatting: false, rows: false, shapes: false };
  for (const tab of doc.tabs) look(tab.body, false, found);
  const comments = Object.entries(doc.comments ?? {}).filter(([id]) => found.comments.has(id)).map(([, c]) => c as Obj);
  const lines: string[] = [];
  if (format !== 'odt') {
    if (comments.length) lines.push(`Comments are left out. ${WORD_KEEPS}`);
    if (found.changes || found.rows) lines.push(`Tracked changes become ordinary text: added text stays, and so does text marked as deleted. ${WORD_KEEPS}`);
    if (found.formatting) lines.push(`Tracked formatting changes are left out: the text looks as it does now. ${WORD_KEEPS}`);
    return lines;
  }
  const reacted = comments.some((c) => [c, ...(Array.isArray(c.replies) ? c.replies : [])].some((r) => isObj(r) && isObj(r.reactions) && Object.keys(r.reactions).length > 0));
  if (found.formatting) lines.push(`Tracked formatting changes are left out: the text looks as it does now, and the change can no longer be rejected. ${WORD_KEEPS}`);
  if (found.rows) lines.push(`Tracked table rows become ordinary rows: added rows stay, and so do rows marked as deleted. ${WORD_KEEPS}`);
  if (found.shapes) lines.push('Comments and tracked changes inside shapes and text boxes are left out.');
  if (reacted) lines.push('Reactions to comments are left out.');
  if (comments.some((c) => !!c.assignee)) lines.push('The names that comments are assigned to are left out.');
  return lines;
}

export function askNotKept(lines: string[], ext: string, save: () => void): void {
  const d = new Dialog(`Not everything fits in the ${ext} file`, 480);
  for (const line of [...lines, 'Your document itself does not change.']) {
    const p = el('<p class="ft-note"></p>');
    setText(p, line);
    d.body.appendChild(p);
  }
  const cancel = d.button('Cancel', 'ghost', () => d.close());
  d.button('Download', 'primary', () => { d.close(); save(); });
  d.open(cancel);
}
