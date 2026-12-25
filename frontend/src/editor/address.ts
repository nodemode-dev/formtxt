const NOT_AN_ADDRESS = /^(javascript|vbscript|data):/i;

export function address(href: unknown): { href?: string } {
  const at = String(href ?? '');
  return NOT_AN_ADDRESS.test(at.replace(/[\u0000-\u0020]+/g, '')) ? {} : { href: at };
}
