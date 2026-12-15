import type { DockAppTab } from './dock/adapter';
import { onAndroid, termuxAllow, termuxCheck, termuxRun, type TermuxAgent } from './android';
import { cached, loadStatus, onStatus, type AIStatus } from './editor/ext/ai/state';
import { el, patchList, q, setHidden, setText } from './ui/dom';

const TERMUX_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7 10l3 2-3 2M12 15h5"/></svg>';
const PROVIDERS_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/></svg>';

function termuxTab(): DockAppTab {
  return {
    id: 'termux',
    label: 'Termux agents',
    icon: TERMUX_ICON,
    mount(host) {
      const box = el('<div class="ft-dock-own"><p class="ft-note" aria-live="polite">Asking Termux which agents it has.</p><ol class="ft-dock-own-steps" hidden></ol><div class="ft-dock-own-list"></div><div class="ft-dock-own-foot"><button class="ft-btn sm" type="button" data-t="allow" hidden>Allow</button><button class="ft-btn sm" type="button" data-t="check">Check Again</button></div></div>');
      host.append(box);
      const say = q(box, '.ft-note');
      const steps = q<HTMLOListElement>(box, '.ft-dock-own-steps');
      const list = q(box, '.ft-dock-own-list');
      const allow = q<HTMLButtonElement>(box, '[data-t="allow"]');
      const check = async (): Promise<void> => {
        setText(say, 'Asking Termux which agents it has.');
        const st = await termuxCheck();
        setHidden(allow, !st.installed || st.permitted);
        setHidden(steps, !st.steps.length);
        patchList(steps, st.steps, { key: (s) => s, create: (s) => { const li = document.createElement('li'); li.textContent = s; return li; }, update: () => undefined });
        patchList<TermuxAgent>(list, st.agents, {
          key: (a) => a.id,
          create: (a) => { const b = el<HTMLButtonElement>('<button class="ft-btn sm" type="button"></button>'); b.dataset.agent = a.id; b.textContent = `Start ${a.label}`; return b; },
          update: (node, a) => setText(node, `Start ${a.label}`),
        });
        if (!st.installed) setText(say, 'Claude Code, Codex, OpenCode and Grok Build run on this device inside Termux. Install Termux from F-Droid or GitHub, then check again.');
        else if (!st.answered) setText(say, st.note || 'Termux did not answer. Two steps let FormTxt start agents in it:');
        else if (!st.agents.length) setText(say, 'Termux has none of Claude Code, Codex, OpenCode or Grok Build yet. Install one in Termux, then check again.');
        else setText(say, 'Each agent starts in a new Termux session and asks you to sign in the first time.');
      };
      list.addEventListener('click', (ev) => {
        const b = (ev.target as HTMLElement).closest<HTMLButtonElement>('[data-agent]');
        if (b) void termuxRun(b.dataset.agent ?? '').then((ok) => { if (!ok) setText(say, `${(b.textContent ?? '').replace('Start ', '')} could not be started in Termux.`); });
      });
      allow.addEventListener('click', () => void termuxAllow().then(() => check()));
      q(box, '[data-t="check"]').addEventListener('click', () => void check());
      void check();
    },
  };
}

function providersTab(run: (id: string) => void): DockAppTab {
  return {
    id: 'providers',
    label: 'Providers',
    icon: PROVIDERS_ICON,
    mount(host) {
      const box = el('<div class="ft-dock-own"><p class="ft-note" data-p="state" aria-live="polite"></p><p class="ft-note" data-p="model"></p><div class="ft-dock-own-foot"><button class="ft-btn sm" type="button" data-p="settings">AI Settings</button><button class="ft-btn sm" type="button" data-p="panel">AI Panel</button></div></div>');
      host.append(box);
      const state = q(box, '[data-p="state"]');
      const model = q(box, '[data-p="model"]');
      const paint = (s: AIStatus): void => {
        setText(state, s.enabled ? `AI is on with ${s.name}.` : `AI is off. ${s.name} is chosen; turn AI on in AI Settings to use it.`);
        setText(model, s.model ? `Model: ${s.model}` : `Choose a model for ${s.name} in AI Settings.`);
      };
      onStatus(paint);
      if (!cached()) void loadStatus().catch(() => setText(state, 'FormTxt could not read its AI settings.'));
      q(box, '[data-p="settings"]').addEventListener('click', () => run('ai.settings'));
      q(box, '[data-p="panel"]').addEventListener('click', () => run('ai.togglePanel'));
    },
  };
}

export function ownTabs(run: (id: string) => void): () => DockAppTab[] {
  const providers = providersTab(run);
  const termux = termuxTab();
  return () => (onAndroid() ? [termux, providers] : [providers]);
}
