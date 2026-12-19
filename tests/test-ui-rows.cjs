// Up and down keep the column in every row, and a Steam class with two names
// ("A- B-") still gives a valid rule.
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..', 'src');
let rows = 0;
for (const f of fs.readdirSync(root, { recursive: true }).filter((f) => f.endsWith('.tsx'))) {
  const src = fs.readFileSync(path.join(root, f), 'utf8');
  assert(!src.includes('flow-children="horizontal"'), `${f}: Steam only knows "row"`);
  for (const m of src.matchAll(/flow-children="row"/g)) {
    rows += 1;
    assert.match(src.slice(m.index), /^flow-children="row"\s+(\/\/[^\n]*\n\s*)*navEntryPreferPosition=\{2\}/, `${f}: a row must keep the column`);
  }
}
assert(rows > 10, `only ${rows} rows found`);
const kit = fs.readFileSync(path.join(root, 'Components/Kit.tsx'), 'utf8');
const cls = new Function('map', 'key', 'return ' + /const cls = \(map: any, key: string\) => (.+);/.exec(kit)[1]);
assert.strictEqual(cls({ Field: 'Aa- Bb-' }, 'Field'), '.Aa-');
assert.strictEqual(cls({}, 'Field'), '.sk-absent');
console.log('rows: ok');
