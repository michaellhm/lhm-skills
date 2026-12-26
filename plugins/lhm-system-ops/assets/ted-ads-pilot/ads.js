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
  // Reviewed, attended Settings editor. This route never follows links or opens
  // other controls. It is separate from the original disabled-Save editor.
  if (step.startsWith("attended_")) {
    if (location.pathname!=="/aw/conversions/detail/settings" ||
        !matches(new URL(location.href)) ||
        new URL(location.href).searchParams.get("ctId")!==c.conversion)
      return "wrong_settings_url";
    // Ads mounts empty fixed-position dialog hosts even on a clean page.
    // Reject real dialogs, focused contents, active controls and any overlay
    // that obscures the intended click. Do not dismiss anything automatically.
    const blocking=all(document,'[role=dialog],[aria-modal=true]').some(el=>
      el.getAttribute('aria-modal')==='true' || getComputedStyle(el).position!=='fixed' ||
      text(el)!=="" || el.contains(document.activeElement) ||
      all(el,'button,[role=button],a[href],input,textarea,select,iframe,[contenteditable=true]').length);
    if (blocking) return "dialog_open";
    function unobstructed(el) {
      el.scrollIntoView({block:"center",inline:"nearest",behavior:"instant"});
      const r=el.getBoundingClientRect();
      return r.width>0 && r.height>0 &&
        el.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
    }
    // Two visible occurrences are expected. Verify the heading and separately
    // labelled row, plus the immutable type ID and Analytics source on the page.
    const elements=[...document.body.querySelectorAll("*")];
    function leaves(label) {
      const found=elements.filter(el=>norm(el.textContent||"")===label && visible(el) && text(el)===label);
      return found.filter(e=>!found.some(f=>e!==f && e.contains(f)));
    }
    // Google marks the inactive name row as inaccessible while another
    // section is expanded. Match its rendered text in order, independently
    // of the heading before the tabs. Hidden DOM text is not evidence.
    const parts=screen.split(c.label);
    const rendered=elements.filter(el=>el.getClientRects().length &&
        getComputedStyle(el).visibility==="visible" && text(el)===c.label);
    const distinct=rendered.filter(e=>!rendered.some(f=>e!==f && e.contains(f)));
    if (distinct.length!==2 || parts.length!==3 || !parts[0].endsWith(" ") || !parts[1].startsWith(" ") ||
        !parts[1].endsWith(" Conversion name ") || !parts[2].startsWith(" ") ||
        !/\bDetails\b.*\bSettings\b/.test(parts[1]) ||
        screen.split("Conversion name").length!==2 ||
        !parts[2].includes("Conversion type ID "+c.conversion+" ")) return "name_mismatch";
    const follows=(a,b)=>a && b && !!(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING);
    if (screen.split("Conversion type ID").length!==2 ||
        !screen.includes("Source Google Analytics (UA)")) return "type_mismatch";
    const primary="Primary action used for bidding optimisation";
    const secondary="Secondary action not used for bidding optimisation";
    const first=one(leaves(primary)), second=one(leaves(secondary));
    if (!first || !second || !follows(first,second)) return "open_optimisation";
    const buttons='button,[role=button],material-button';
    const controls=(root,label)=>all(root,buttons).filter(b=>text(b)===label);
    // Find the smallest self-contained expansion, not a page-wide Save.
    let panel=first.parentElement;
    while (panel && panel!==document.body && !(panel.contains(second) &&
        text(panel).includes("Action optimisation") && controls(panel,"Save").length &&
        controls(panel,"Cancel").length)) panel=panel.parentElement;
    if (!panel || panel===document.body || text(panel).includes(c.label) ||
        text(panel).length>1800 || text(panel).split("Action optimisation").length!==2 ||
        all(panel,'input:not([type=radio]),textarea,select,[role=checkbox],[role=combobox],[role=switch],[contenteditable=true]').length)
      return "unexpected_panel";
    const save=one(controls(panel,"Save")), cancel=one(controls(panel,"Cancel"));
    if (!save || !enabled(cancel) || controls(document,"Save").length!==1 ||
        controls(document,"Cancel").length!==1) return "unexpected_buttons";
    const radios=all(panel,'[role=radio],input[type=radio]');
    if (radios.length!==2) return "unexpected_radios";
    function bound(option,label) {
      // Require each label and its corresponding radio in the same option.
      for (let e=label;e && e!==panel;e=e.parentElement)
        if (e.contains(option)) return !e.contains(option===radios[0]?second:first) &&
          !e.contains(radios[0]===option?radios[1]:radios[0]);
      return false;
    }
    const [a,b]=radios;
    if (!bound(a,first) || !bound(b,second) || !enabled(a) || !enabled(b))
      return "option_mismatch";
    const checked=e=>e.matches('input[type=radio]')?String(e.checked):e.getAttribute("aria-checked");
    const before=checked(a)==="true" && checked(b)==="false";
    const after=checked(a)==="false" && checked(b)==="true";
    if (step==="attended_inspect")
      return before?"primary_ready":after?"secondary_selected":"ambiguous_selection";
    if (step==="attended_select" && before) {
      if (!unobstructed(b)) return "obstructed";
      b.click();
      return "selected";
    }
    if (!after || !enabled(save)) return "unconfirmed";
    if (step==="attended_confirm") return unobstructed(save)?"confirmed":"obstructed";
    if (step==="attended_save") {
      if (!unobstructed(save)) return "obstructed";
      save.click();
      return "submitted";
    }
    return "refused";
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
