// 视频速览卡片回归：新版简介/评论讨论渲染、购物反馈清零、搜索与宽窄屏布局。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;
const BANNED = ['购物反馈', '评级抽样', '满意度', '仅凭这些热评', '抽样 ', '暂无明确商品评价', '暂未获取到字幕或有效简介'];

async function check(browser, viewport, mobile) {
  const ctx = await browser.newContext({ viewport, locale: 'zh-CN', timezoneId: 'Asia/Shanghai' });
  const errors = [];
  await ctx.route(/^https?:/, r => r.abort());
  ctx.on('page', p => p.on('pageerror', e => errors.push(e.message)));
  ctx.setDefaultTimeout(6000);
  const p = await ctx.newPage();
  await p.goto(pageURL);
  await p.click('#sections a[href="#ytPanel"]');
  assert.equal(await p.locator('.yt-card').count(), await p.evaluate(() => YOUTUBE_DATA.videos.length));
  assert.equal(await p.locator('.yt-rating,.yt-feedback,.yt-meter,.yt-count,.yt-base').count(), 0);
  const panelText = await p.locator('#ytPanel').innerText();
  for (const word of BANNED) assert.ok(!panelText.includes(word), '残留文案: ' + word);
  // 每条视频按数据决定是否渲染简介/讨论；空数据不出现占位。
  const mismatches = await p.evaluate(() => {
    const bad = [];
    for (const v of YOUTUBE_DATA.videos) {
      const card = document.querySelector('.yt-card[data-yt-id="' + v.videoId + '"]');
      if (!card) { bad.push([v.videoId, 'missing']); continue; }
      const hasIntro = !!(v.intro || (v.briefPoints || []).length || v.aiSummary || v.summary || (v.summaryPoints || []).length);
      if (!!card.querySelector('.yt-intro') !== hasIntro) bad.push([v.videoId, 'intro']);
      if (!!card.querySelector('.yt-discussion') !== !!(v.discussion || []).length) bad.push([v.videoId, 'discussion']);
    }
    return bad;
  });
  assert.deepEqual(mismatches, []);
  if (mobile) {
    const first = p.locator('.yt-card').first();
    const box = await first.locator('.yt-discussion').boundingBox();
    const introBox = await first.locator('.yt-intro').boundingBox();
    assert.ok(introBox && introBox.y < 844 && box && box.y + box.height <= 844,
      '手机首屏应完整看到首卡简介与评论讨论');
  }
  const s = await p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]').innerText();
  for (const word of ['1 万日元', '拆机', 'Office', '授权', '重装系统', '4,500']) assert.ok(s.includes(word), 'S_-TGoT9wVM 缺少: ' + word);
  const t = await p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]').innerText();
  for (const word of ['低价补贴', '法国', '税费', '15 厘米']) assert.ok(t.includes(word), 'TZv0yEbRUh8 缺少: ' + word);
  for (const bad of ['六成', '60%', '150 万']) assert.ok(!t.includes(bad), 'TZv0yEbRUh8 仍有争议数字: ' + bad);
  // 搜索覆盖新字段：简介分点与评论讨论。
  await p.fill('#ytSearch', '重装系统');
  await p.waitForTimeout(250);
  assert.equal(await p.locator('.yt-card').count(), 1);
  assert.equal(await p.locator('.yt-card').first().getAttribute('data-yt-id'), 'S_-TGoT9wVM');
  assert.ok(await p.locator('.yt-card .yt-disc mark.hl').count() > 0);
  await p.fill('#ytSearch', '税费');
  await p.waitForTimeout(250);
  const ids = await p.locator('.yt-card').evaluateAll(cs => cs.map(c => c.dataset.ytId));
  assert.ok(ids.includes('TZv0yEbRUh8'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 原始热评默认收起，可展开；超过两条的分点也可按需展开。
  const firstComments = p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]');
  assert.equal(await firstComments.locator('.yt-extra[data-yt-extra="comments"]').isHidden(), true);
  const more = p.locator('.yt-card [data-yt-show="comments"]').first();
  if (await more.count()) {
    await more.click();
    assert.equal(await more.getAttribute('aria-expanded'), 'true');
  }
  await p.fill('#ytSearch', '6.7 万');
  await p.waitForTimeout(250);
  assert.ok((await p.locator('.yt-card').evaluateAll(cs => cs.map(c => c.dataset.ytId))).includes('TZv0yEbRUh8'));
  assert.ok((await p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]').innerText()).includes('6.7 万'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  await p.locator('.yt-card [data-yt-read]').first().click();
  assert.equal(await p.locator('.yt-card.read').count(), 1);
  if (mobile) {
    const overflow = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    assert.ok(overflow <= 1, '移动端横向溢出 ' + overflow);
  }
  assert.deepEqual(errors, []);
  await ctx.close();
}

async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: process.env.CHROME_PATH || undefined });
  try {
    await check(browser, { width: 1320, height: 890 }, false);
    await check(browser, { width: 390, height: 844 }, true);
    console.log('通过 · 视频简介分点、评论讨论、购物反馈移除、搜索与桌面/移动布局');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
