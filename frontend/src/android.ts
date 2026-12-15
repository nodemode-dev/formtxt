import './styles/android.css';
import { api } from './io/api';

export type FormFactor = 'desktop' | 'tablet' | 'phone';
interface Platform { os?: string; form?: string }
interface Bridge {
  save(token: string, name: string, mime: string, data: string): void;
  share(token: string, name: string, mime: string, data: string): void;
  termuxAllow(token: string): void;
  termuxCheck(token: string): void;
  termuxRun(token: string, id: string): void;
}
export interface TermuxAgent { id: string; program: string; label: string }
export interface TermuxState { installed: boolean; permitted: boolean; answered: boolean; agents: TermuxAgent[]; steps: string[]; note: string }

const FORMS: readonly FormFactor[] = ['desktop', 'tablet', 'phone'];
const waiting = new Map<string, (label: string) => void>();
let serial = 0;

const bridge = (): Bridge | null => (window as unknown as { FormtxtAndroid?: Bridge }).FormtxtAndroid ?? null;
const platform = (): Platform => (window as unknown as { __FORM_PLATFORM__?: Platform }).__FORM_PLATFORM__ ?? {};

export const onAndroid = (): boolean => platform().os === 'android' && bridge() !== null;

export function formFactor(): FormFactor | null {
  const form = platform().form as FormFactor;
  return FORMS.includes(form) ? form : null;
}

function ask(call: (b: Bridge, token: string) => void): Promise<string> {
  const b = bridge();
  if (!b) return Promise.resolve('');
  const token = `t${++serial}`;
  return new Promise((done) => {
    waiting.set(token, done);
    call(b, token);
  });
}

export const termuxAllow = (): Promise<string> => ask((b, t) => b.termuxAllow(t));
export const termuxRun = (id: string): Promise<boolean> => ask((b, t) => b.termuxRun(t, id)).then((said) => said === 'ok');

export async function termuxCheck(): Promise<TermuxState> {
  const said = await ask((b, t) => b.termuxCheck(t));
  try {
    return JSON.parse(said) as TermuxState;
  } catch {
    return { installed: false, permitted: false, answered: false, agents: [], steps: [], note: 'Termux did not answer.' };
  }
}

function base64(bytes: Uint8Array): string {
  let out = '';
  for (let i = 0; i < bytes.length; i += 0x8000) out += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(out);
}

export async function saveBlob(blob: Blob, name: string, share = false): Promise<string> {
  const data = base64(new Uint8Array(await blob.arrayBuffer()));
  const mime = blob.type || 'application/octet-stream';
  return ask((b, t) => (share ? b.share(t, name, mime, data) : b.save(t, name, mime, data)));
}

function apply(): void {
  const root = document.documentElement;
  const now = formFactor();
  for (const f of FORMS) {
    const want = f === now;
    if (root.classList.contains(`ft-form-${f}`) !== want) root.classList.toggle(`ft-form-${f}`, want);
  }
}

function catchDownloads(): void {
  const click = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function (this: HTMLAnchorElement): void {
    const href = this.href;
    if (!this.hasAttribute('download') || !href) { click.call(this); return; }
    const name = this.download || href.split('/').pop()?.split('?')[0] || 'Document';
    void fetch(href).then((r) => r.blob()).then((blob) => saveBlob(blob, name)).catch(() => undefined);
  };
}

export function startAndroid(open: (paths: string[]) => void): void {
  if (!onAndroid()) return;
  apply();
  window.addEventListener('form-platform', apply);
  catchDownloads();
  const w = window as unknown as { __formtxtAndroidDone?: (token: string, label: string) => void; __formtxtOpen?: (paths: string[]) => void };
  w.__formtxtAndroidDone = (token, label) => {
    const done = waiting.get(token);
    waiting.delete(token);
    done?.(label);
  };
  w.__formtxtOpen = open;
}

export async function importInbox<T>(path: string): Promise<T> {
  return api.post<T>('/documents/import-inbox', { path });
}
