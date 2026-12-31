// 视频卡片回归：固定四段顺序、仅全部评论可折叠、依据与倾向、评论分页、纠错与搜索。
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
  // 每条视频固定顺序：视频简介 → 评论总结 → 全部评论 → 总体倾向；仅全部评论默认折叠。
  const mismatches = await p.evaluate(() => {
    const bad = [];
    const labelOf = { intro: '视频简介', discussion: '评论总结', comments: '全部评论', tendency: '总体倾向' };
    for (const v of YOUTUBE_DATA.videos) {
      const card = document.querySelector('.yt-card[data-yt-id="' + v.videoId + '"]');
      if (!card) { bad.push([v.videoId, 'missing']); continue; }
      const hasIntro = !!(v.intro || v.summary);
      const hasDisc = !!(v.discussion || []).length;
      const hasComments = !!(v.comments || []).length;
      const hasTen = !!(v.tendency && v.tendency.label);
      if (!!card.querySelector('.yt-intro') !== hasIntro) bad.push([v.videoId, 'intro']);
      if (!!card.querySelector('.yt-discussion') !== hasDisc) bad.push([v.videoId, 'discussion']);
      if (!!card.querySelector('.yt-comments-section') !== hasComments) bad.push([v.videoId, 'comments']);
      if (!!card.querySelector('.yt-tendency') !== hasTen) bad.push([v.videoId, 'tendency']);
      const order = [...card.querySelectorAll('.yt-detail > .yt-section')].map(x => x.dataset.ytSection);
      const want = ['intro', 'discussion', 'comments', 'tendency'].filter(k => ({ intro: hasIntro, discussion: hasDisc, comments: hasComments, tendency: hasTen })[k]);
      if (JSON.stringify(order) !== JSON.stringify(want)) bad.push([v.videoId, 'order', order.join('>')]);
      const hasSections = !!(v.summary && v.summary.sections && v.summary.sections.length);
      const sum = card.querySelector('.yt-summary');
      if (!!sum !== hasSections) bad.push([v.videoId, 'summary']);
      if (sum && (sum.closest('.yt-intro') === null || sum.hidden)) bad.push([v.videoId, 'summary-visible']);
      for (const sel of ['.yt-intro', '.yt-discussion', '.yt-tendency']) {
        const el = card.querySelector(sel);
        if (el && el.hidden) bad.push([v.videoId, 'hidden', sel]);
      }
      const showBtns = [...card.querySelectorAll('[data-yt-show]')];
      if (showBtns.some(b => b.dataset.ytShow !== 'comments')) bad.push([v.videoId, 'extra-fold']);
      if (hasComments) {
        if (showBtns.length !== 1) bad.push([v.videoId, 'comments-toggle']);
        const box = card.querySelector('[data-yt-extra="comments"]');
        if (!box || !box.hidden) bad.push([v.videoId, 'comments-default-open']);
      } else if (showBtns.length) bad.push([v.videoId, 'comments-toggle-empty']);
    }
    return bad;
  });
  assert.deepEqual(mismatches, []);
  assert.equal(await p.locator('#ytStats').innerText(), '共 68 个视频');
  assert.equal(await p.locator('.yt-card [data-yt-show]:not([data-yt-show="comments"])').count(), 0);
  const firstLabels = await p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"] .yt-section-title').allInnerTexts();
  assert.deepEqual(firstLabels, ['视频简介', '评论总结', '全部评论', '总体倾向']);
  if (mobile) {
    const first = p.locator('.yt-card').first();
    const introBox = await first.locator('.yt-intro').boundingBox();
    const leadBox = await first.locator('.yt-intro .yt-lead').boundingBox();
    assert.ok(introBox && leadBox && introBox.y < 844 && leadBox.y + leadBox.height <= 844,
      '手机首屏应能看到首卡视频简介与导语');
  }
  // 验收与纠错案例。
  const s = await p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]').innerText();
  for (const word of ['1 万日元', '拆机', 'Office', '授权', '重装系统', '4,500']) assert.ok(s.includes(word), 'S_-TGoT9wVM 缺少: ' + word);
  assert.ok(s.includes('依据：视频简介与评论') && s.includes('未获取字幕'));
  assert.ok(s.includes('总体倾向') && s.includes('中性'));
  assert.ok(!s.includes('分歧'));
  const tz = await p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]').innerText();
  for (const word of ['低价补贴', '法国', '税费', '15 厘米', '分歧', '纳入分析的观众样本 105 条评论、69 位去重观众']) assert.ok(tz.includes(word), 'TZv0yEbRUh8 缺少: ' + word);
  assert.ok(!tz.includes('六成'));
  const tzCardDefault = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  assert.equal(await tzCardDefault.locator('[data-yt-show="summary"]').count(), 0);
  const tzSumText = await tzCardDefault.locator('.yt-summary').innerText();
  for (const word of ['70 亿美元', '100 件', '40 件', '6.7 万家幽灵店铺']) assert.ok(tzSumText.includes(word), 'TZv0yEbRUh8 摘要缺少: ' + word);
  const pgCard = p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"]');
  const pg = await pgCard.innerText();
  const pgTen = await pgCard.locator('.yt-tendency').innerText();
  assert.ok(pgTen.includes('总体倾向') && pgTen.includes('中性'));
  assert.ok(!pgTen.includes('2/10') && !pgTen.includes('7 分'));
  assert.ok(pg.includes('创作者评论与反讽玩梗') && pg.includes('42 条评论、42 位去重观众'));
  assert.ok(pg.includes('创作者') || (await p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"] .yt-cbadge').count()) > 0);
  const ibTextDefault = await p.locator('.yt-card[data-yt-id="5IBHOJ1sP64"]').innerText();
  assert.ok(ibTextDefault.includes('词语与发音玩梗') && ibTextDefault.includes('反讽') && ibTextDefault.includes('173 条评论、162 位去重观众'));
  const pr = await p.locator('.yt-card[data-yt-id="6aN7dHi5iyk"]').innerText();
  assert.ok(pr.includes('家族口述史与个人记忆') && pr.includes('历史归责与争议史实'));
  assert.ok(pr.includes('不能把任一说法当定论') && pr.includes('174 条评论、125 位去重观众'));
  assert.ok(/总体倾向\s*中性/.test(pr));
  const ep = await p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]').innerText();
  assert.ok(ep.includes('Zack Dih') && ep.includes('玩梗') && ep.includes('证据不足'));
  assert.ok(ep.includes('观看 Zack Dih Films 广告视频后的反应') && ep.includes('简直是大片/名场面'));
  assert.ok(!ep.includes('reaction') && !ep.includes('绝对影院') && !ep.includes('看后反应'));
  const epTop = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epTop.locator('.yt-summary').count(), 0);
  assert.equal(await epTop.locator('[data-yt-show="summary"]').count(), 0);
  assert.ok(!ep.includes('完整总结'));
  assert.ok(ep.includes('粉丝玩梗与互动') && ep.includes('反讽套话') && ep.includes('218 条评论、209 位去重观众'));
  const ibCard = p.locator('.yt-card[data-yt-id="5IBHOJ1sP64"]');
  const ib = await ibCard.innerText();
  assert.ok(ib.includes('据观众讨论') && (ib.includes('Wurst/Gorke') || ib.includes('Worst/Gorke')));
  assert.ok(ib.includes('未获取简介正文与字幕'));
  assert.equal(await ibCard.locator('[data-yt-show="summary"]').count(), 0);
  assert.equal(await ibCard.locator('[data-yt-show="topics"]').count(), 0);
  assert.ok((await ibCard.locator('.yt-summary').innerText()).includes('据观众讨论'));
  const drCard = p.locator('.yt-card[data-yt-id="DRJKaAK0IqI"]');
  const dr = await drCard.innerText();
  assert.ok(dr.includes('证据不足') && dr.includes('表情') && !dr.includes('全部评论'));
  assert.equal(await drCard.locator('[data-yt-show]').count(), 0);
  assert.equal(await drCard.locator('[data-yt-extra="comments"]').count(), 0);
  assert.ok(!dr.includes('完整总结'));
  // 0SL 两个讨论主题不再重复讲衣帽间/优惠码。
  const zCard = p.locator('.yt-card[data-yt-id="0SL1ARoWqrY"]');
  const zText = await zCard.locator('.yt-discussion').innerText();
  assert.ok(zText.includes('优惠码与视频节奏') && zText.includes('皮夹克与饰品评价'));
  assert.equal((zText.match(/衣帽间/g) || []).length, 1);
  assert.ok((zText.match(/优惠码/g) || []).length <= 2);
  // 二组复核采纳：价格、温标、清单章节、仿版、来源矛盾。
  const r0 = p.locator('.yt-card[data-yt-id="0SL1ARoWqrY"]');
  const r0Text = await r0.innerText();
  assert.ok(r0Text.includes('35 英镑') && r0Text.includes('94% OFF') && !r0Text.includes('20 英镑'));
  const ru = p.locator('.yt-card[data-yt-id="utqtMMl_QL8"]');
  const ruText = await ru.locator('.yt-summary').innerText();
  assert.ok(ruText.includes('15–45°F') && ruText.includes('温标不一致'));
  const rz = p.locator('.yt-card[data-yt-id="zrPkQwnA0ng"]');
  const rzText = await rz.locator('.yt-summary').innerText();
  assert.ok(rzText.includes('仿版黏土人'));
  const rc = p.locator('.yt-card[data-yt-id="caV_x6JxCsE"]');
  const rcLead = await rc.locator('.yt-lead').innerText();
  assert.ok(rcLead.includes('音乐游戏') && !rcLead.includes('吉他英雄'));
  const rcText = await rc.innerText();
  assert.ok(rcText.includes('舞台巡游') && rcText.includes('不一致'));
  const rp = p.locator('.yt-card[data-yt-id="5pWzeM0IdMQ"]');
  assert.ok((await rp.innerText()).includes('互相矛盾'));
  const ro = p.locator('.yt-card[data-yt-id="OKCy9PfwLWk"]');
  assert.ok((await ro.innerText()).includes('11 项'));
  const roText = await ro.locator('.yt-summary').innerText();
  assert.ok(roText.includes('自动滑动鸡蛋盒') && roText.includes('26:26 充气沙发还是踩雷？'));
  const rv = p.locator('.yt-card[data-yt-id="-V05DGzhac4"]');
  const rvText = await rv.locator('.yt-summary').innerText();
  assert.ok(rvText.includes('普拉提器材 25:15') && rvText.includes('电刺激贴片 28:04'));
  // 封面标注纠正（数据层核对，图片请求已在离线测试中拦截）。
  const covers = await p.evaluate(() => Object.fromEntries(YOUTUBE_DATA.videos.map(v => [v.videoId, v.coverZh || []])));
  assert.ok(covers['ePNPhPNfXyQ'][0][4].includes('弯下腰'));
  assert.equal(covers['yy02wZrLtS0'].length, 0);
  assert.ok(covers['CNWvedYUGXw'].map(x => x[4]).join('').includes('开这辆车'));
  assert.equal(covers['JoK-YVPUAG8'].length, 0);
  assert.ok(covers['6aN7dHi5iyk'].map(x => x[4]).join('').includes('普鲁士人'));
  assert.ok(covers['cudE_B-K4pM'][0][4].includes('1 万日元平板'));
  assert.equal(covers['BOrh4En6i0w'].length, 0);
  // 原始评论默认收起，按主楼分组、保留回复归属并支持批量加载。
  const epCard = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epCard.locator('[data-yt-extra="comments"]').isHidden(), true);
  const epBtn = epCard.locator('[data-yt-show="comments"]');
  assert.ok((await epBtn.innerText()).includes('全部评论'));
  assert.ok((await epBtn.innerText()).includes('220 条'));
  assert.ok((await epBtn.innerText()).includes('展开'));
  assert.equal(await epBtn.getAttribute('aria-expanded'), 'false');
  await epBtn.click();
  assert.ok((await epBtn.innerText()).includes('收起'));
  assert.equal(await epBtn.getAttribute('aria-expanded'), 'true');
  const epExtra = epCard.locator('[data-yt-extra="comments"]');
  assert.equal(await epExtra.isVisible(), true);
  assert.equal(await epExtra.locator('.yt-cgroup').count(), 30);
  assert.match(await epExtra.locator('.yt-cmeta').innerText(), /平台显示评论总数 1162 条 · 本页展示 220 条（193 个主楼、27 条回复）· 纳入分析的观众样本 218 条 \/ 209 位（已剔除创作者 0 条、译文存疑 2 条）/);
  assert.ok(await epExtra.locator('.yt-replies .yt-hc.is-reply').count() > 0);
  assert.ok((await epExtra.innerText()).includes('译文存疑'));
  assert.ok((await epExtra.innerText()).includes('Feels how it how feels it feels feelings feel'));
  await epExtra.locator('[data-yt-cmore="50"]').click();
  assert.equal(await epExtra.locator('.yt-cgroup').count(), 80);
  assert.match(await epExtra.locator('.yt-more').innerText(), /已显示 80 \/ 193/);
  // 视频简介内的完整总结直接展示，不再有收起/展开入口；章节译文已按原文校正。
  const sCard = p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]');
  assert.equal(await sCard.locator('[data-yt-show="summary"]').count(), 0);
  assert.equal(await sCard.locator('[data-yt-show="topics"]').count(), 0);
  assert.ok(!(await sCard.innerText()).includes('完整总结'));
  assert.ok(!(await sCard.innerText()).includes('展开简介'));
  assert.ok(!(await sCard.innerText()).includes('收起简介'));
  const sSummary = sCard.locator('.yt-intro .yt-summary');
  assert.equal(await sSummary.isVisible(), true);
  const sumText = await sSummary.innerText();
  for (const word of ['过程', '细节', '拆机查看内部配置', '二手 PC', '谨防非正版 Office']) assert.ok(sumText.includes(word), '简介要点缺少: ' + word);
  assert.ok(!sumText.includes('作者章节 · 点击跳转') && !sumText.includes('字幕时间点 · 点击跳转'));
  const sStats = await sCard.locator('.yt-stat').count();
  assert.equal(sStats, 0);
  // 深页评论也能通过搜索自动定位并保留其主楼归属。
  const deep = await p.evaluate(() => {
    const v = YOUTUBE_DATA.videos.find(x => x.videoId === 'ePNPhPNfXyQ');
    const g = ytCommentGroups(v)[40];
    return g.top.text.replace(/[“”"]/g, '').slice(0, 8);
  });
  await p.fill('#ytSearch', deep);
  await p.waitForTimeout(300);
  const epDeep = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epDeep.count(), 1);
  assert.equal(await epDeep.locator('[data-yt-extra="comments"]').isVisible(), true);
  assert.ok((await epDeep.locator('[data-yt-extra="comments"]').innerText()).includes(deep));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 搜索：命中作者章节时自动展开完整总结对应位置。
  await p.fill('#ytSearch', '充气沙发还是踩雷');
  await p.waitForTimeout(300);
  const okSearch = p.locator('.yt-card[data-yt-id="OKCy9PfwLWk"]');
  assert.equal(await okSearch.count(), 1);
  assert.equal(await okSearch.locator('.yt-summary').isVisible(), true);
  assert.ok((await okSearch.locator('.yt-summary').innerText()).includes('充气沙发还是踩雷'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 搜索：命中字幕摘要或隐藏评论时自动展开到对应位置。
  await p.fill('#ytSearch', '6.7 万');
  await p.waitForTimeout(250);
  const tzCard = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  assert.equal(await tzCard.count(), 1);
  assert.equal(await tzCard.locator('.yt-summary').isVisible(), true);
  assert.ok((await tzCard.innerText()).includes('6.7 万'));
  await p.fill('#ytSearch', '第三次圣诞');
  await p.waitForTimeout(250);
  const epSearch = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  assert.equal(await epSearch.count(), 1);
  assert.equal(await epSearch.locator('[data-yt-extra="comments"]').isVisible(), true);
  assert.ok((await epSearch.innerText()).includes('第三次圣诞'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 已读只标记状态，不再收起其余板块；全部评论仍保持默认折叠。
  const readCard = p.locator('.yt-card:not(.read)').first();
  await readCard.locator('[data-yt-read]').click();
  assert.equal(await p.locator('.yt-card.read').count(), 1);
  const marked = p.locator('.yt-card.read');
  assert.equal(await marked.locator('.yt-intro').isVisible(), true);
  assert.equal(await marked.locator('.yt-tendency').isVisible(), true);
  assert.equal(await marked.locator('[data-yt-extra="comments"]').isHidden(), true);
  assert.equal(await marked.locator('[data-yt-read]').getAttribute('aria-pressed'), 'true');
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
    console.log('通过 · 四段顺序、仅全部评论折叠、依据与倾向、评论分页、纠错与搜索');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
