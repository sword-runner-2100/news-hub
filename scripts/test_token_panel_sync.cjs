// 离线验证 tokenPanel 三来源共用批次时间、单一刷新定时器与 WorkBuddy 失败隔离。
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const page = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const take = (a, b) => page.slice(page.indexOf(a), page.indexOf(b, page.indexOf(a) + a.length));
const dataAndRender = take('/* usage-data-start */', '$("usageRange")?.addEventListener');
const scheduler = take('registerTokenSource("workbuddy"', '/* ---------------- 页面导航与阅读操作');
const site = [
  dataAndRender,
  scheduler,
  'this.__tokenUsage=TOKEN_USAGE; this.__renderTokenUsage=renderTokenUsage;'
].join('\n');

function snapshotHtml(snapshot) {
  return `/* usage-data-start */\nconst TOKEN_USAGE=${JSON.stringify(snapshot)};\n/* usage-data-end */`;
}

function bumpTool(snapshot, id, delta) {
  for (const wk of Object.keys(snapshot.windows)) {
    const row = snapshot.windows[wk].items[id];
    row.total += delta;
    row.input += delta;
  }
  const bd = (snapshot.breakdowns || {})[id] || {};
  for (const wk of Object.keys(bd)) {
    for (const group of [bd[wk].models, bd[wk].tasks]) {
      if (Array.isArray(group) && group.length) {
        group[0].total += delta;
        group[0].input += delta;
      }
    }
  }
  if (snapshot.daily180 && Array.isArray(snapshot.daily180[id])) snapshot.daily180[id][179] += delta;
}

function create(fetchImpl) {
  const elements = {};
  const get = id => elements[id] ??= {
    innerHTML: '', textContent: '', hidden: false,
    addEventListener() {}, setAttribute() {}
  };
  const intervals = [];
  const ctx = {
    document: {
      hidden: false,
      querySelectorAll: () => [],
      querySelector: () => null,
      getElementById: get
    },
    window: {},
    location: { href: 'https://news-hub.test/#tokenPanel' },
    URL,
    console,
    setInterval(fn, ms) { intervals.push({ fn, ms }); return intervals.length; },
    clearInterval() {},
    setTimeout,
    clearTimeout,
    fetch: fetchImpl,
    $: get
  };
  vm.runInNewContext(site, ctx);
  return { ctx, get, intervals };
}

function labels(html) {
  return [...html.matchAll(/data-token-updated="([^"]+)" data-timestamp="([^"]+)"[^>]*>([^<]+)</g)]
    .map(m => ({ id: m[1], timestamp: m[2], text: m[3] }));
}

