const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
function files(dir) {
  return fs.readdirSync(dir,{withFileTypes:true}).flatMap(entry => {
    if (['.git','node_modules','__pycache__'].includes(entry.name)) return [];
    const name=path.join(dir,entry.name);
    return entry.isDirectory() ? files(name) : [name];
  });
}
test('current deliverables contain no Telegram credential or privileged endpoint', () => {
  const token = /[0-9]{6,12}:[A-Za-z0-9_-]{30,50}/;
  const endpoint = new RegExp('api\\.'+'telegram\\.org/bot','i');
  for (const file of files(root)) {
    const data=fs.readFileSync(file,'utf8');
    assert.equal(token.test(data),false,`Credential detected in ${path.relative(root,file)} (redacted)`);
    assert.equal(endpoint.test(data),false,`Privileged endpoint detected in ${path.relative(root,file)} (redacted)`);
  }
});
test('all generated interfaces keep insecure messaging disabled and contact reachable', () => {
  for (const prefix of ['', ...['zh-Hant','zh-Hans','ja','ko','de','fr','es','hi'].map(lang => `locales/${lang}/`)]) {
    for (const page of ['index','admin','contact']) {
      const data=fs.readFileSync(path.join(root,prefix,page+'.html'),'utf8');
      assert.doesNotMatch(data,/firebasejs|js\/admin\.js|id="(?:cp-msg|auth-pass|adm-msg)"/);
      assert.doesNotMatch(data,/Agent online|OPEN CHAT|Message queued|Message sent/);
      assert.ok(data.includes('href="contact.html"'));
    }
    const contact=fs.readFileSync(path.join(root,prefix,'contact.html'),'utf8');
    assert.ok(contact.includes('mailto:ash945512@gmail.com'));
  }
});
