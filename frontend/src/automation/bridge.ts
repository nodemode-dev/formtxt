import type { CommandRegistry } from '../engine/registry';
import { asAgent } from './actor';
import { mirrorCatalogue } from './catalogue';
import { outsideAgents } from '../dock-adapter';
import { keyedSocket } from '../io/window-key';

function safe(value: unknown): unknown {
  if (value === undefined) return null;
  try {
    return JSON.parse(JSON.stringify(value));
  } catch {
    return String(value);
  }
}

export function connectBridge(reg: CommandRegistry): void {
  let delay = 500;
  const open = (): void => {
    const proto = location.protocol === 'https:' ? 'wss' : 'ws';
    const ws = keyedSocket(`${proto}://${location.host}/api/live`);
    ws.onopen = () => { delay = 500; void mirrorCatalogue(reg).catch(() => undefined); };
    ws.onmessage = async (ev) => {
      let msg: { t?: string; id?: string; command?: string; params?: Record<string, unknown> };
      try { msg = JSON.parse(String(ev.data)); } catch { return; }
      if (msg.t === 'withdrawn' && msg.id && msg.command === '__consent__') { outsideAgents.gone(msg.id); return; }
      if (msg.t !== 'run' || !msg.id || !msg.command) return;
      if (msg.command === '__consent__') {
        const id = msg.id;
        outsideAgents.arrive(id, msg.params ?? {}, (result) => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify({ t: 'result', id, ok: true, result })); });
        return;
      }
      try {
        const declared = reg.get(msg.command)?.params ?? [];
        const takes = new Set(declared.filter((p) => p.path !== true).map((p) => p.name));
        const refused = Object.keys(msg.params ?? {}).filter((k) => !takes.has(k));
        if (refused.length) throw new Error(`${msg.command} does not take ${refused.join(', ')} from an agent.`);
        const result = await asAgent(async () => reg.run(msg.command!, msg.params ?? {}));
        ws.send(JSON.stringify({ t: 'result', id: msg.id, ok: true, result: safe(result) }));
      } catch (e) {
        ws.send(JSON.stringify({ t: 'result', id: msg.id, ok: false, error: (e as Error).message }));
      }
    };
    ws.onclose = () => { outsideAgents.lost(); window.setTimeout(open, delay); delay = Math.min(delay * 2, 10000); };
  };
  open();
}
