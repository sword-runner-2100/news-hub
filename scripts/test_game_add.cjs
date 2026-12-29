// 可选的浏览器离线回归：Steam 面板的「添加游戏」与「删除」——本机即时生效、不改仓库、不跳转 GitHub。
// 与 test_reader.cjs 一样使用临时浏览器环境并拦截全部外网请求。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1320, height: 900 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true });
    const errors = [];
    await ctx.route(/^https?:/, r => r.abort());
    ctx.on('page', p => p.on('pageerror', e => errors.push(e.message)));
    ctx.setDefaultTimeout(5000);
    const p = await ctx.newPage();
    const confirms = [];
    p.on('dialog', async d => { confirms.push(d.message()); await d.accept(); });
    await p.goto(pageURL);
    const click = s => p.locator(s).first().click();
    const count = s => p.locator(s).count();

    // 1. 初始：两款云端游戏 + 真实图标地址 + 每张卡片都有删除按钮
    await click('#sections a[href="#steamPanel"]');
    const base = await count('.gpanel');
    assert.ok(base >= 2);
    assert.equal(base, await p.evaluate(() => STEAM_DATA.games.length));
    assert.match(await p.evaluate(() => STEAM_DATA.games[0].icon), /\/apps\/2507950\/[0-9a-f]{40}\.jpg$/);
    assert.equal(await count('.gpanel .gp-del'), base);
    assert.equal(await count('.gp-hidden-note:visible'), 0);

    // 2. 弹窗：搜索并直接添加，不打开任何新窗口
    await p.evaluate(() => { window.__opened = 0; window.open = () => { window.__opened += 1; return null; }; });
    await click('#gameAddBtn');
    assert.equal(await p.evaluate(() => document.getElementById('gameDlg').open), true);
    assert.ok(await count('.gres') >= 10);
    await p.fill('#gameQ', 'apex');
    await p.waitForTimeout(220);
    assert.equal(await count('.gres'), 1);
    assert.match(await p.textContent('.gres-txt b'), /Apex Legends/);
    await click('.gres-add');
    assert.equal(await p.evaluate(() => window.__opened), 0, '添加不应打开 GitHub 或新窗口');
    assert.equal(await p.evaluate(() => document.getElementById('gameDlg').open), false);
    assert.equal(await count('.gpanel'), base + 1);
    assert.equal(await count('.gpanel.local'), 1);
    assert.match(await p.textContent('.gpanel.local'), /Apex Legends/);
    assert.match(await p.textContent('#toast'), /已添加/);
    const local = await p.evaluate(() => JSON.parse(localStorage.getItem('wb_newshub_local_games_v1')));
    assert.equal(local.games.length, 1);
    assert.equal(local.games[0].appId, '1172470');
    assert.match(local.games[0].icon, /\/apps\/1172470\/[0-9a-f]{40}\.jpg$/);

    // 3. 刷新后保留；手机宽度不溢出
    await p.reload();
    await click('#sections a[href="#steamPanel"]');
    assert.equal(await count('.gpanel'), base + 1);
    assert.equal(await count('.gpanel.local'), 1);
    await p.setViewportSize({ width: 390, height: 800 });
    await p.waitForTimeout(250);
    assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await p.setViewportSize({ width: 1320, height: 900 });
    await p.waitForTimeout(200);

    // 4. 导出 JSON 带上本机游戏
    const dlPromise = p.waitForEvent('download');
    await click('#menuBtn'); await click('[data-act="export-json"]');
    const backup = JSON.parse(await fs.readFile(await (await dlPromise).path(), 'utf8'));
    assert.equal(backup.steam.games[0].appId, '1172470');
    assert.deepEqual(backup.steam.hidden, []);

    // 5. 删除本机游戏（确认框）→ 可撤销
    await click('.gpanel.local .gp-del');
    assert.equal(confirms.length, 1);
    assert.match(confirms[0], /Apex Legends/);
    assert.equal(await count('.gpanel'), base);
    assert.equal(await count('.gpanel.local'), 0);
    await click('#toast button');
    assert.equal(await count('.gpanel'), base + 1);
    assert.equal(await count('.gpanel.local'), 1);
    await click('.gpanel.local .gp-del');
    assert.equal(await count('.gpanel'), base);

    // 6. 删除云端游戏：本机隐藏 + 恢复显示
    await click('.gpanel .gp-del');
    assert.match(confirms.at(-1), /三角洲行动/);
    assert.equal(await count('.gpanel'), base - 1);
    assert.match(await p.textContent('#steamHiddenNote'), /已隐藏 1 款/);
    assert.deepEqual(await p.evaluate(() => JSON.parse(localStorage.getItem('wb_newshub_local_games_v1')).hidden), ['2507950']);
    await click('[data-grestore]');
    assert.equal(await count('.gpanel'), base);
    assert.equal(await count('.gp-hidden-note:visible'), 0);

    // 7. 已隐藏的游戏在弹窗里可以直接恢复（点添加 = 取消隐藏，不会重复添加）
    await click('.gpanel .gp-del');   // 再隐藏一次三角洲
    assert.equal(await count('.gpanel'), base - 1);
    await click('#gameAddBtn');
    await p.fill('#gameQ', '三角洲');
    await p.waitForTimeout(220);
    assert.equal(await count('.gres-add'), 1);
    await click('.gres-add');
    assert.equal(await count('.gpanel'), base);
    assert.equal(await count('.gpanel.local'), 0);

    // 8. SteamDB 链接 / AppID 直连添加
    await p.evaluate(() => { window.__opened = 0; window.open = () => { window.__opened += 1; return null; }; });
    await click('#gameAddBtn');
    await p.fill('#gameQ', 'steamdb.info/app/570');
    await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-txt b'), /Dota 2/);
    await click('.gres-add');
    assert.equal(await count('.gpanel.local'), 1);
    assert.match(await p.textContent('.gpanel.local'), /App 570/);
    assert.equal(await p.evaluate(() => window.__opened), 0);

    // 9. 已在本机看板的游戏在弹窗里标为「已在看板」
    await click('#gameAddBtn');
    await p.fill('#gameQ', 'dota');
    await p.waitForTimeout(220);
    assert.equal(await count('.gres-on'), 1);
    assert.equal(await count('.gres'), 2);
    await p.fill('#gameQ', 'zzzzzz-not-a-game');
    await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-empty'), /没有找到/);

    assert.deepEqual(errors, []);
    console.log('通过 · 添加游戏直连本机、删除按钮（隐藏/恢复/撤销）、导出备份与弹窗交互');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
