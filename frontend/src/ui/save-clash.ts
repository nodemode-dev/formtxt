import { Dialog } from './dialog';
import { el, setText } from './dom';

export function askClash(title: string): Promise<boolean> {
  return new Promise((resolve) => {
    const d = new Dialog('Changed in another window', 480);
    const shut = d.close.bind(d);
    let keep = true;
    d.close = () => { shut(); resolve(keep); };
    const what = el('<p class="ft-note"></p>');
    setText(what, `The same text of "${title}" was changed and saved in another window, so FormTxt did not save this window's version over it.`);
    const how = el('<p class="ft-note"></p>');
    setText(how, 'Keep this window\'s version as a new document, or open the saved document and drop the changes made here. Closing this message keeps your version as a new document.');
    d.body.append(what, how);
    d.button('Drop mine, open the saved one', 'ghost', () => { keep = false; d.close(); });
    d.button('Keep mine as a new document', 'primary', () => d.close());
    d.open();
  });
}
