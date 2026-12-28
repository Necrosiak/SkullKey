// Text from the stores can never run anything in Steam's interface (#17).
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const assert = require('node:assert/strict');
const ts = require('typescript');
const src = p => fs.readFileSync(path.join(__dirname, '../src', p), 'utf8');
const box = { exports: {} };
vm.runInNewContext(ts.transpileModule(src('safeHtml.ts'), { compilerOptions: { target: 'ES2020', module: 'CommonJS' } }).outputText, box);
const text = v => ({ nodeType: 3, nodeValue: v, textContent: v });
const el = (localName, ...childNodes) => ({ nodeType: 1, localName, childNodes, textContent: 'flat', attributes: [{ name: 'onerror', value: 'x' }] });
const show = nodes => JSON.stringify(box.exports.toElements(nodes, (t, p, ...c) => ({ t, p: Object.keys(p), c })));

assert.equal(show([el('p', el('b', text('Hi')), el('br'))]), '[{"t":"p","p":["key"],"c":[{"t":"b","p":["key"],"c":["Hi"]},{"t":"br","p":["key"],"c":[]}]}]');
for (const bad of ['script', 'style', 'iframe', 'object', 'svg', 'template']) assert.equal(show([el(bad, text('alert(1)'))]), '[]');
assert.equal(show([el('a', text('link')), el('img'), { nodeType: 8 }]), '["link"]');     // unknown tags keep only their text
let deep = text('end'); for (let i = 0; i < 5000; i++) deep = el('div', deep);
assert.match(show([deep]), /flat/);

for (const f of ['HtmlContent.tsx', 'Components/ErrorDisplay.tsx', 'Components/GameDisplay.tsx']) {
  assert.doesNotMatch(src(f), /dangerouslySetInnerHTML/);
  assert.match(src(f), /safeHtml\(/);
}
// What is left only ever receives our own translations.
for (const m of src('About.tsx').matchAll(/dangerouslySetInnerHTML=\{\{ __html: (.*?) \}\}/g)) assert.match(m[1], /^t\("\w+"\)$/);
console.log('safe html ok');
