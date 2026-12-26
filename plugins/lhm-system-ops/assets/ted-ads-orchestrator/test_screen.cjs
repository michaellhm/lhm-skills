const vm = require('node:vm');
const assert = require('node:assert/strict');
const code = require('node:fs').readFileSync(__dirname + '/inspect.js','utf8');
const url = 'https://ads.google.com/aw/conversions/detail/settings?ocid=55&ascid=55&ctId=987';
const c = {name:'Example',customer:'0123456789',target:'987',screen:'conversion',url};
const page = 'Example 012-345-6789 Details Settings Conversion name Calls Conversion type ID 987 Count Every conversion';
function read(text=page, href=url, modal=false) {
  return vm.runInNewContext('('+code+')(c)', {c,URL,location:{href},
    document:{body:{innerText:text}, querySelector:s=>modal && s.includes('aria-modal')}});
}
assert.equal(read(),'count_every');
assert.equal(read(page.replace('Every','One')),'count_one');
assert.equal(read(page + ' Count One'),'count_unverified');
assert.equal(read(page.replace('987','986')),'entity_unverified');
assert.equal(read(page.replace('Example','Another')),'account_unverified');
assert.equal(read(page+' 111-111-1111'),'wrong_customer');
assert.equal(read(page,url+'&ctId=987'),'route_mismatch');
assert.equal(read(page,url.replace('ocid=55','ocid=56')),'route_mismatch');
assert.equal(read(page,url.replace('ads.google.com','example.com')),'route_mismatch');
assert.equal(read(page,'https://accounts.google.com/'),'login');
assert.equal(read(page,url,true),'blocked');
console.log('Screen projection tests passed');

const resolver = require('node:fs').readFileSync(__dirname + '/resolve.js','utf8');
function resolve({link = 'https://ads.google.com/aw/overview?ocid=66', rows=1,
                  extra='', owner='123-456-7890', path='/aw/accounts'} = {}) {
  const innerText = 'Example 012-345-6789'+extra;
  const a = {innerText:'Example', href:link, getClientRects:()=>[1], parentElement:{innerText}};
  const document = {querySelector:()=>null,body:{innerText: owner+' '+innerText},querySelectorAll:()=>Array(rows).fill(a)};
  return vm.runInNewContext('('+resolver+')(c)', {URL,document,location:{href:'https://ads.google.com'+path+'?ocid=55&ascid=55'},
    c:{...c,ocid:'55',manager:'1234567890'}});
}
assert.equal(resolve(),'66');
assert.equal(resolve({owner:'111-222-3333'}),'manager_unverified');
assert.equal(resolve({extra:' 111-222-3333'}),'no_row');
assert.equal(resolve({link:'https://example.com/aw/accounts?ocid=66'}),'child_link_unverified');
assert.equal(resolve({link:'https://ads.google.com/aw/accounts?ocid=55'}),'child_link_unverified');
assert.equal(resolve({link:'https://ads.google.com/aw/accounts?ocid=66&ocid=77'}),'child_link_unverified');
assert.equal(resolve({rows:0}),'no_anchor');
assert.equal(resolve({path:'/aw/other'}),'route_mismatch');
console.log('Client account routing tests passed');
