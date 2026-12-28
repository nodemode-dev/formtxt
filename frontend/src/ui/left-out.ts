import type { DocSummary } from '../engine/model';
import { Dialog } from './dialog';
import { el, setText } from './dom';

export function showLeftOut(docs: DocSummary[]): void {
  const some = docs.filter((d) => d.leftOut?.length);
  if (!some.length) return;
  const d = new Dialog('Not everything in the file was kept', 480);
  for (const doc of some) {
    const head = el('<p class="ft-note"></p>');
    setText(head, `FormTxt opened "${doc.title}" as a new document. Your file is unchanged. In the new document:`);
    const list = el('<ul class="ft-note ft-note-list"></ul>');
    for (const line of doc.leftOut ?? []) {
      const item = el('<li></li>');
      setText(item, line);
      list.append(item);
    }
    d.body.append(head, list);
  }
  d.button('Close', 'primary', () => d.close());
  d.open();
}
