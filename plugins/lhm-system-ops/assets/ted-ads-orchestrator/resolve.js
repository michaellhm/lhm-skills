// Resolve the requested child only. Never follow a page-provided link.
function resolveCustomer(c) {
  const u = new URL(location.href);
  if (/^accounts\.google\.com(\.au)?$/.test(u.hostname)) return 'login';
  if (u.origin !== 'https://ads.google.com' || u.searchParams.get('ocid') !== c.ocid ||
      u.pathname !== '/aw/accounts' || u.searchParams.getAll('ocid').length !== 1) return 'route_mismatch';
  if (document.querySelector('[aria-modal=true]')) return 'blocked';
  const norm = x => (x || '').trim().replace(/\s+/g,' ');
  const fmt = s => s.replace(/^(\d{3})(\d{3})(\d{4})$/,'$1-$2-$3');
  const id = fmt(c.customer);
  const text = norm(document.body?.innerText);
  if (!text.includes(fmt(c.manager))) return 'manager_unverified';
  if (!text.includes(id)) {
    if (text.includes(c.name)) return 'name_only';
    // The account table virtualises its visible rows. Scroll only that table.
    const rows = [...document.querySelectorAll('tr,[role=row],.particle-table-row')];
    let moved = false;
    for (const row of rows) {
      if (!/\b\d{3}-\d{3}-\d{4}\b/.test(row.innerText || '')) continue;
      for (let el = row.parentElement; el && el !== document.body; el = el.parentElement) {
        if (el.clientHeight < 100 || el.scrollHeight <= el.clientHeight) continue;
        const before = el.scrollTop;
        el.scrollTop += Math.floor(el.clientHeight * 0.75);
        if (el.scrollTop > before) { moved = true; break; }
      }
      if (moved) break;
    }
    if (moved) return 'scrolling';
    const controls = [...document.querySelectorAll('button,[role=button]')].filter(el=>
      el.getClientRects().length && /^next page$/i.test((el.getAttribute('aria-label')||el.title||'').trim())
      && !el.disabled && !el.closest('[disabled],[aria-disabled=true]'));
    if (controls.length === 1 && u.pathname === '/aw/accounts' && rows.length) {
      controls[0].click();
      return 'paging';
    }
    return 'customer_not_visible';
  }
  const routes = new Set();
  let match = 'no_anchor';

  for (const a of document.querySelectorAll('a[href]')) {
    if (!a.getClientRects().length) continue;
    if (!norm(a.innerText).includes(c.name)) continue;
    match = 'no_row';
    let row = a;
    while (row && !norm(row.innerText).includes(id)) row = row.parentElement;
    if (!row || row === document.body) continue;
    const line = norm(row?.innerText);
    if (!line.includes(id) || !line.includes(c.name) ||
        (line.match(/\b\d{3}-\d{3}-\d{4}\b/g) || []).some(n => n !== id) ||
        !norm(a.innerText).includes(c.name)) continue;
    match = 'child_link_unverified';
    const link = new URL(a.href, u);
    if (link.origin !== u.origin || !link.pathname.startsWith('/aw/') ||
        link.searchParams.getAll('ocid').length !== 1) continue;
    const child = link.searchParams.get('ocid');
    if (/^[1-9][0-9]{0,18}$/.test(child) && child !== c.ocid) routes.add(child);
  }
  return routes.size === 1 ? [...routes][0] : match;
}
