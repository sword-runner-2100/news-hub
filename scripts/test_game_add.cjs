// Steam 看板离线回归。使用浏览器真实的跨域 fetch，页面和只读接口都由 Playwright 拦截。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');

const pageURL = 'https://news-hub.test/';
// 早期每月一个采样，近期逐日聚合。末日为 2026-06-29，1 年从 2025-06-30 起。
const history = Array.from({ length: 72 }, (_, i) => ({
  date: new Date(Date.UTC(2020, i, 1)).toISOString().slice(0, 10),
  peak: 1000 + i, avg: 1000 + i, n: 1
})).concat(Array.from({ length: 180 }, (_, i) => ({
  date: new Date(Date.UTC(2026, 0, i + 1)).toISOString().slice(0, 10),
  peak: 1000 + i, avg: 800 + i, n: 24
})));
function sample(appId, current = 1012) {
  return { appId, current, source: 'SteamCharts', history,
    sampleAt: history.at(-1).date + 'T12:00:00Z', peak24h: 1179, allTimePeak: 3500, allTimePeakDate: '2025-09' };
}

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try {
    const ctx = await browser.newContext({ locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true });
    ctx.setDefaultTimeout(6000);
    const errors = [], requests = [], unexpected = [];
    const replies = new Map();
    await ctx.route(/^https?:/, route => {
      const req = route.request(), url = new URL(req.url());
      if (url.href === pageURL) return route.fulfill({ path: path.resolve(__dirname, '../index.html') });
      const match = url.pathname.match(/^\/v2\/steam\/(\d+)$/);
      if (/(^|\.)(github\.com|githubusercontent\.com)$/.test(url.hostname) || req.headers().authorization ||
          req.method() !== 'GET' || (!match && ['fetch', 'xhr'].includes(req.resourceType()))) {
        unexpected.push(req.method() + ' ' + url.origin + url.pathname);
      }
      if (!match) return route.abort();
      const id = match[1];
      requests.push(id);
      const reply = replies.get(id) || { json: sample(id) };
      return route.fulfill({ headers: { 'Access-Control-Allow-Origin': '*' }, ...reply });
    });

    const p = await ctx.newPage();
    p.on('pageerror', e => errors.push(e.message));
    p.on('dialog', d => d.accept());
    await p.clock.install();
    await p.goto(pageURL);
    await p.click('#sections a[href="#steamPanel"]');
    const defaults = await p.locator('.gpanel').evaluateAll(cards => cards.map(c => c.dataset.appid));
    assert.ok(defaults.length > 0);
    // 即使默认游戏以后增加，也选一款尚未跟踪的目录游戏。
    const id = ['730', '570', '1172470', '578080'].find(value => !defaults.includes(value));
    const card = value => p.locator('.gpanel[data-appid="' + value + '"]');
    const mine = card(id);
    const live = mine.locator('.live .n');
    const add = async (query, value) => {
      await p.click('#gameAddBtn');
      await p.fill('#gameQ', query);
      await p.locator('#gameResults .gres-sec').filter({ hasText: '按 AppID' }).waitFor();
      await p.click('[data-gadd="' + value + '"]');
      await p.locator('#gameDlg').waitFor({ state: 'hidden' });
    };
    const exportJSON = async () => {
      await p.click('#menuBtn');
      const download = p.waitForEvent('download');
      await p.click('[data-act="export-json"]');
      return JSON.parse(await fs.readFile(await (await download).path(), 'utf8'));
    };

    // 按名称搜索，再从 SteamDB 链接直接添加。校验当前人数、峰值和五种时间范围。
    await p.click('#gameAddBtn');
    await p.fill('#gameQ', 'Counter-Strike 2');
    await p.locator('.gres-txt b').filter({ hasText: 'Counter-Strike 2' }).first().waitFor();
    await p.fill('#gameQ', 'https://other.example/app/730');
    await p.locator('.gres-empty').waitFor();
    await p.click('#gdlgClose');
    await add('https://steamdb.info/app/' + id + '/charts/#max', id);
    await live.waitFor();
    assert.deepEqual(requests, [id]);
    assert.deepEqual(await mine.locator('.gkpi .n').allTextContents(), ['1,012', '1,179', '3,500']);
    assert.equal(await p.locator('#ghTokenInput,.gdlg-connect').count(), 0);
    const points = mine.locator('.gp-chart circle[data-d]:not(.gp-probe)');
    const firstPoint = points.first();
    const windows = [[7, '2026-06-23'], [30, '2026-05-31'], [180, '2026-01-01'],
      [365, '2025-07-01'], ['all', '2020-01-01']];
    assert.deepEqual(await p.locator('#steamRange button').allTextContents(), ['7 日', '30 日', '半年', '一年', '全部']);
    for (const [days, start] of windows) {
      await p.click('[data-srange="' + days + '"]');
      assert.equal(await p.getAttribute('#steamRange [aria-pressed="true"]', 'data-srange'), String(days));
      assert.equal(await firstPoint.getAttribute('data-d'), start);
      assert.equal(await points.last().getAttribute('data-d'), '2026-06-29');
      if (days === 365 || days === 'all') {
        const labels = await mine.locator('.gp-chart svg text').allTextContents();
        assert.ok(labels.includes(start.slice(0, 7).replace('-', '/')));
        assert.ok(labels.includes('2026/06'));
      }
    }
    // 滚动时提示会收起，核对悬浮时填入的峰值即可。
    await firstPoint.dispatchEvent('mouseover');
    assert.equal(await mine.locator('.gtip .hl').textContent(), '1,000');
    assert.match(await mine.locator('.gtip .gt-d').textContent(), /2020\/01\/01/);
    // 键盘可逐条查看没有画出圆点的采样。
    await firstPoint.press('ArrowRight');
    assert.match(await mine.locator('.gtip .gt-d').textContent(), /2020\/02\/01/);
    await firstPoint.press('ArrowLeft');
    assert.match(await mine.locator('.gtip .gt-d').textContent(), /2020\/01\/01/);
    assert.deepEqual(await p.evaluate(id => steamPlots.get(id).rows.map(row => row.date), id),
      history.map(row => row.date));
    await p.reload();
    await live.waitFor();
    assert.equal(await p.getAttribute('[data-srange="all"]', 'aria-pressed'), 'true');
    assert.equal(await firstPoint.getAttribute('data-d'), history[0].date);
    assert.deepEqual(requests, [id], '刷新时应复用有效缓存');
    await p.click('#gameAddBtn');
    await p.fill('#gameQ', id);
    await p.locator('.gres-on').waitFor();
    await p.click('#gdlgClose');

    // 缓存到期后自动刷新。接口暂时不可用时仍显示上次的曲线，可以手动重试。
    replies.set(id, { status: 503, json: { error: 'unavailable' } });
    await p.clock.fastForward(11 * 60 * 1000);
    const retry = mine.locator('[data-gretryadd]');
    await retry.waitFor();
    assert.equal(await live.textContent(), '1,012');
    assert.ok(await firstPoint.isVisible());
    replies.set(id, { json: sample(id, 1099) });
    await retry.click();
    await live.filter({ hasText: '1,099' }).waitFor();

    // 目录外 AppID 可添加。没有历史时只显示 Steam 人数，峰值不能造零。
    const extra = '999999999';
    replies.set(extra, { json: { appId: extra, nameCn: '新游戏', source: 'Steam', current: 0,
      history: [], sampleAt: '2026-06-29T12:00:00Z' } });
    await add(extra, extra);
    await card(extra).locator('.live .n').waitFor();
    assert.deepEqual(await card(extra).locator('.gkpi .n').allTextContents(), ['0', '—', '—']);
    await card(extra).locator('.gp-del').click();
    await card(extra).waitFor({ state: 'detached' });

    // 备份只保存关注与隐藏清单，删除后可以通过文件导入恢复。
    await card(defaults[0]).locator('.gp-del').click();
    const backup = await exportJSON();
    assert.deepEqual(backup.steam, { ids: [id], hidden: [defaults[0]] });
    await p.click('[data-grestore]');
    await mine.locator('.gp-del').click();
    await p.reload();
    assert.equal(await mine.count(), 0);
    await card(defaults[0]).waitFor();
    await p.setInputFiles('#fileIn', { name: 'backup.json', mimeType: 'application/json',
      buffer: Buffer.from(JSON.stringify(backup)) });
    await live.waitFor();
    assert.equal(await card(defaults[0]).count(), 0);
    await p.click('[data-grestore]');
    await card(defaults[0]).waitFor();

    // 模拟旧设备，合并 v1 本机游戏、v2 待处理操作。旧令牌必须清除且不进入备份。
    await p.evaluate(({ id, extra, hidden }) => {
      localStorage.clear();
      localStorage.setItem('wb_newshub_local_games_v1', JSON.stringify({ games: [{ appId: extra }] }));
      localStorage.setItem('wb_newshub_steam_v2', JSON.stringify({ token: 'legacy-test-value',
        pending: [{ appId: id, action: 'add' }, { appId: hidden, action: 'remove' }] }));
    }, { id, extra, hidden: defaults[0] });
    await p.reload();
    await live.waitFor();
    await card(extra).locator('.live .n').waitFor();
    assert.equal(await card(defaults[0]).count(), 0);
    assert.equal(await p.evaluate(() => JSON.stringify(localStorage).includes('legacy-test-value')), false);
    assert.equal(JSON.stringify(await exportJSON()).includes('legacy-test-value'), false);
    assert.deepEqual(unexpected, [], '不应访问 GitHub、携带令牌或调用写入接口');
    assert.equal(ctx.pages().length, 1);
    assert.deepEqual(errors, []);
    console.log('通过 · 站内添加、只读查询、走势、缓存与重试、增删恢复、备份和旧版迁移');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
