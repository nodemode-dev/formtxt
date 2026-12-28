type Invoke = (cmd: string, args?: Record<string, unknown>) => Promise<unknown>;
type Word = 'ready' | 'wait' | 'go' | 'stay';

let stayed = false;

function tell(word: Word): void {
  const invoke = (window as unknown as { __TAURI_INTERNALS__?: { invoke?: Invoke } }).__TAURI_INTERNALS__?.invoke;
  void invoke?.('close_answer', { word }).catch(() => undefined);
}

export function onWindowClose(save: () => Promise<boolean>): void {
  if (!('__TAURI_INTERNALS__' in window)) return;
  window.addEventListener('formtxt-close', () => {
    tell('wait');
    void save().catch(() => false).then((saved) => {
      stayed = !saved;
      tell(saved ? 'go' : 'stay');
    });
  });
  tell('ready');
}

export function askOnCloseAgain(): void {
  if (!stayed) return;
  stayed = false;
  tell('ready');
}
