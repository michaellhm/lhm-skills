// Pure fixed operations only. Never run code furnished by an agent or the page.
function act(c, step) {
  if (location.origin !== "https://ads.google.com" ||
      !location.pathname.startsWith("/aw/") ||
      document.querySelector("input[type=password]")) return "login";
  const visible = e => e && e.getClientRects().length &&
    getComputedStyle(e).visibility === "visible" && !e.closest("[inert],[aria-hidden=true]");
  const all = (root,css) => [...root.querySelectorAll(css)].filter(visible);
  const norm = x => x.trim().replace(/\s+/g," ");
  const text = e => norm(e.innerText || "");
  const one = xs => xs.length === 1 ? xs[0] : null;
  const enabled = e => e && !e.disabled && !e.closest("[aria-disabled=true],[disabled]");
  const button = (el,re) => one(all(el,"button,[role=button]").filter(b=>re.test(text(b)) && enabled(b)));
  if (!document.body) return "loading";
  const screen = text(document.body);
  const id = c.customer.replace(/^(\d{3})(\d{3})(\d{4})$/, "$1-$2-$3");
  const marker = screen.match(/\b\d{3}-\d{3}-\d{4}\b/g) || [];
  if (!marker.includes(id) || marker.some(n=>n!==id) || !screen.includes(c.name)) return "select_account";
  if (step === "ready") return "ready";
  if (!/^\/aw\/conversions(?:\/|$)/.test(location.pathname)) return "open_action";
  // Require the exact conversion in the URL, not a tracking tag or just a matching name.
  function matches(u) {
    const fields = [...u.searchParams].filter(([k])=>/^(ctId|conversionActionId|conversionId)$/i.test(k));
    return u.origin===location.origin && /^\/aw\/conversions\//.test(u.pathname) &&
           fields.length===1 && fields[0][1]===c.conversion;
  }
  if (!matches(new URL(location.href))) {
    if (step !== "open") return "open_action";
    const link=one(all(document,"a[href]").filter(a=>text(a)===c.label && matches(new URL(a.href)) &&
                      (!a.target || a.target==="_self")));
    if (!link) return "open_action";
    link.click();
    return "opened";
  }
  if (!screen.includes(c.label) || screen.split(c.label).length!==2 || !all(document, "h1,h2,[role=heading],title-bar,.title").some(e=>text(e)===c.label)) return "open_action";
  if (step==="open") return "opened";
  if (step==="settings") {
    const tab=one(all(document,"[role=tab]").filter(e=>/^Settings$/i.test(text(e))));
    if (enabled(tab) && tab.getAttribute("aria-selected")==="false") tab.click();
    return "settings";
  }
  if (step==="edit") {
    const edit=button(document,/^Edit settings$/i);
    if (edit) edit.click();
    return "edit";
  }
  if (step==="expand") {
    const expand=one(all(document,"[aria-expanded=false]").filter(e=>/^Action optimi[sz]ation\b/i.test(text(e))));
    if (enabled(expand)) expand.click();
    return "expand";
  }
  const groups=all(document,"[role=radiogroup],fieldset").filter(e=>/\bPrimary\b/i.test(text(e)) &&
       /\bSecondary\b/i.test(text(e)) && text(e).length<650);
  const group=one(groups);
  if (!group || !/\bAction optimi[sz]ation\b/i.test(screen)) return "unknown_editor";
  const panel=group.closest("form,[role=dialog],material-expansionpanel,[role=region]");
  if (!panel || !/Action optimi[sz]ation/i.test(text(panel))) return "unknown_editor";
  if (all(panel,"[role=radiogroup],fieldset").length!==1 || all(panel,"input:not([type=radio]),textarea,[role=checkbox],[role=combobox]").length) return "unknown_editor";
  const save=button(panel,/^Save$/i);
  const radios=all(group,"[role=radio]");
  const first=one(radios.filter(e=>/^Primary\b/i.test(text(e))));
  const second=one(radios.filter(e=>/^Secondary\b/i.test(text(e))));
  if (radios.length!==2 || !first || !enabled(second) || !button(panel,/^Cancel$/i)) return "unknown_editor";
  const isOn=e=>e.getAttribute("aria-checked")==="true";
  const isOff=e=>e.getAttribute("aria-checked")==="false";
  if (step==="select") {
    const disabledSave=one(all(panel,"button,[role=button]").filter(e=>/^Save$/i.test(text(e)) && !enabled(e)));
    if (save || !disabledSave || !isOn(first) || !isOff(second)) return "not_clean";
    second.click();
    return "selected";
  }
  if (!save || !isOff(first) || !isOn(second)) return "unconfirmed";
  if (step==="confirm") return "confirmed";
  if (step==="save") { save.click(); return "submitted"; }
  return "refused";
}
