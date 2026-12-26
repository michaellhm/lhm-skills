// Offline. No routing through a live Google service, real account or saved user profile.
const assert = require("node:assert/strict");
const {chromium} = require("/opt/lhm-desktop/node_modules/playwright");
const path = require("node:path");
const home = process.env.HOME;
const dir = path.join(home, "synthetic");
const origin = "https://ads.google.com";
const marker = "demo-session";
async function run(profile, test) {
  const ctx = await chromium.launchPersistentContext(profile, {
    channel:"chrome",headless:false,chromiumSandbox:true, serviceWorkers:"block"
  });
  try {
    const page = ctx.pages()[0] || await ctx.newPage();
    await ctx.route("**/*", r => r.fulfill({body:"<p>synthetic</p>",contentType:"text/html"}));
    await test(page);
  } finally { await ctx.close(); }
}
const read = page => page.evaluate(()=>localStorage.getItem("fixture"));
const hasDemo = page => page.evaluate(()=>document.cookie.split("; ").includes("synthetic=yes"));
(async()=>{
  assert.equal(home,"/run/lhm-ted-ads-browser-fixture");
  await run(dir,async page=>{
    for (const url of ["https://accounts.google.com/",
                       "https://accounts.google.com.au/accounts/SetSID?demo=ok",
                       origin+"/aw/conversions"]) {
      await page.goto(url);
      assert.equal(await page.locator("p").innerText(),"synthetic");
    }
    assert.equal(await read(page),null);
    assert.equal(await hasDemo(page),false);
    await page.evaluate(v=>{
      localStorage.setItem("fixture",v);
      document.cookie="synthetic=yes; Path=/; Max-Age=180; Secure; SameSite=Lax";
    },marker);
    for (const url of ["https://mail.google.com/","https://drive.google.com/","https://example.com/",
                       "https://accounts.google.com.au/",
                       "https://accounts.google.com.au/accounts/Other",
                       "https://accounts.google.com.au/accounts/setsid",
                       "https://child.accounts.google.com.au/accounts/SetSID",
                       "http://accounts.google.com.au/accounts/SetSID",
                       "https://accounts.google.com.au:8443/accounts/SetSID"]) {
      await assert.rejects(page.goto(url),/ERR_BLOCKED_BY_ADMINISTRATOR/);
    }
  });
  await run(dir,async page=>{
    await page.goto(origin);
    assert.equal(await read(page),marker);
    assert.equal(await hasDemo(page),true);
  });
  await run(path.join(home,"separate"), async page=>{
    await page.goto(origin);
    assert.equal(await read(page),null);
    assert.equal(await hasDemo(page),false);
  });
  console.log("Synthetic profile reopened, separate profile blank, Ads and sign-in including the Australian SetSID redirect allowed, other destinations blocked.");
})().catch(e=>{console.error(e.message); process.exitCode=1;});
