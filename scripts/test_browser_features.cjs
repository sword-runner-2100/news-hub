// 可选的浏览器离线回归，覆盖第三轮增强：多关键词搜索与高亮、导航未读徽标、视频最热排行、导出当前筛选。
// 与 test_reader.cjs 一样，只用临时浏览器配置并拦截所有网络请求。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;

async function main(){
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try{
    const ctx = await browser.newContext({ viewport: { width: 1320, height: 890 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true });
    const errors = [];
    await ctx.route(/^https?:/, r => r.abort());
    ctx.on('page', p => p.on('pageerror', e => errors.push(e.message)));
    ctx.setDefaultTimeout(5000);
    const p = await ctx.newPage();
    await p.goto(pageURL);
    const badge = k => p.evaluate(k => {
      const b = document.querySelector('[data-badge="' + k + '"]');
      return { hidden: b.hidden, text: b.textContent, title: b.title };
    }, k);

    // 今日未读徽标：数量等于当天未读条数。
    const expectNews = await p.evaluate(() => ITEMS.filter(i => i.date === todayStr() && !read(i)).length);
    const newsBadge = await badge('news');
    assert.equal(newsBadge.hidden, expectNews === 0);
    if(expectNews) assert.equal(newsBadge.text, String(expectNews));
    const expectYt = await p.evaluate(() => YOUTUBE_DATA.videos.filter(v => ytDay(v) === todayStr() && !STATE.ytRead[v.videoId]).length);
    if(expectYt) assert.equal((await badge('yt')).text, String(expectYt));

    // 多关键词按 AND 匹配，可分别命中不同字段；命中处高亮并保持转义。
    const expect = await p.evaluate(() => ITEMS.filter(i => ['temu', '财报'].every(t =>
      [i.title, i.summary, i.source, i.cat, TOPICS[i.topic].name].some(f => String(f || '').toLowerCase().includes(t)))).length);
    await p.fill('#q', 'temu 财报');
    assert.equal(await p.evaluate(() => selected.length), expect);
    const marks = await p.evaluate(() => [...document.querySelectorAll('.item h3 mark.hl, .item p mark.hl, .item .src mark.hl')].map(m => m.textContent.toLowerCase()));
    assert.ok(expect > 0 && marks.length > 0 && marks.every(m => m === 'temu' || m === '财报'));
    await p.fill('#q', 'a+b (x');
    assert.equal(await p.evaluate(() => selected.length), 0);
    await p.fill('#q', 'TEMU linkedin');
    assert.ok(await p.evaluate(() => selected.length > 0 && selected.every(i => i.source === 'LinkedIn')));

    // 导出当前筛选结果：文件名带 filtered，行数与当前匹配数一致。
    await p.fill('#q', '财报');
    const n = await p.evaluate(() => selected.length);
    await p.click('#filterBtn');
    assert.ok((await p.textContent('#exportFiltered span')).includes(n + ' 条'));
    const dl = p.waitForEvent('download');
    await p.click('#exportFiltered');
    const file = await dl;
    const csv = await fs.readFile(await file.path(), 'utf8');
    assert.equal(csv.trim().split('\r\n').length - 1, n);
    assert.ok(file.suggestedFilename().includes('filtered'));
    assert.equal(await p.evaluate(() => document.getElementById('filterMenu').hidden), true);
    await p.fill('#q', '');

    // 视频最热排行：播放量降序、带名次、不显示按日折叠；已读后名次保留。
    await p.click('#sections a[href="#ytPanel"]');
    assert.equal(await p.locator('.yt-card').count(), await p.evaluate(() => YOUTUBE_DATA.videos.length));
    await p.click('[data-yt-sort="hot"]');
    const order = await p.evaluate(() => [...document.querySelectorAll('.yt-card')].map(c =>
      Number((YOUTUBE_DATA.videos.find(v => v.videoId === c.dataset.ytId) || {}).views)));
    assert.deepEqual(order, order.slice().sort((a, b) => b - a));
    assert.equal(await p.locator('[data-yt-fold],[data-yt-act="yt-foldall"],[data-yt-act="yt-unfoldall"]').count(), 0);
    assert.equal(await p.locator('.yt-card .yt-rank').first().textContent(), '1');
    await p.fill('#ytSearch', 'temu 开箱');
    await p.waitForTimeout(300);
    assert.ok(await p.evaluate(() => ytSelection(ytMatches()).length > 0));
    await p.fill('#ytSearch', '');
    await p.waitForTimeout(300);
    await p.locator('.yt-card [data-yt-read]').first().click();
    assert.equal(await p.locator('.yt-card .yt-rank').first().textContent(), '1');
    await p.click('[data-yt-sort="new"]');
    assert.ok(await p.locator('.yt-daygroup').count() > 1);

    // 已读变化会即时反映到徽标（今日未读为 0 时徽标隐藏）。
    await p.click('#sections a[href="#newsPanel"]');
    await p.click('.item [data-read]');
    const after = await badge('news');
    assert.equal(after.hidden, expectNews <= 1);
    if(expectNews > 1) assert.equal(after.text, String(expectNews - 1));
    assert.deepEqual(errors, []);
    console.log('通过 · 多关键词高亮、未读徽标、视频最热排行与导出当前筛选');
  }finally{ await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
