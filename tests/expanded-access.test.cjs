// #18: one view for everything, and nothing of Steam's opens under our windows.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');
const ts = require('typescript');

const compile = file => ts.transpileModule(fs.readFileSync(path.join(__dirname, '../src', file), 'utf8'),
  { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, jsx: ts.JsxEmit.React,
    jsxFactory: 'h', jsxFragmentFactory: 'null' } }).outputText;

function load() {
  const calls = [], shown = [];
  const Navigation = Object.fromEntries(['CloseSideMenus', 'Navigate', 'NavigateToExternalWeb', 'NavigateBack']
    .map(name => [name, arg => calls.push([name, arg])]));
  const steam = { Navigation, showModal: element => {
    const modal = { element, Close: () => calls.push(['close', shown.indexOf(modal)]) };
    shown.push(modal);
    return modal;
  } };
  const events = [];
  const globals = { window: { dispatchEvent: e => events.push(e) }, console,
    CustomEvent: class { constructor(type, init) { this.type = type; this.detail = init.detail; } },
    h: (type, props) => ({ type, props }) };
  const modules = {};
  const run = (file, need) => {
    const context = vm.createContext({ ...globals, exports: {}, require: need });
    vm.runInContext(compile(file), context);
    return context.exports;
  };
  modules.access = run('expandedAccess.ts', () => steam);
  modules.view = run('SkullKeyExpanded.tsx', name =>
    name === 'decky-frontend-lib' ? steam : name === './expandedAccess' ? modules.access
      : name === './deferredView' ? { deferredView: () => ({ schedule() {}, cancel() {} }) } : {});
  return { ...modules, calls, shown, events };
}

test('a request says which section to show', () => {
  const { access, events } = load();
  access.requestSkullKeyExpanded('downloads');
  assert.equal(events[0].type, access.EXPANDED_EVENT);
  assert.equal(events[0].detail.section, 'downloads');
});

test('an open view changes section, and a game page above it closes', () => {
  const { access, view, shown, calls } = load();
  view.openSkullKeyExpanded({}, 'store:a');
  const selected = [];
  shown[0].element.props.mounted(s => selected.push(s));
  let closed = 0;
  access.trackWindow(() => closed++);
  view.openSkullKeyExpanded({}, 'downloads');
  assert.equal(shown.length, 1);
  assert.deepEqual(selected, ['downloads']);
  assert.equal(closed, 1);
  assert.ok(!calls.some(c => c[0] === 'close'));
});

test('our windows close before a Steam page opens, then the view can open again', () => {
  for (const [go, name] of [['goToSteamPage', 'Navigate'], ['goToWebPage', 'NavigateToExternalWeb']]) {
    const { access, view, shown, calls } = load();
    view.openSkullKeyExpanded({});
    const unmount = shown[0].element.props.mounted(() => {});
    access[go]('/x');
    const names = calls.map(c => c[0]);
    assert.ok(names.indexOf('close') >= 0 && names.indexOf('close') < names.indexOf(name));
    view.openSkullKeyExpanded({});
    assert.equal(shown.length, 2);
    unmount();                                   // Steam removes the first one late
    view.openSkullKeyExpanded({});
    assert.equal(shown.length, 2, 'the second view is still known as open');
    assert.equal(access.leaveSkullKey(), true);
    assert.equal(access.leaveSkullKey(), false);
  }
});

test('no other file navigates by itself', () => {
  const root = path.join(__dirname, '../src');
  for (const file of fs.readdirSync(root, { recursive: true }).map(String).filter(f => /\.tsx?$/.test(f))) {
    const text = fs.readFileSync(path.join(root, file), 'utf8');
    assert.ok(!/\/(skullkey-downloads|about-skullkey|skullkey-content)\b/.test(text), file + ': removed page');
    if (!/expandedAccess\.ts$|LoginContent\.tsx$|GameDetailsItem\.tsx$/.test(file))
      assert.ok(!/Navigation\.(Navigate|NavigateToExternalWeb)\(/.test(text), file + ': use goToSteamPage / goToWebPage');
  }
});
