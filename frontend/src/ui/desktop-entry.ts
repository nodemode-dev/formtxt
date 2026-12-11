import { el, setText } from './dom';
import { dismissToast, pushToast } from './toast';

export interface DesktopEntryStatus { outcome: 'none' | 'added' | 'updated' | 'kept' | 'off' | 'failed'; appimage: boolean; enabled: boolean; path: string }

type Invoke = (cmd: string, args?: Record<string, unknown>) => Promise<unknown>;

const ADDED = 'FormTxt was added to your applications menu. You can remove it now or turn this off at any time in Preferences, General.';
const REMOVED = 'FormTxt was removed from your applications menu. Preferences, General can add it again.';
const NOTICE_MS = 20000;

let asked: Promise<DesktopEntryStatus | undefined> | null = null;

function invoke(): Invoke | undefined {
  return (window as unknown as { __TAURI_INTERNALS__?: { invoke?: Invoke } }).__TAURI_INTERNALS__?.invoke;
}

export function desktopEntryStatus(fresh = false): Promise<DesktopEntryStatus | undefined> {
  const call = invoke();
  if (!call) return Promise.resolve(undefined);
  if (!asked || fresh) asked = Promise.resolve(call('desktop_entry_status')).then((s) => s as DesktopEntryStatus, () => undefined);
  return asked;
}

export async function setDesktopEntry(on: boolean): Promise<void> {
  const call = invoke();
  if (!call) return;
  await call('desktop_entry_set', { on });
  asked = null;
}

export async function desktopEntryNotice(): Promise<void> {
  const status = await desktopEntryStatus();
  if (status?.outcome !== 'added') return;
  const node = el('<div class="ft-toast" role="status"><span class="ft-toast-text"></span><button class="ft-btn sm" type="button" data-a="remove">Remove</button><button class="ft-btn ghost sm" type="button" data-a="close">Close</button></div>');
  const text = node.querySelector<HTMLElement>('.ft-toast-text');
  const remove = node.querySelector<HTMLButtonElement>('[data-a="remove"]');
  setText(text, ADDED);
  node.addEventListener('click', (e) => {
    const a = (e.target as HTMLElement).closest<HTMLElement>('[data-a]')?.dataset.a;
    if (a === 'close') dismissToast(node);
    else if (a === 'remove' && remove && !remove.disabled) {
      remove.disabled = true;
      void setDesktopEntry(false).then(() => {
        setText(text, REMOVED);
        remove.hidden = true;
      }, () => { remove.disabled = false; });
    }
  });
  pushToast(node, NOTICE_MS);
}
