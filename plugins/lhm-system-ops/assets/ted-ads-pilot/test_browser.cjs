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
  console.log("Offline Chrome fixture passed");
 } finally {await browser.close();}
})().catch(e=>{console.error(e.message);process.exitCode=1;});
