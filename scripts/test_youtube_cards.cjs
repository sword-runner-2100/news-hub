// 视频卡片回归：完整总结/依据、主题讨论、总体倾向、分页评论、纠错与搜索展开。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;
const BANNED = ['购物反馈', '评级抽样', '满意度', '仅凭这些热评', '暂无明确商品评价', '暂未获取到字幕或有效简介', '字幕总结', '字幕时间点'];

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
  assert.equal(await p.evaluate(() => YOUTUBE_DATA.videos.filter(v => v.summary && v.summary.basis === 'transcript').length), 0);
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
      const hasSummary = v.summary && ((v.summary.sections || []).length || (v.summary.timeline || []).length || (v.summary.chapters || []).length);
      if (hasSummary) {
        if (!card.querySelector('[data-yt-extra="summary"]')) bad.push([v.videoId, 'summary']);
        if (!card.querySelector('[data-yt-extra="summary"]').hidden) bad.push([v.videoId, 'summary-open']);
      } else if (card.querySelector('[data-yt-extra="summary"]')) bad.push([v.videoId, 'unexpected-summary']);
      if ((v.comments || []).length && !card.querySelector('[data-yt-extra="comments"]').hidden) bad.push([v.videoId, 'comments-open']);
    }
    return bad;
  });
  assert.deepEqual(mismatches, []);
  assert.match(await p.locator('#ytStats').innerText(), /共 68 个视频；67 个有评论样本：平台显示评论总数 20749 条；本页展示 8944 条.*纳入分析 8537 条 \/ 7571 位去重观众/);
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
  assert.ok(s.includes('依据：视频简介与评论') && s.includes('未获取字幕'));
  assert.ok(s.includes('总体倾向') && s.includes('中性'));
  assert.ok(!s.includes('分歧'));
  const tz = await p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]').innerText();
  for (const word of ['低价补贴', '法国', '税费', '15 厘米', '分歧', '纳入分析的观众样本 105 条评论、69 位去重观众']) assert.ok(tz.includes(word), 'TZv0yEbRUh8 缺少: ' + word);
  assert.ok(!tz.includes('六成'));
  const tzCardDefault = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  await tzCardDefault.locator('[data-yt-show="summary"]').click();
  const tzSumText = await tzCardDefault.locator('.yt-extra[data-yt-extra="summary"]').innerText();
  for (const word of ['Temu 在法国崩盘', '1:17', '隐身的创始人', '4:36', '你的包裹到底谁买单？', '7:06', '各方围攻 Temu']) assert.ok(tzSumText.includes(word), 'TZv0yEbRUh8 作者章节缺少: ' + word);
  assert.ok(!tzSumText.includes('70 亿美元') && !tzSumText.includes('降幅达 60%'));
  await tzCardDefault.locator('[data-yt-show="summary"]').click();
  const pg = await p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"]').innerText();
  assert.ok(pg.includes('总体倾向') && pg.includes('中性'));
  assert.ok(!pg.includes('2/10') && !pg.includes('7 分'));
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
  assert.equal(await epTop.locator('[data-yt-show="summary"]').count(), 0);
  assert.ok(!ep.includes('完整总结'));
  assert.ok(ep.includes('粉丝玩梗与互动') && ep.includes('反讽套话') && ep.includes('218 条评论、209 位去重观众'));
  const ibCard = p.locator('.yt-card[data-yt-id="5IBHOJ1sP64"]');
  const ib = await ibCard.innerText();
  assert.ok(ib.includes('据观众讨论') && (ib.includes('Wurst/Gorke') || ib.includes('Worst/Gorke')));
  assert.ok(ib.includes('未获取简介正文与字幕'));
  const ibBtn = ibCard.locator('[data-yt-show="summary"]');
  assert.ok((await ibBtn.innerText()).includes('查看讨论线索'));
  await ibBtn.click();
  assert.ok((await ibBtn.innerText()).includes('收起讨论线索'));
  assert.ok((await ibCard.locator('.yt-extra[data-yt-extra="summary"]').innerText()).includes('据观众讨论'));
  const drCard = p.locator('.yt-card[data-yt-id="DRJKaAK0IqI"]');
  const dr = await drCard.innerText();
  assert.ok(dr.includes('证据不足') && dr.includes('表情') && !dr.includes('查看全部评论'));
  assert.equal(await drCard.locator('[data-yt-show="summary"]').count(), 0);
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
  assert.equal(await ru.locator('[data-yt-show="summary"]').count(), 0);
  assert.ok(!(await ru.innerText()).includes('零下'));
  const rz = p.locator('.yt-card[data-yt-id="zrPkQwnA0ng"]');
  assert.equal(await rz.locator('[data-yt-show="summary"]').count(), 0);
  const rc = p.locator('.yt-card[data-yt-id="caV_x6JxCsE"]');
  assert.ok((await rc.innerText()).includes('音乐游戏') && !(await rc.innerText()).includes('吉他英雄'));
  const rp = p.locator('.yt-card[data-yt-id="5pWzeM0IdMQ"]');
  assert.ok((await rp.innerText()).includes('互相矛盾'));
  const ro = p.locator('.yt-card[data-yt-id="OKCy9PfwLWk"]');
  assert.ok((await ro.innerText()).includes('11 项'));
  await ro.locator('[data-yt-show="summary"]').click();
  const roText = await ro.locator('.yt-extra[data-yt-extra="summary"]').innerText();
  assert.ok(roText.includes('0:33') && roText.includes('迷你浓缩咖啡机') && roText.includes('26:26') && roText.includes('充气沙发还是踩雷'));
  assert.ok(!roText.includes('自动滑动鸡蛋盒'));
  const rv = p.locator('.yt-card[data-yt-id="-V05DGzhac4"]');
  await rv.locator('[data-yt-show="summary"]').click();
  const rvText = await rv.locator('.yt-extra[data-yt-extra="summary"]').innerText();
  assert.ok(rvText.includes('25:15') && rvText.includes('普拉提器材') && rvText.includes('28:04') && rvText.includes('电刺激贴片'));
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
  assert.equal(await epCard.locator('.yt-extra[data-yt-extra="comments"]').isHidden(), true);
  const epBtn = epCard.locator('[data-yt-show="comments"]');
  assert.ok((await epBtn.innerText()).includes('查看全部评论（220 条）'));
  await epBtn.click();
  assert.ok((await epBtn.innerText()).includes('收起全部评论（220 条）'));
  const epExtra = epCard.locator('.yt-extra[data-yt-extra="comments"]');
  assert.equal(await epExtra.isVisible(), true);
  assert.equal(await epExtra.locator('.yt-cgroup').count(), 30);
  assert.match(await epExtra.locator('.yt-cmeta').innerText(), /平台显示评论总数 1162 条 · 本页展示 220 条（193 个主楼、27 条回复）· 纳入分析的观众样本 218 条 \/ 209 位（已剔除创作者 0 条、译文存疑 2 条）/);
  assert.ok(await epExtra.locator('.yt-replies .yt-hc.is-reply').count() > 0);
  assert.ok((await epExtra.innerText()).includes('译文存疑'));
  assert.ok((await epExtra.innerText()).includes('Feels how it how feels it feels feelings feel'));
  await epExtra.locator('[data-yt-cmore="50"]').click();
  assert.equal(await epExtra.locator('.yt-cgroup').count(), 80);
  assert.match(await epExtra.locator('.yt-more').innerText(), /已显示 80 \/ 193/);
  // 完整总结入口在简介内、就地展开；章节译文已按原文校正。
  const sCard = p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]');
  assert.equal(await sCard.locator('.yt-extra[data-yt-extra="summary"]').isHidden(), true);
  const sBtn = sCard.locator('.yt-intro [data-yt-show="summary"]');
  assert.equal(await sBtn.count(), 1);
  assert.ok((await sBtn.innerText()).includes('展开简介'));
  assert.ok(!(await sCard.innerText()).includes('完整总结'));
  await sBtn.click();
  assert.ok((await sBtn.innerText()).includes('收起简介'));
  const sSummary = sCard.locator('.yt-extra[data-yt-extra="summary"]');
  assert.equal(await sSummary.isVisible(), true);
  assert.equal(await sCard.locator('.yt-intro').evaluate(el => el.nextElementSibling && el.nextElementSibling.dataset.ytExtra === 'summary'), true);
  const sumText = await sSummary.innerText();
  for (const word of ['05:01', 'Office 的真实身份（授权核验）', '07:54', '收尾只需 6 分钟', '09:22', '7 台没见过的电脑']) assert.ok(sumText.includes(word), '章节缺少: ' + word);
  assert.ok(!sumText.includes('办公室'));
  await sBtn.click();
  assert.ok((await sBtn.innerText()).includes('展开简介'));
  assert.equal(await sSummary.isHidden(), true);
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
  assert.equal(await epDeep.locator('.yt-extra[data-yt-extra="comments"]').isVisible(), true);
  assert.ok((await epDeep.locator('.yt-extra[data-yt-extra="comments"]').innerText()).includes(deep));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 搜索：命中作者章节时自动展开完整总结对应位置。
  await p.fill('#ytSearch', '充气沙发还是踩雷');
  await p.waitForTimeout(300);
  const okSearch = p.locator('.yt-card[data-yt-id="OKCy9PfwLWk"]');
  assert.equal(await okSearch.count(), 1);
  assert.equal(await okSearch.locator('.yt-extra[data-yt-extra="summary"]').isVisible(), true);
  assert.ok((await okSearch.locator('.yt-extra[data-yt-extra="summary"]').innerText()).includes('充气沙发还是踩雷'));
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
  // 搜索：已移除的字幕总结内容不再命中；隐藏评论命中时自动展开到对应位置。
  await p.fill('#ytSearch', '降幅达 60%');
  await p.waitForTimeout(250);
  assert.equal(await p.locator('.yt-card').count(), 0);
  await p.fill('#ytSearch', '');
  await p.waitForTimeout(250);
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
    console.log('通过 · 简介/作者章节、主题讨论、总体倾向、评论分页、字幕总结移除与搜索展开');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
