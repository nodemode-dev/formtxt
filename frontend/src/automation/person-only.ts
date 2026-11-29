export const PERSON_ONLY = ['view.terminal', 'view.newterminal', 'agent.claudecode', 'agent.chat', 'terminal.', 'claudecode.', 'chat.', 'cloud.set', 'password.set', 'password.remove'];

export function personOnly(id: string): boolean {
  const v = String(id).trim().toLowerCase();
  return PERSON_ONLY.some((p) => v.startsWith(p));
}
