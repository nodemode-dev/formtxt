const HEADER = 'X-Formtxt-Window-Key';
const STORE = 'formtxt-window-key';

let key = '';
let signing: Uint8Array | null = null;

function remembered(): string {
  try { return sessionStorage.getItem(STORE) ?? ''; } catch { return ''; }
}

function remember(value: string): void {
  try { sessionStorage.setItem(STORE, value); } catch { return; }
}

async function stillWorks(): Promise<boolean> {
  try {
    const res = await fetch('/api/collab/links?doc=d_0', { headers: keyHeaders() });
    return res.ok;
  } catch { return false; }
}

function claimCode(): string {
  const found = /(?:^#|&)claim=([A-Za-z0-9_-]{16,})/.exec(location.hash);
  if (!found) return '';
  const rest = location.hash.replace(/(?:^#|&)claim=[A-Za-z0-9_-]+/, '').replace(/^&/, '');
  history.replaceState(history.state, '', location.pathname + location.search + (rest ? `#${rest}` : ''));
  return found[1];
}

async function claimKey(code: string): Promise<void> {
  if (!code) return;
  try {
    const res = await fetch('/api/window/key', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ code }) });
    const body = res.ok ? await res.json() as { key?: unknown } : {};
    if (typeof body.key === 'string' && body.key) { key = body.key; remember(key); }
  } catch { key = ''; }
}

async function loadSigningKey(): Promise<void> {
  try {
    const res = await fetch('/api/window/tickets', { method: 'POST', headers: keyHeaders() });
    const body = res.ok ? await res.json() as { key?: unknown } : {};
    if (typeof body.key !== 'string' || !body.key) return;
    const raw = atob(body.key.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - (body.key.length % 4)) % 4));
    signing = Uint8Array.from(raw, (c) => c.charCodeAt(0));
  } catch { signing = null; }
}

export const signingKey = (): Uint8Array | null => signing;

export async function loadWindowKey(): Promise<void> {
  const holder = window as unknown as { __FORMTXT_WINDOW_KEY?: unknown };
  const given = holder.__FORMTXT_WINDOW_KEY;
  delete holder.__FORMTXT_WINDOW_KEY;
  const code = claimCode();
  key = typeof given === 'string' ? given : '';
  if (!key) {
    key = remembered();
    if (!key || !await stillWorks()) { key = ''; await claimKey(code); }
  }
  if (key) await loadSigningKey();
}

export const keyHeaders = (): Record<string, string> => (key ? { [HEADER]: key } : {});

export function keyedSocket(url: string): WebSocket {
  const ws = new WebSocket(url);
  ws.addEventListener('open', () => ws.send(JSON.stringify({ type: 'key', key })));
  return ws;
}
