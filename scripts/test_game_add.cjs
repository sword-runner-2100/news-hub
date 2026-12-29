// 可选的浏览器离线回归：添加游戏弹窗（目录搜索 / AppID 直连 / 已加入状态 / 待抓取卡片 / 云端合并）。
// 与 test_reader.cjs 一样使用临时浏览器环境并拦截全部外网请求。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1320, height: 900 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai' });
    const errors = [];
    await ctx.route(/^https?:/, r => r.abort());
    ctx.on('page', p => p.on('pageerror', e => errors.push(e.message)));
    ctx.setDefaultTimeout(5000);
    const p = await ctx.newPage();
    await p.goto(pageURL);
    const click = s => p.locator(s).first().click();
    const count = s => p.locator(s).count();

    // 1. 卡片头像已变为 Steam 方形图标（离线被拦截时保留字母占位）
    await click('#sections a[href="#steamPanel"]');
    assert.equal(await count('.gpanel:not(.pending)'), 2);
    assert.equal(await count('.gpanel .gavatar'), 2);
    // 离线回归拦截了图片请求，图标地址从数据层核对，头像保留字母占位
    assert.match(await p.evaluate(() => STEAM_DATA.games[0].icon), /\/apps\/2507950\/[0-9a-f]{40}\.jpg$/);
    assert.equal(await count('.gpanel .gavatar > span'), 2);
    assert.ok((await p.textContent('#steamSources')).includes('三角洲行动'));

    // 2. 弹窗：热门列表、搜索、已加入标记、SteamDB 链接直连
    await click('#gameAddBtn');
    assert.equal(await p.evaluate(() => document.getElementById('gameDlg').open), true);
    assert.ok(await count('.gres') >= 10);
    await p.fill('#gameQ', 'apex');
    await p.waitForTimeout(220);
    assert.equal(await count('.gres'), 1);
    assert.match(await p.textContent('.gres-txt b'), /Apex Legends/);
    assert.match(await p.evaluate(() => gameCatalog().find(r => r[0] === 1172470)[4]), /^[0-9a-f]{40}$/);
    assert.equal(await count('.gres-ic > i'), 1);
    await p.fill('#gameQ', '三角洲');
    await p.waitForTimeout(220);
    assert.equal(await count('.gres-on'), 1);
    assert.equal(await count('.gres-add'), 0);
    await p.fill('#gameQ', 'steamdb.info/app/570');
    await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-txt b'), /Dota 2/);
    await p.fill('#gameQ', 'zzzzzz-not-a-game');
    await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-empty'), /没有找到/);

    // 3. 添加：发出 GitHub Issue 链接，出现待抓取卡片
    await p.evaluate(() => { window.__opened = []; window.open = (u => { window.__opened.push(String(u)); return {}; }); });
    await p.fill('#gameQ', 'apex');
    await p.waitForTimeout(220);
    await click('.gres-add');
    const opened = await p.evaluate(() => window.__opened.slice());
    assert.equal(opened.length, 1);
    assert.match(opened[0], /^https:\/\/github\.com\/sword-runner-2100\/news-hub\/issues\/new\?/);
    const issueBody = new URL(opened[0]).searchParams.get('body') || '';
    assert.ok(issueBody.includes('steam-appid: 1172470'));
    assert.match(new URL(opened[0]).searchParams.get('title') || '', /^\[添加游戏\] Apex Legends.*1172470/);
    assert.equal(await count('.gpanel.pending'), 1);
    assert.ok((await p.textContent('.gpanel.pending')).includes('Apex'));
    assert.equal(await count('.gdlg-wait'), 1);
    const stored = await p.evaluate(() => JSON.parse(localStorage.getItem('wb_newshub_pending_v1')).items);
    assert.equal(stored.length, 1);
    assert.equal(stored[0].appId, '1172470');

    // 4. 取消等待：卡片与本地记录一并移除，弹窗回到列表
    await click('[data-gcancelwait]');
    assert.equal(await count('.gpanel.pending'), 0);
    assert.equal(await count('.gres'), 1);
    assert.equal((await p.evaluate(() => JSON.parse(localStorage.getItem('wb_newshub_pending_v1')).items)).length, 0);

    // 5. 云端合并：用合成的 STEAM_DATA 文本验证解析与就地更新
    const merged = await p.evaluate(async () => {
      const local = JSON.parse(JSON.stringify(STEAM_DATA));
      local.games.push({ appId: '1172470', name: 'Apex Legends', nameCn: 'Apex Legends', abbr: 'AL',
        dev: 'Respawn', icon: 'https://shared.akamai.steamstatic.com/community_assets/images/apps/1172470/x.jpg',
        current: 123456, peak24h: 234567, allTimePeak: 345678, allTimePeakDate: '2026-01',
        daily: [{ date: '2026-12-29', peak: 234567, avg: 150000, n: 12 }] });
      local.updatedAt = '2026-12-29T19:00';
      const marker = m => '/* <<<' + m + '>>> */';
      const page = marker('STEAM_DATA_START') + '\nconst STEAM_DATA = ' + JSON.stringify(local, null, 2) + ';\n' + marker('STEAM_DATA_END');
      const parsed = parseCloudSteamData(page);
      if (!parsed) return { ok: false };
      const realFetch = window.fetch;
      window.fetch = async () => ({ ok: true, text: async () => page });
      // 重新放入一条待抓取记录，再执行同步
      savePendingGames([{ appId: '1172470', nameZh: 'Apex Legends', icon: '', at: Date.now() }]);
      const added = await syncSteamFromCloud();
      window.fetch = realFetch;
      return { ok: true, added: added.map(g => g.appId), cards: document.querySelectorAll('.gpanel').length,
               current: STEAM_DATA.games[2].current, pending: pendingGameList().length };
    });
    assert.deepEqual(merged, { ok: true, added: ['1172470'], cards: 3, current: 123456, pending: 0 });
    assert.match(await p.textContent('#gpanels'), /Apex Legends/);
    assert.equal(await count('.gpanel'), 3);

    assert.deepEqual(errors, []);
    console.log('通过 · 添加游戏弹窗、图标头像、Issue 请求、待抓取卡片与云端合并');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
