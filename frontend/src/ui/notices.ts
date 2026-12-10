import { el, q, setText } from './dom';
import { keyHeaders } from '../io/window-key';

const FAILED = 'The notices could not be loaded. THIRD-PARTY-NOTICES.txt beside the app holds the same text.';

async function noticesText(): Promise<string> {
  const res = await fetch('/api/notices', { headers: keyHeaders() });
  if (!res.ok) throw new Error(res.statusText);
  return res.text();
}

export function thirdPartyNotices(): HTMLDetailsElement {
  const section = el<HTMLDetailsElement>('<details class="ft-wc-notices"><summary>Third-party notices</summary><pre class="ft-wc-notices-text" tabindex="0">Loading the notices...</pre></details>');
  const text = q(section, '.ft-wc-notices-text');
  let asked = false;
  section.addEventListener('toggle', () => {
    if (!section.open || asked) return;
    asked = true;
    noticesText()
      .then((body) => setText(text, body))
      .catch(() => { asked = false; setText(text, FAILED); });
  });
  return section;
}
