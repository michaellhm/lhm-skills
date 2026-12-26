// Standalone staged test. Every request is fulfilled locally with a synthetic page.
const fs=require("node:fs"), assert=require("node:assert/strict");
const {chromium}=require("/opt/lhm-desktop/node_modules/playwright");
const fn=fs.readFileSync(__dirname+"/ads.js","utf8");
const c={name:"Fixture",label:"Example form",customer:"1234567890",conversion:"81"};
(async()=>{
 const browser=await chromium.launch({channel:"chrome",headless:true,chromiumSandbox:true});
 try {
  const p=await browser.newPage({serviceWorkers:"block"});
  const html='<header>Fixture 123-456-7890</header><h1>Example form</h1><form>Action optimisation<div role="radiogroup"><button type="button" role="radio" aria-checked="true">Primary</button> <button type="button" role="radio" aria-checked="false" onclick="document.querySelector(\'[role=radio]\').setAttribute(\'aria-checked\',false);this.setAttribute(\'aria-checked\',true);save.disabled=false">Secondary</button></div><button type="button">Cancel</button><button type="button" id="save" onclick="this.disabled=true" disabled>Save</button></form>';
  await p.route('**/*',route=>route.fulfill({body:html,contentType:'text/html'}));
  const act=(s,extra={})=>p.evaluate('('+fn+')('+JSON.stringify({...c,...extra})+',"'+s+'")');
  await p.goto("https://accounts.google.com/aw/conversions/detail?ctId=81");
  assert.equal(await act("select"),"login");
  await p.goto("https://ads.google.com/aw/conversions/detail?ctId=81");
  assert.equal(await act('save'),'unconfirmed');
  assert.equal(await act('select',{customer:'0000000000'}),'select_account');
  assert.equal(await act('select',{conversion:'88'}),'open_action');
  assert.equal(await act('select',{label:'Other'}),'open_action');
  assert.equal(await act('select'),'selected');
  assert.equal(await act('confirm'),'confirmed');
  assert.equal(await act('save'),'submitted');
  assert.equal(await act('save'),'unconfirmed');
  await p.evaluate(()=>document.body.append(" 123-123-1234"));
  assert.equal(await act('save'),'select_account');
  const settingsUrl="https://ads.google.com/aw/conversions/detail/settings?ctId=81";
  const editor='<header>Fixture 123-456-7890</header><h1>Example form</h1>'+
    '<nav>Details Settings Webpages</nav><div aria-hidden="true"><div>Conversion name</div><div>Example form</div></div>'+
    '<div>Conversion type ID</div><div>81</div><div>Source</div><div>Google Analytics (UA)</div>'+
    '<section><div>Action optimisation</div><div role="radiogroup">'+
    '<div role="radio" aria-checked="true"><span>Primary action used for bidding optimisation</span></div>'+
    '<div role="radio" aria-checked="false" onclick="document.querySelector(\'[role=radio]\').setAttribute(\'aria-checked\',false);this.setAttribute(\'aria-checked\',true);save.disabled=false"><span>Secondary action not used for bidding optimisation</span></div>'+
    '</div><button>Cancel</button><button id="save" onclick="this.disabled=true">Save</button></section>';
  await p.goto(settingsUrl);
  await p.setContent(editor);
  assert.equal(await act("select"),"open_action"); // original path remains strict
  assert.equal(await act("attended_inspect"),"primary_ready");
  assert.equal(await act("attended_save"),"unconfirmed");
  const hosts='<aside role="dialog" style="position:fixed;width:1px;height:1px"></aside>'.repeat(3);
  await p.setContent(editor+hosts);
  assert.equal(await act("attended_inspect"),"primary_ready");
  assert.equal(await act("attended_select",{customer:"9999999999"}),"select_account");
  assert.equal(await act("attended_select",{conversion:"82"}),"wrong_settings_url");
  for(const bad of [
    editor.replace("<h1>Example form","<h1>Other"),
    editor.replace("Conversion name","Other name"),
    editor.replace("Details Settings","Another page"),
    editor.replace("Example form</div>","Example form suffix</div>"),
    editor+'<aside role=dialog style="position:fixed">Attention</aside>',
    editor+'<aside role=dialog aria-modal=true style="position:fixed"></aside>',
    editor+'<aside role=dialog style="position:fixed"><button></button></aside>',
    editor+'<aside role=dialog style="position:fixed;inset:0;z-index:10"></aside>',
    editor.replace("<div>81</div>","<div>810</div>"),
    editor.replace("(UA)","(GA4)"),
    editor.replace("Secondary action","Wrong action"),
    editor.replace('aria-checked="false"','aria-checked="true"'),
    editor.replace('aria-checked="false"','aria-disabled="true" aria-checked="false"'),
    editor.replace("Cancel","Apply"),
    editor.replace("</section>",'<input type=text></section>'),
    editor.replace("</section>",'<div role=radio></div></section>'),
    editor+"<button>Save</button>",editor+"<p>Example form</p>",
    editor+"<aside role=dialog>Review</aside>",editor+"<span>555-555-5555</span>"
  ]) {
    await p.setContent(bad);
    assert.notEqual(await act("attended_select"),"selected");
    assert.notEqual(await act("attended_save"),"submitted");
  }
  for(const html of [editor,editor+hosts,editor.replace('id="save"','disabled id="save"')]) {
    await p.setContent(html);
    assert.equal(await act("attended_select"),"selected");
    assert.equal(await act("attended_confirm"),"confirmed");
    assert.equal(await act("attended_select"),"refused");
    await p.evaluate(()=>document.body.insertAdjacentHTML('beforeend','<button id="extra">Save</button>'));
    assert.notEqual(await act("attended_save"),"submitted");
    await p.evaluate(()=>document.getElementById('extra').remove());
    await p.evaluate(()=>document.body.insertAdjacentHTML('beforeend','<div id="cover" style="position:fixed;inset:0;z-index:10"></div>'));
    assert.equal(await act("attended_save"),"obstructed");
    await p.evaluate(()=>document.getElementById('cover').remove());
    assert.equal(await act("attended_save"),"submitted");
    assert.equal(await act("attended_save"),"unconfirmed");
  }
  await p.goto(settingsUrl+"&ctId=81");
  await p.setContent(editor);
  assert.equal(await act("attended_select"),"wrong_settings_url");
  console.log("Offline Chrome fixture passed");
 } finally {await browser.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