test('三个 harness 共用批次时间、单一 5 分钟定时器且只注册一次', () => {
  const base = JSON.parse(JSON.stringify(vm.runInNewContext(
    take('/* usage-data-start */', '/* usage-data-end */') + ';TOKEN_USAGE', { }
  )));
  const { ctx, get, intervals } = create(async () => ({ ok: true, text: async () => snapshotHtml(base) }));
  ctx.__renderTokenUsage();
  const rows = labels(get('usageTools').innerHTML);
  assert.equal(rows.length, 3);
  assert.deepEqual(rows.map(r => r.id), ['codex', 'antigravity', 'workbuddy']);
  assert.ok(rows.every(r => r.timestamp === base.updated && r.text === `更新于 ${base.updated}`));
  assert.equal(ctx.window.TokenPanelBatch.intervalMs, 300000);
  assert.equal(intervals.length, 1);
  assert.equal(intervals[0].ms, 300000);
  const tokenBlock = take('let tokenRange="24h";', '/* ---------------- 页面导航与阅读操作');
  assert.equal((tokenBlock.match(/setInterval\(/g) || []).length, 1);
});

test('同一轮刷新同时更新三个来源时间，WorkBuddy 新数据生效', async () => {
  const initial = JSON.parse(JSON.stringify(vm.runInNewContext(
    take('/* usage-data-start */', '/* usage-data-end */') + ';TOKEN_USAGE', { }
  )));
  const next = JSON.parse(JSON.stringify(initial));
  next.updated = '2027-01-01 19:05:00';
  next.tools.find(t => t.id === 'workbuddy').name = 'WorkBuddy';
  next.tools.find(t => t.id === 'codex').name = 'Codex*';
  bumpTool(next, 'workbuddy', 1000);
  const html = snapshotHtml(next);
  const { ctx, get } = create(async () => ({ ok: true, text: async () => html }));
  await ctx.window.TokenPanelBatch.refresh('test');
  const rows = labels(get('usageTools').innerHTML);
  assert.ok(rows.every(r => r.timestamp === '2027-01-01 19:05:00' && r.text === '更新于 2027-01-01 19:05:00'));
  assert.equal(ctx.__tokenUsage.windows['24h'].items.workbuddy.total, initial.windows['24h'].items.workbuddy.total + 1000);
  assert.equal(ctx.__tokenUsage.tools.find(t => t.id === 'workbuddy').name, 'WorkBuddy');
  assert.equal(ctx.__tokenUsage.tools.find(t => t.id === 'codex').name, 'Codex*');
  assert.ok(!get('usageTools').innerHTML.includes('本次刷新失败'));
  assert.match(get('usageMeta').innerHTML, /截至北京时间 2027-01-01 19:05:00/);
});

test('WorkBuddy 校验失败时保留旧数据并提示陈旧，其他来源继续刷新', async () => {
  const initial = JSON.parse(JSON.stringify(vm.runInNewContext(
    take('/* usage-data-start */', '/* usage-data-end */') + ';TOKEN_USAGE', { }
  )));
  const next = JSON.parse(JSON.stringify(initial));
  next.updated = '2027-01-01 19:15:00';
  next.tools.find(t => t.id === 'workbuddy').name = 'WorkBuddy';
  next.tools.find(t => t.id === 'codex').name = 'Codex*';
  bumpTool(next, 'codex', 500);
  next.windows['24h'].items.workbuddy.total += 1; // 明细未同步，WorkBuddy 应被判定失败
  const html = snapshotHtml(next);
  const { ctx, get } = create(async () => ({ ok: true, text: async () => html }));
  await ctx.window.TokenPanelBatch.refresh('test');
  const rows = Object.fromEntries(labels(get('usageTools').innerHTML).map(r => [r.id, r]));
  assert.equal(rows.codex.timestamp, '2027-01-01 19:15:00');
  assert.equal(rows.codex.text, '更新于 2027-01-01 19:15:00');
  assert.equal(rows.antigravity.timestamp, '2027-01-01 19:15:00');
  assert.equal(rows.antigravity.text, '更新于 2027-01-01 19:15:00');
  assert.equal(rows.workbuddy.timestamp, initial.updated);
  assert.equal(rows.workbuddy.text, `更新于 ${initial.updated}（陈旧）`);
  assert.equal(ctx.__tokenUsage.windows['24h'].items.codex.total, initial.windows['24h'].items.codex.total + 500);
  assert.equal(ctx.__tokenUsage.windows['24h'].items.workbuddy.total, initial.windows['24h'].items.workbuddy.total);
  assert.equal(ctx.__tokenUsage.tools.find(t => t.id === 'workbuddy').name, 'WorkBuddy*');
  assert.equal(ctx.__tokenUsage.tools.find(t => t.id === 'codex').name, 'Codex*');
  assert.match(get('usageTools').innerHTML, /data-token-status="workbuddy"[^>]*>本次刷新失败，沿用上次数据/);
  assert.match(get('usageTools').innerHTML, /data-token-status="codex"[^>]*hidden/);
  assert.equal(ctx.window.TokenPanelBatch.state.sources.workbuddy.stale, true);
  assert.equal(ctx.window.TokenPanelBatch.state.sources.workbuddy.lastSuccess, initial.updated);
});

test('整轮抓取失败时保留共享旧时间，三个来源同时出现失败提示', async () => {
  const initial = JSON.parse(JSON.stringify(vm.runInNewContext(
    take('/* usage-data-start */', '/* usage-data-end */') + ';TOKEN_USAGE', { }
  )));
  const { ctx, get, intervals } = create(async () => ({ ok: false, status: 500, text: async () => '' }));
  await ctx.window.TokenPanelBatch.refresh('test');
  const rows = labels(get('usageTools').innerHTML);
  assert.ok(rows.every(r => r.timestamp === initial.updated && r.text === `更新于 ${initial.updated}（陈旧）`));
  for (const id of ['codex', 'antigravity', 'workbuddy']) {
    assert.match(get('usageTools').innerHTML, new RegExp(`data-token-status="${id}"[^>]*>本次刷新失败，沿用上次数据`));
    assert.equal(ctx.window.TokenPanelBatch.state.sources[id].lastSuccess, initial.updated);
  }
  const before = intervals[0].fn;
  ctx.document.hidden = true;
  before();
  assert.equal(ctx.window.TokenPanelBatch.state.sources.codex.ok, false);
});

test('整轮失败时各来源分别保留自己的上次成功时间', async () => {
  const initial = JSON.parse(JSON.stringify(vm.runInNewContext(
    take('/* usage-data-start */', '/* usage-data-end */') + ';TOKEN_USAGE', { }
  )));
  const partial = JSON.parse(JSON.stringify(initial));
  partial.updated = '2027-01-01 19:25:00';
  bumpTool(partial, 'codex', 300);
  partial.windows['24h'].items.workbuddy.total += 1;
  let mode = 'partial';
  const { ctx, get } = create(async () => mode === 'partial'
    ? { ok: true, text: async () => snapshotHtml(partial) }
    : { ok: false, status: 503, text: async () => '' });
  await ctx.window.TokenPanelBatch.refresh('test');
  mode = 'fail';
  await ctx.window.TokenPanelBatch.refresh('test');
  const rows = Object.fromEntries(labels(get('usageTools').innerHTML).map(r => [r.id, r]));
  assert.equal(rows.codex.timestamp, '2027-01-01 19:25:00');
  assert.equal(rows.antigravity.timestamp, '2027-01-01 19:25:00');
  assert.equal(rows.workbuddy.timestamp, initial.updated);
  assert.equal(rows.codex.text, '更新于 2027-01-01 19:25:00（陈旧）');
  assert.equal(rows.antigravity.text, '更新于 2027-01-01 19:25:00（陈旧）');
  assert.equal(rows.workbuddy.text, `更新于 ${initial.updated}（陈旧）`);
});
