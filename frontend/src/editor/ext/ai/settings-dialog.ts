import { Dialog } from '../../../ui/dialog';
import { el, setHidden, setText } from '../../../ui/dom';
import { toast } from '../../../ui/toast';
import { api } from '../../../io/api';
import { ADD_CUSTOM, listModels, loadStatus, saveSettings, type AIStatus } from './state';

export async function openSettings(): Promise<void> {
  const s = await loadStatus();
  const d = new Dialog('AI settings', 520);
  const on = el<HTMLInputElement>('<input type="checkbox" aria-label="Turn on AI">');
  const onRow = el('<label class="ft-pref-check"></label>');
  onRow.append(on, document.createTextNode(' Turn on AI features. While this is off, nothing is sent anywhere. When it is on, the text you ask about goes from this computer to the provider you set below.'));
  d.body.appendChild(onRow);
  const provider = el<HTMLSelectElement>('<select class="ft-input" aria-label="Provider"></select>');
  d.field('Provider', provider);
  const name = el<HTMLInputElement>('<input class="ft-input" type="text" spellcheck="false" autocomplete="off" maxlength="80">');
  d.field('Name of your provider', name);
  const nameRow = name.parentElement as HTMLElement;
  const remove = el<HTMLButtonElement>('<button class="ft-btn sm" type="button">Remove this provider</button>');
  d.body.appendChild(remove);
  const url = el<HTMLInputElement>('<input class="ft-input" type="text" spellcheck="false" autocomplete="off">');
  d.field('Address (leave empty for the provider default)', url);
  const key = el<HTMLInputElement>('<input class="ft-input" type="password" autocomplete="off" spellcheck="false">');
  d.field('API key (stored on this computer, never shown again)', key);
  const model = el<HTMLInputElement>('<input class="ft-input" type="text" spellcheck="false" autocomplete="off" list="ft-ai-models">');
  const list = el('<datalist id="ft-ai-models"></datalist>');
  d.field('Model', model);
  d.body.appendChild(list);
  const effort = el<HTMLSelectElement>('<select class="ft-input" aria-label="Effort"><option value="fast">Fast</option><option value="balanced">Balanced</option><option value="thorough">Thorough</option></select>');
  d.field('Default effort', effort);
  const imgUrl = el<HTMLInputElement>('<input class="ft-input" type="text" spellcheck="false" autocomplete="off" placeholder="Same as the provider when it is OpenAI-compatible">');
  d.field('Image address (OpenAI-compatible images endpoint)', imgUrl);
  const imgKey = el<HTMLInputElement>('<input class="ft-input" type="password" autocomplete="off" spellcheck="false">');
  d.field('Image API key (optional)', imgKey);
  const imgModel = el<HTMLInputElement>('<input class="ft-input" type="text" spellcheck="false" autocomplete="off" placeholder="such as gpt-image-1">');
  d.field('Image model', imgModel);
  const note = el('<p class="ft-ai-note" aria-live="polite"></p>');
  d.body.appendChild(note);
  let cur: AIStatus = s;

  const models = (ids: string[]): void => { list.replaceChildren(...ids.map((m) => { const o = document.createElement('option'); o.value = m; return o; })); };
  const choices = (st: AIStatus): void => {
    const want = [...st.providers.map((p) => `${p.id}\n${p.name}`), `${ADD_CUSTOM}\nAdd your own provider...`].join('\n\n');
    if (provider.dataset.list === want) return;
    provider.dataset.list = want;
    provider.replaceChildren(...st.providers.map((p) => new Option(p.kind === 'custom' ? `${p.name} (your own)` : p.name, p.id)), new Option('Add your own provider...', ADD_CUSTOM));
  };
  const paint = (st: AIStatus): void => {
    cur = st;
    on.checked = st.enabled;
    choices(st);
    provider.value = st.provider;
    setHidden(nameRow, st.kind !== 'custom');
    setHidden(remove, st.kind !== 'custom');
    name.value = st.kind === 'custom' ? st.name : '';
    url.value = st.baseUrl;
    url.placeholder = st.defaultBaseUrl || 'https://example.com/v1';
    key.placeholder = st.keySet ? 'A key is saved; paste a new one to replace it' : st.local ? 'Optional for a server on your own network' : `Paste your ${st.name} API key`;
    model.value = st.model;
    effort.value = st.effort;
    imgUrl.value = st.imageBaseUrl;
    imgKey.placeholder = st.imageKeySet ? 'A key is saved; paste a new one to replace it' : 'Uses the main key when empty';
    imgModel.value = st.imageModel;
    models(st.models);
  };
  paint(s);
  const fetchModels = (): void => { void listModels().then((r) => { if (r.provider === cur.provider) { models(r.models); if (r.said) setText(note, r.said); } }).catch(() => undefined); };
  fetchModels();
  provider.addEventListener('change', () => {
    const next = provider.value === ADD_CUSTOM ? { enabled: on.checked, addCustom: true } : { enabled: on.checked, provider: provider.value };
    void saveSettings(next).then((st) => { paint(st); fetchModels(); }).catch((e: Error) => { setText(note, e.message); paint(cur); });
  });
  remove.addEventListener('click', () => {
    void saveSettings({ removeProvider: cur.provider }).then((st) => { paint(st); fetchModels(); setText(note, 'The provider and its key are removed.'); }).catch((e: Error) => setText(note, e.message));
  });

  const patch = (): Record<string, unknown> => {
    const p: Record<string, unknown> = { enabled: on.checked, provider: cur.provider, baseUrl: url.value.trim(), model: model.value.trim(), effort: effort.value, imageBaseUrl: imgUrl.value.trim(), imageModel: imgModel.value.trim() };
    if (cur.kind === 'custom') p.name = name.value.trim();
    if (key.value.trim()) p.key = key.value.trim();
    if (imgKey.value.trim()) p.imageKey = imgKey.value.trim();
    return p;
  };
  const save = async (): Promise<AIStatus> => {
    const st = await saveSettings(patch());
    key.value = '';
    imgKey.value = '';
    paint(st);
    return st;
  };
  const test = d.button('Test connection', 'ghost', () => {
    setText(note, 'Testing...');
    test.disabled = true;
    void save().then(() => api.post<{ model: string }>('/ai/test')).then((r) => setText(note, `Connected. The provider answered with model ${r.model}.`))
      .catch((e: Error) => setText(note, e.message)).finally(() => { test.disabled = false; });
  });
  d.button('Cancel', 'ghost', () => d.close());
  d.button('Save', 'primary', () => {
    void save().then((st) => { d.close(); toast(st.enabled ? 'AI is on.' : 'AI is off.'); }).catch((e: Error) => setText(note, e.message));
  });
  setHidden(note, false);
  d.open(on);
}
