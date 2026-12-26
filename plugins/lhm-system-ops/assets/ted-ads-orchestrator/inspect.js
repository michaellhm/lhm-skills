// A pure screen projection. No caller-supplied selectors, script, clicks or text output.
function inspect(c) {
  const u = new URL(location.href), expected = new URL(c.url);
  if (/^accounts\.google\.com(\.au)?$/.test(u.hostname) ||
      document.querySelector('input[type=password]')) return 'login';
  if (u.origin !== 'https://ads.google.com' || u.origin !== expected.origin ||
      u.pathname !== expected.pathname) return 'route_mismatch';
  for (const [k, v] of expected.searchParams) {
    if (u.searchParams.getAll(k).length !== 1 || u.searchParams.get(k) !== v)
      return 'route_mismatch';
  }
  if (document.querySelector('[aria-modal=true]')) return 'blocked';
  const text = (document.body?.innerText || '').replace(/\s+/g,' ').trim();
  const id = c.customer.replace(/^(\d{3})(\d{3})(\d{4})$/,'$1-$2-$3');
  const ids = text.match(/\b\d{3}-\d{3}-\d{4}\b/g) || [];
  if (ids.some(x => x !== id)) {
    if (ids.every(x => x === id || x.replace(/-/g,'') === c.manager))
      return ids.includes(id) ? 'manager_and_customer' : 'manager_only';
    return 'wrong_customer';
  }
  if (!ids.includes(id) || !text.includes(c.name)) return 'account_unverified';
  if (c.screen === 'assets' && /\bAssets\b/.test(text)) return 'assets_screen_only';
  if (c.screen === 'script' && /\bScripts?\b/i.test(text)) return 'script_screen_only';
  if (c.screen !== 'conversion' || !text.includes('Conversion name ') ||
      !text.includes('Conversion type ID '+c.target+' ') ||
      !/\bDetails\b.*\bSettings\b/.test(text)) return 'entity_unverified';
  const count = [...text.matchAll(/\bCount (Every|One)\b/gi)];
  if (count.length !== 1) return 'count_unverified';
  return 'count_'+count[0][1].toLowerCase();
}
