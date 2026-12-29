// 可选的浏览器离线回归：Steam「添加游戏 / 删除」走云端工作流（一次性令牌连接、无需 GitHub 确认）、
// 7 日 / 30 日 / 半年 时间范围、删除后的待移除状态与恢复。全部外网请求被拦截或用 mock 替换。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1320, height: 920 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true });
    const errors = [];
    await ctx.route(/^https?:/, r => r.abort());
    ctx.on('page', p => p.on('pageerror', e => errors.push(e.message)));
    ctx.setDefaultTimeout(6000);
    const p = await ctx.newPage();
    const confirms = [];
    p.on('dialog', async d => { confirms.push(d.message()); await d.accept(); });
    await p.goto(pageURL);
    const click = s => p.locator(s).first().click();
    const count = s => p.locator(s).count();

    // 1. 初始：云端游戏数量跟随数据；每张卡片都有 7 / 30 / 半年 切换与删除按钮
    const base = await p.evaluate(() => STEAM_DATA.games.length);
    assert.ok(base >= 1);
    assert.ok(await p.evaluate(() => STEAM_DATA.games[0].history.length) > 30, '页面数据应带 180 天历史序列');
    await click('#sections a[href="#steamPanel"]');
    assert.equal(await count('.gpanel'), base);
    assert.equal(await count('[data-srange]'), 3);
    assert.equal(await count('.gpanel .gp-del'), base);

    // 2. 时间范围：7 日 → 30 日 → 半年，图上的点数依次增加
    const dots = () => p.locator('.gpanel').first().locator('.gp-chart circle').count();
    const dots7 = await dots();
    await click('[data-srange="30"]'); await p.waitForTimeout(200);
    const dots30 = await dots();
    assert.equal(await p.getAttribute('[data-srange="30"]', 'aria-pressed'), 'true');
    assert.match(await p.textContent('.gpanel .gp-note'), /过去 30 天/);
    await click('[data-srange="180"]'); await p.waitForTimeout(200);
    const dots180 = await dots();
    assert.match(await p.textContent('.gpanel .gp-note'), /半年/);
    console.log('点数 7/30/半年:', dots7, dots30, dots180);
    assert.ok(dots30 > dots7 && dots180 > dots30);
    await p.locator('.gp-chart circle').first().hover();
    assert.equal(await count('.gtip.on'), 1);
    await click('[data-srange="7"]'); await p.waitForTimeout(200);
    assert.match(await p.textContent('.gpanel .gp-note'), /过去 7 天/);
    await p.reload();
    await click('#sections a[href="#steamPanel"]');
    assert.equal(await p.getAttribute('[data-srange="7"]', 'aria-pressed'), 'true');

    // 3. 未连接令牌：点「添加」先进入一次性连接视图
    await click('#gameAddBtn');
    await p.fill('#gameQ', 'apex'); await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-txt b'), /Apex Legends/);
    await click('.gres-add');
    assert.equal(await count('.gdlg-connect'), 1);
    assert.match(await p.getAttribute('.gdlg-connect a', 'href'), /personal-access-tokens\/new/);
    assert.equal(await count('#ghTokenInput'), 1);
    assert.equal(await count('.gpanel.pending'), 0);

    // 4. 安装 fetch mock：令牌校验 / workflow_dispatch / raw index.html
    await p.evaluate(() => {
      window.__calls = [];
      window.__cloud = null;
      const realFetch = window.fetch.bind(window);
      window.fetch = async (url, opts) => {
        url = String(url); opts = opts || {};
        window.__calls.push({url, method: opts.method || 'GET', body: opts.body || '', auth: (opts.headers || {}).Authorization || ''});
        if (url.startsWith('https://api.github.com/repos/sword-runner-2100/news-hub/actions/workflows/steam-game.yml/dispatches')) {
          return new Response(null, {status: 204});
        }
        if (url.startsWith('https://api.github.com/repos/sword-runner-2100/news-hub')) {
          return new Response(JSON.stringify({full_name: 'sword-runner-2100/news-hub'}), {status: 200});
        }
        if (url.startsWith('https://raw.githubusercontent.com/sword-runner-2100/news-hub/main/index.html')) {
          const data = window.__cloud || JSON.parse(JSON.stringify(STEAM_DATA));
          const mk = m => '/* <<<' + m + '>>> */';
          const text = mk('STEAM_DATA_START') + '\nconst STEAM_DATA = ' + JSON.stringify(data, null, 2) + ';\n' + mk('STEAM_DATA_END');
          return new Response(text, {status: 200});
        }
        return realFetch(url, opts);
      };
    });

    // 5. 保存令牌 → 验证通过 → 自动继续添加 Apex → 触发 workflow_dispatch
    await p.fill('#ghTokenInput', 'github_pat_TESTONLY_1234567890abcdef');
    await click('[data-ghsave]');
    await p.waitForFunction(() => document.querySelectorAll('.gpanel.pending').length === 1);
    const calls = await p.evaluate(() => window.__calls.map(c => c.method + ' ' + c.url.replace('https://api.github.com', '')));
    assert.ok(calls.includes('GET /repos/sword-runner-2100/news-hub'));
    assert.ok(calls.includes('POST /repos/sword-runner-2100/news-hub/actions/workflows/steam-game.yml/dispatches'));
    const post = await p.evaluate(() => window.__calls.find(c => c.method === 'POST'));
    assert.equal(post.auth, 'Bearer github_pat_TESTONLY_1234567890abcdef');
    assert.deepEqual(JSON.parse(post.body), {ref: 'main', inputs: {action: 'add', appid: '1172470'}});
    assert.equal(await count('.gpanel.pending'), 1);
    assert.match(await p.textContent('.gpanel.pending'), /Apex Legends/);
    assert.equal(await p.evaluate(() => document.getElementById('gameDlg').open), false);
    assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem('wb_newshub_steam_v2')).token), 'github_pat_TESTONLY_1234567890abcdef');

    // 6. 模拟云端工作流完成（raw index 里已有 Apex 及 180 天历史）→ 卡片带图表出现
    const merged = await p.evaluate(async () => {
      if (steamWatchTimer) { clearInterval(steamWatchTimer); steamWatchTimer = null; }
      const g = JSON.parse(JSON.stringify(STEAM_DATA));
      const hist = [];
      const end = Date.parse('2026-12-29');
      for (let i = 179; i >= 0; i--) {
        const d = new Date(end - i * 86400000).toISOString().slice(0, 10);
        hist.push({date: d, peak: 1000000 + i * 1000, avg: 500000, n: i >= 150 ? 1 : 24});
      }
      g.games.push({appId: '1172470', name: 'Apex Legends', nameCn: 'Apex Legends', abbr: 'AL', dev: 'Respawn',
        icon: 'https://shared.akamai.steamstatic.com/community_assets/images/apps/1172470/x.jpg',
        current: 123456, peak24h: 234567, allTimePeak: 345678, allTimePeakDate: '2026-01',
        daily: hist.slice(-7), history: hist});
      g.updatedAt = '2026-12-29T20:00';
      window.__cloud = g;
      const res = await syncSteamCloud();
      return {added: res.added.map(x => x.appId), doneAdds: res.doneAdds, pending: loadSteamStore().pending.length,
              cards: document.querySelectorAll('.gpanel:not(.pending)').length, local: document.querySelectorAll('.gpanel.local').length,
              pendingCards: document.querySelectorAll('.gpanel.pending').length};
    });
    assert.deepEqual(merged, {added: ['1172470'], doneAdds: ['1172470'], pending: 0, cards: base + 1, local: 0, pendingCards: 0});
    const newCard = p.locator('.gpanel').last();
    assert.ok(await newCard.locator('.gp-chart circle').count() > 5, '新卡片应有折线图');
    assert.equal(await newCard.locator('.gp-del').count(), 1);
    await click('[data-srange="180"]'); await p.waitForTimeout(200);
    assert.ok(await newCard.locator('.gp-chart circle').count() > dots7, '半年视图应可用');
    await click('[data-srange="7"]'); await p.waitForTimeout(150);

    // 7. 导出备份包含 steam.hidden / pending，不含令牌
    const dlPromise = p.waitForEvent('download');
    await click('#menuBtn'); await click('[data-act="export-json"]');
    const backup = JSON.parse(await fs.readFile(await (await dlPromise).path(), 'utf8'));
    assert.ok(backup.steam && Array.isArray(backup.steam.hidden) && Array.isArray(backup.steam.pending));
    assert.equal(JSON.stringify(backup).includes('github_pat_TESTONLY'), false);

    // 8. 删除云端游戏：确认 → 立刻隐藏并显示「云端处理中」→ 云端数据缺席后同步完成
    await click('#sections a[href="#steamPanel"]');
    await p.locator('.gpanel').last().locator('.gp-del').click();
    await p.waitForTimeout(300);
    assert.match(confirms.at(-1), /Apex Legends/);
    assert.equal(await count('.gpanel'), base);
    assert.match(await p.textContent('#steamHiddenNote'), /删除「Apex Legends/);
    const removePost = await p.evaluate(() => JSON.parse(window.__calls.filter(c => c.method === 'POST').pop().body));
    assert.deepEqual(removePost, {ref: 'main', inputs: {action: 'remove', appid: '1172470'}});
    const afterRemove = await p.evaluate(async () => {
      if (steamWatchTimer) { clearInterval(steamWatchTimer); steamWatchTimer = null; }
      const g = JSON.parse(JSON.stringify(window.__cloud));
      g.games = g.games.filter(x => x.appId !== '1172470');
      g.updatedAt = '2026-12-29T20:05';
      window.__cloud = g;
      const res = await syncSteamCloud();
      return {doneRemoves: res.doneRemoves, pending: loadSteamStore().pending.length, hidden: loadSteamStore().hidden,
              cards: document.querySelectorAll('.gpanel').length};
    });
    assert.deepEqual(afterRemove, {doneRemoves: ['1172470'], pending: 0, hidden: [], cards: base});
    assert.equal(await count('.gp-hidden-note:visible'), 0);

    // 9. 未连接令牌时删除：只在本机隐藏，可恢复
    await p.evaluate(() => { const st = loadSteamStore(); st.token = ''; saveSteamStore(st); renderSteam(); });
    await p.locator('.gpanel').first().locator('.gp-del').click();
    await p.waitForTimeout(300);
    assert.equal(await count('.gpanel'), base - 1);
    assert.match(await p.textContent('#steamHiddenNote'), /已隐藏 1 款/);
    await click('[data-grestore]');
    assert.equal(await count('.gpanel'), base);
    assert.equal(await count('.gp-hidden-note:visible'), 0);

    // 10. 未连接时弹窗底部提示连接；已在本机/云端的游戏标「已在看板」
    await click('#gameAddBtn');
    assert.match(await p.textContent('#gdlgFoot'), /连接 GitHub/);
    await p.fill('#gameQ', '三角洲'); await p.waitForTimeout(220);
    assert.equal(await count('.gres-on'), 1);
    await p.fill('#gameQ', 'zzzzzz-not-a-game'); await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-empty'), /没有找到/);
    await p.fill('#gameQ', 'steamdb.info/app/570'); await p.waitForTimeout(220);
    assert.match(await p.textContent('.gres-txt b'), /Dota 2/);

    assert.deepEqual(errors, []);
    console.log('通过 · 时间范围(7/30/半年)、令牌连接、云端取数卡片、删除与恢复、导出备份');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
