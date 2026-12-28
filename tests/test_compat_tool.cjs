// Steam clients since 2026-12-21: SpecifyCompatTool(id, "") leaves a shortcut
// that does not start, and GetAvailableCompatTools is gone.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');
const ts = require('typescript');
const SRC = path.join(__dirname, '../src');
const compiled = ts.transpileModule(fs.readFileSync(path.join(SRC, 'Utils/compat.ts'), 'utf8'), {
    compilerOptions: { target: ts.ScriptTarget.ES2020, module: ts.ModuleKind.CommonJS }
}).outputText;

function load({ chosen = '', tool = '', tools, silent = false } = {}) {
    const calls = [];
    const Apps = {
        AddShortcut: async (...a) => { calls.push(['add', ...a]); return 99; },
        SetShortcutName: (...a) => calls.push(['name', ...a]),
        SpecifyCompatTool: (...a) => calls.push(['tool', ...a]),
        // Steam may answer before RegisterForAppDetails returns.
        RegisterForAppDetails: (id, cb) => { if (!silent) cb({ strCompatToolName: tool }); return { unregister: () => calls.push(['off']) }; },
    };
    if (tools) Apps.GetAvailableCompatTools = async () => tools;
    const ctx = { exports: {}, clearTimeout, setTimeout: (f, ms) => setTimeout(f, Math.min(ms, 20)),
        SteamClient: { Apps }, settingsStore: { settings: { strCompatTool: chosen } },
        appDetailsCache: { FetchDataForApp: async () => {} }, appDetailsStore: { RequestAppDetails: async () => {} } };
    vm.runInNewContext(compiled, ctx);
    return { ...ctx.exports, calls };
}

test('Proton: the user\'s choice, then the old list, then Steam\'s default', async () => {
    assert.equal(await load({ chosen: 'GE-Proton11-1' }).defaultProton(), 'GE-Proton11-1');
    const tools = [{ strToolName: 'proton_experimental' }, { strToolName: 'proton_11' }];
    assert.equal(await load({ tools }).defaultProton(), 'proton_11');
    assert.equal(await load().defaultProton(), 'proton-stable');
    assert.equal(await load({ tools: [] }).defaultProton(), 'proton-stable');
});

test('a shortcut without a tool is left alone', async () => {
    const m = load();
    assert.equal(await m.nativeShortcut(5, 'LocalSend'), 5);
    assert.ok(!m.calls.some(c => ['add', 'tool'].includes(c[0])));
    assert.equal(await load({ silent: true }).nativeShortcut(5, 'LocalSend'), 5);
});

test('a shortcut stuck with Proton is replaced, never cleared', async () => {
    const m = load({ tool: 'proton_11' });
    assert.equal(await m.nativeShortcut(5, 'LocalSend'), 99);
    assert.ok(!m.calls.some(c => c[0] === 'tool'));
});

test('no code passes an empty tool to Steam', () => {
    for (const f of fs.readdirSync(SRC, { recursive: true }).filter(f => /\.tsx?$/.test(f))) {
        const code = fs.readFileSync(path.join(SRC, f), 'utf8').replace(/\/\/.*$/gm, '');
        assert.doesNotMatch(code, /SpecifyCompatTool\([^)\n]*(""|'')\s*\)/, f);
    }
});
