// 视频卡片回归：完整总结/依据、主题讨论、总体倾向、分页评论、纠错与搜索展开。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;
const BANNED = ['购物反馈', '评级抽样', '满意度', '仅凭这些热评', '暂无明确商品评价', '暂未获取到字幕或有效简介'];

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
  // 每条视频按数据决定简介/讨论/倾向渲染；完整总结与全部评论默认收起。
  const mismatches = await p.evaluate(() => {
    const bad = [];
    for (const v of YOUTUBE_DATA.videos) {
      const card = document.querySelector('.yt-card[data-yt-id="' + v.videoId + '"]');
      if (!card) { bad.push([v.videoId, 'missing']); continue; }
      if (!!card.querySelector('.yt-intro') !== !!(v.intro || v.summary)) bad.push([v.videoId, 'intro']);
      if (!!card.querySelector('.yt-discussion') !== !!(v.discussion || []).length) bad.push([v.videoId, 'discussion']);
      if (!!card.querySelector('.yt-tendency') !== !!(v.tendency && v.tendency.label)) bad.push([v.videoId, 'tendency']);
      if (v.summary && v.summary.sections && v.summary.sections.length) {
        if (!card.querySelector('[data-yt-extra="summary"]')) bad.push([v.videoId, 'summary']);
        if (!card.querySelector('[data-yt-extra="summary"]').hidden) bad.push([v.videoId, 'summary-open']);
      }
      if ((v.comments || []).length && !card.querySelector('[data-yt-extra="comments"]').hidden) bad.push([v.videoId, 'comments-open']);
    }
    return bad;
  });
  assert.deepEqual(mismatches, []);
  assert.match(await p.locator('#ytStats').innerText(), /共 68 个视频；67 个有有效评论样本/);
  if (mobile) {
    const first = p.locator('.yt-card').first();
    const introBox = await first.locator('.yt-intro').boundingBox();
    const discBox = await first.locator('.yt-discussion').boundingBox();
    assert.ok(introBox && discBox && introBox.y < 844 && discBox.y + discBox.height <= 844,
      '手机首屏应完整看到首卡简介与评论讨论');
  }
  // 验收与纠错案例。
  const s = await p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]').innerText();
  for (const word of ['1 万日元', '拆机', 'Office', '授权', '重装系统', '4,500']) assert.ok(s.includes(word), 'S_-TGoT9wVM 缺少: ' + word);
  assert.ok(s.includes('依据：视频简介与评论'));
  const tz = await p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]').innerText();
  for (const word of ['低价补贴', '法国', '税费', '15 厘米', '分歧', '有效评论 130 条']) assert.ok(tz.includes(word), 'TZv0yEbRUh8 缺少: ' + word);
  for (const bad of ['六成', '60%', '150 万']) assert.ok(!tz.includes(bad), 'TZv0yEbRUh8 仍有争议数字: ' + bad);
  const pg = await p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"]').innerText();
  assert.ok(pg.includes('总体倾向') && pg.includes('中性'));
  assert.ok(!pg.includes('2/10') && !pg.includes('7 分'));
  const pr = await p.locator('.yt-card[data-yt-id="6aN7dHi5iyk"]').innerText();
  assert.ok(pr.includes('历史与家族记忆') && pr.includes('身份与语言争议'));
  assert.ok(/总体倾向\s*中性/.test(pr));
  const ep = await p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]').innerText();
  assert.ok(ep.includes('Zack Dih') && ep.includes('玩梗') && ep.includes('证据不足'));
  const ib = await p.locator('.yt-card[data-yt-id="5IBHOJ1sP64"]').innerText();
  assert.ok(ib.includes('Wurst/Gorke') || ib.includes('Worst/Gorke'));
  const dr = await p.locator('.yt-card[data-yt-id="DRJKaAK0IqI"]').innerText();
  assert.ok(dr.includes('证据不足') && dr.includes('表情') && !dr.includes('查看全部评论'));
  // 封面标注纠正（数据层核对，图片请求已在离线测试中拦截）。
  const covers = await p.evaluate(() => Object.fromEntries(YOUTUBE_DATA.videos.map(v => [v.videoId, v.coverZh || []])));
  assert.ok(covers['ePNPhPNfXyQ'][0][4].includes('弯下腰'));
  assert.equal(covers['yy02wZrLtS0'].length, 0);
  assert.ok(covers['CNWvedYUGXw'].map(x => x[4]).join('').includes('开这辆车'));
  assert.equal(covers['JoK-YVPUAG8'].length, 0);
  assert.ok(covers['6aN7dHi5iyk'].map(x => x[4]).join('').includes('普鲁士人'));
  assert.ok(covers['cudE_B-K4pM'][0][4].includes('1 万日元平板'));
  assert.equal(covers['BOrh4En6i0w'].length, 0);
  // 原始评论默认收起，分页查看全部。
  const epCard = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epCard.locator('.yt-extra[data-yt-extra="comments"]').isHidden(), true);
  await epCard.locator('[data-yt-show="comments"]').click();
  assert.equal(await epCard.locator('.yt-extra[data-yt-extra="comments"]').isVisible(), true);
  assert.equal(await epCard.locator('.yt-clist .yt-hc').count(), 6);
  assert.match(await epCard.locator('.yt-pager').innerText(), /第 1 \/ \d+ 页/);
  await epCard.locator('[data-yt-cpage]').last().click();
  assert.match(await epCard.locator('.yt-pager').innerText(), /第 2 \/ \d+ 页/);
  // 完整总结默认收起，点击展开。
  const sCard = p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]');
  assert.equal(await sCard.locator('.yt-extra[data-yt-extra="summary"]').isHidden(), true);
  await sCard.locator('[data-yt-show="summary"]').click();
  assert.equal(await sCard.locator('.yt-extra[data-yt-extra="summary"]').isVisible(), true);
  assert.match(await sCard.locator('.yt-extra[data-yt-extra="summary"]').innerText(), /过程/);
  // 搜索：命中完整总结或隐藏评论时自动展开到对应位置。
  await p.fill('#ytSearch', '6.7 万');
  await p.waitForTimeout(250);
  const tzCard = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  assert.equal(await tzCard.count(), 1);
  assert.equal(await tzCard.locator('.yt-extra[data-yt-extra="summary"]').isVisible(), true);
  assert.ok((await tzCard.innerText()).includes('6.7 万'));
  await p.fill('#ytSearch', '第三次圣诞');
  await p.waitForTimeout(250);
  const epSearch = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epSearch.count(), 1);
  assert.equal(await epSearch.locator('.yt-extra[data-yt-extra="comments"]').isVisible(), true);
  assert.ok((await epSearch.innerText()).includes('第三次圣诞'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 已读折叠仍可用。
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
    console.log('通过 · 完整总结/依据、主题讨论、总体倾向、评论分页、纠错与搜索展开');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
