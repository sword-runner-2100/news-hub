// 视频卡片回归：固定四段顺序、简介去噪、评论总结过滤泛分类与长评截取、总体倾向紧凑展示与可展开依据、分页、搜索与深色模式。
const { chromium } = require('playwright');
const path = require('node:path');
const assert = require('node:assert/strict');
const { pathToFileURL } = require('node:url');
const pageURL = pathToFileURL(path.resolve(__dirname, '../index.html')).href;
const BANNED = ['购物反馈', '评级抽样', '满意度', '仅凭这些热评', '暂无明确商品评价', '暂未获取到字幕或有效简介'];

async function readBasis(card) {
  const btn = card.locator('[data-yt-basis]');
  const body = card.locator('[data-yt-basis-body]');
  const wasClosed = (await btn.getAttribute('aria-expanded')) === 'false';
  if (wasClosed) await btn.click();
  assert.equal(await body.isVisible(), true);
  const text = await body.innerText();
  if (wasClosed) await btn.click();
  return text;
}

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
  // 每条视频固定顺序：视频简介 → 评论总结 → 全部评论 → 总体倾向；全部评论与倾向依据默认折叠。
  const mismatches = await p.evaluate(() => {
    const bad = [];
    for (const v of YOUTUBE_DATA.videos) {
      const card = document.querySelector('.yt-card[data-yt-id="' + v.videoId + '"]');
      if (!card) { bad.push([v.videoId, 'missing']); continue; }
      const rawTitle = isZh(v.title) ? v.title : '视频标题待译';
      const introModel = ytIntroModel(v, rawTitle);
      const groups = ytCommentGroups(v);
      const discModel = ytDiscussionModel(v, groups);
      const hasIntro = true;
      const hasDisc = discModel.mode !== 'none';
      const hasComments = groups.length > 0;
      const hasTen = !!(v.tendency && v.tendency.label);
      if (!!card.querySelector('.yt-intro') !== hasIntro) bad.push([v.videoId, 'intro']);
      if (!!card.querySelector('.yt-discussion') !== hasDisc) bad.push([v.videoId, 'discussion']);
      if (!!card.querySelector('.yt-comments-section') !== hasComments) bad.push([v.videoId, 'comments']);
      if (!!card.querySelector('.yt-tendency') !== hasTen) bad.push([v.videoId, 'tendency']);
      const order = [...card.querySelectorAll('.yt-detail > .yt-section')].map(x => x.dataset.ytSection);
      const want = ['intro', 'discussion', 'comments', 'tendency'].filter(k => ({ intro: hasIntro, discussion: hasDisc, comments: hasComments, tendency: hasTen })[k]);
      if (JSON.stringify(order) !== JSON.stringify(want)) bad.push([v.videoId, 'order', order.join('>')]);
      const hasSections = introModel.sections.length > 0;
      const sum = card.querySelector('.yt-summary');
      if (!!sum !== hasSections) bad.push([v.videoId, 'summary']);
      if (sum && (sum.closest('.yt-intro') === null || sum.hidden)) bad.push([v.videoId, 'summary-visible']);
      if (card.querySelector('.yt-intro .yt-basis')) bad.push([v.videoId, 'intro-basis']);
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
      const basisBody = card.querySelector('[data-yt-basis-body]');
      if (basisBody && !basisBody.hidden) bad.push([v.videoId, 'basis-default-open']);
      const basisBtn = card.querySelector('[data-yt-basis]');
      if (basisBtn && basisBtn.getAttribute('aria-expanded') !== 'false') bad.push([v.videoId, 'basis-aria']);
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
  // 典型问题卡：“他在新婚之夜遇到了一个女人”（-cwSpItBJHw）已按人工稿复核，无 briefAuto。
  assert.deepEqual(await p.evaluate(() => YOUTUBE_DATA.videos.filter(v => v.briefAuto).map(v => v.videoId)), []);
  const nwCard = p.locator('.yt-card[data-yt-id="-cwSpItBJHw"]');
  const nwIntro = await nwCard.locator('.yt-intro').innerText();
  assert.ok(nwIntro.includes('创作者在评论中称，视频由 AI 制作，故事取材于真实事件。该说法未经独立核实。'));
  assert.ok(!nwIntro.includes('依据：') && !nwIntro.includes('平台简介原文'));
  const nwDisc = await nwCard.locator('.yt-discussion').innerText();
  assert.ok(nwDisc.includes('视频来源') && nwDisc.includes('有观众追问视频从哪里来，并担心它会损害当事人的名誉。'));
  assert.ok(!nwDisc.includes('其他讨论') && !nwDisc.includes('如果女孩苦涩') && !nwDisc.includes('霍达'));
  const nwTen = await nwCard.locator('.yt-tendency').innerText();
  assert.ok(nwTen.includes('总体倾向') && nwTen.includes('中性') && nwTen.includes('有效样本 5 条'));
  assert.ok(!nwTen.includes('判断原因') && !nwTen.includes('样本范围'));
  const nwBasis = await readBasis(nwCard);
  assert.ok(nwBasis.includes('仅有 5 条有效观众评论，观点分散，看不出一致的褒贬倾向。'));
  assert.ok(nwBasis.includes('样本范围：') && nwBasis.includes('创作者评论'));
  assert.ok(!nwBasis.includes('平台简介原文'), '未取得有效简介时不应出现矛盾的平台简介原文');
  await nwCard.locator('[data-yt-show="comments"]').click();
  const nwComments = await nwCard.locator('[data-yt-extra="comments"]').innerText();
  assert.ok(nwComments.includes('如果女孩苦涩没有问题') && nwComments.includes('诽谤人家的女儿'), '原评论应保留在全部评论');
  await nwCard.locator('[data-yt-show="comments"]').click();

  // 复核后的 3ab2Gw8Gq3o：简洁简介、移除求关注 section、观众反馈与区分支持/食品评价。
  const tfCard = p.locator('.yt-card[data-yt-id="3ab2Gw8Gq3o"]');
  const tfIntro = await tfCard.locator('.yt-intro').innerText();
  assert.ok(tfIntro.includes('博主用一天时间试吃从 Temu 买来的食品。') && !tfIntro.includes('请在我的社交网络上关注我'));
  assert.equal(await tfCard.locator('.yt-summary').count(), 0);
  const tfDisc = await tfCard.locator('.yt-discussion').innerText();
  assert.ok(tfDisc.includes('观众反馈') && tfDisc.includes('多位观众感谢博主一年来的陪伴，也有人开玩笑说，试吃后就没再见到他。'));
  assert.ok(!tfDisc.includes('其他讨论'));
  const tfTen = await tfCard.locator('.yt-tendency').innerText();
  assert.ok(tfTen.includes('正向') && tfTen.includes('有效样本 115 条'));
  const tfBasis = await readBasis(tfCard);
  assert.ok(tfBasis.includes('支持博主') && tfBasis.includes('食品'));
  assert.ok(tfBasis.includes('视频简介原文（未获取字幕）') && !tfBasis.includes('平台简介原文'));

  // 验收与纠错案例。
  const sCard0 = p.locator('.yt-card[data-yt-id="S_-TGoT9wVM"]');
  const s = await sCard0.innerText();
  for (const word of ['1 万日元', '拆机', 'Office', '授权', '重装系统', '4,500']) assert.ok(s.includes(word), 'S_-TGoT9wVM 缺少: ' + word);
  assert.ok(s.includes('总体倾向') && s.includes('中性') && s.includes('有效样本 85 条'));
  assert.ok(!s.includes('分歧'));
  const sBasis = await readBasis(sCard0);
  assert.ok(sBasis.includes('视频简介与评论') && sBasis.includes('未获取字幕'));
  const tzCard0 = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  const tz = await tzCard0.innerText();
  for (const word of ['低价补贴', '法国', '税费', '15 厘米', '分歧', '有效样本 105 条']) assert.ok(tz.includes(word), 'TZv0yEbRUh8 缺少: ' + word);
  assert.ok(!tz.includes('六成'));
  assert.ok((await readBasis(tzCard0)).includes('纳入分析的观众样本 105 条评论、69 位去重观众'));
  assert.equal(await tzCard0.locator('[data-yt-show="summary"]').count(), 0);
  const tzSumText = await tzCard0.locator('.yt-summary').innerText();
  for (const word of ['70 亿美元', '100 件', '40 件']) assert.ok(tzSumText.includes(word), 'TZv0yEbRUh8 摘要缺少: ' + word);
  // 精简后默认最多 2 条要点，第三条细节（6.7 万家幽灵店铺）只在搜索命中时展示。
  assert.ok(!tzSumText.includes('6.7 万家幽灵店铺'));
  assert.ok(await tzCard0.locator('.yt-summary li').count() <= 2);
  const pgCard = p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"]');
  const pg = await pgCard.innerText();
  const pgTen = await pgCard.locator('.yt-tendency').innerText();
  assert.ok(pgTen.includes('总体倾向') && pgTen.includes('中性') && pgTen.includes('有效样本 42 条'));
  assert.ok(!pgTen.includes('2/10') && !pgTen.includes('7 分'));
  assert.ok(pg.includes('创作者评论与反讽玩梗'));
  assert.ok((await readBasis(pgCard)).includes('42 条评论、42 位去重观众'));
  assert.ok(pg.includes('创作者') || (await p.locator('.yt-card[data-yt-id="PgO7NnOpFEI"] .yt-cbadge').count()) > 0);
  const ibCard = p.locator('.yt-card[data-yt-id="5IBHOJ1sP64"]');
  const ibTextDefault = await ibCard.innerText();
  assert.ok(ibTextDefault.includes('词语与发音玩梗') && ibTextDefault.includes('反讽') && ibTextDefault.includes('有效样本 173 条'));
  const ibBasis = await readBasis(ibCard);
  assert.ok(ibBasis.includes('173 条评论、162 位去重观众') && ibBasis.includes('未获取简介正文与字幕'));
  const prCard = p.locator('.yt-card[data-yt-id="6aN7dHi5iyk"]');
  const pr = await prCard.innerText();
  assert.ok(pr.includes('家族口述史与个人记忆') && pr.includes('历史归责与争议史实') && pr.includes('不能把任一说法当定论'));
  assert.ok(/总体倾向\s*中性/.test(pr) && pr.includes('有效样本 174 条'));
  const prBasis = await readBasis(prCard);
  assert.ok(prBasis.includes('174 条评论、125 位去重观众'));
  const epTop = p.locator('.yt-card[data-yt-id="ePNPhPNfXyQ"]');
  const ep = await epTop.innerText();
  assert.ok(ep.includes('Zack Dih') && ep.includes('玩梗') && ep.includes('证据不足') && ep.includes('有效样本 218 条'));
  assert.ok(ep.includes('观看 Zack Dih Films 广告视频后的反应') && ep.includes('简直是大片/名场面'));
  assert.ok(!ep.includes('reaction') && !ep.includes('绝对影院') && !ep.includes('看后反应'));
  assert.equal(await epTop.locator('.yt-summary').count(), 0);
  assert.equal(await epTop.locator('[data-yt-show="summary"]').count(), 0);
  assert.ok(!ep.includes('完整总结'));
  assert.ok(ep.includes('粉丝玩梗与互动') && ep.includes('反讽套话'));
  assert.ok((await readBasis(epTop)).includes('218 条评论、209 位去重观众'));
  const ib = await ibCard.innerText();
  assert.ok(ib.includes('据观众讨论') && (ib.includes('Wurst/Gorke') || ib.includes('Worst/Gorke')));
  assert.equal(await ibCard.locator('[data-yt-show="summary"]').count(), 0);
  assert.equal(await ibCard.locator('[data-yt-show="topics"]').count(), 0);
  assert.ok((await ibCard.locator('.yt-summary').innerText()).includes('据观众讨论'));
  const drCard = p.locator('.yt-card[data-yt-id="DRJKaAK0IqI"]');
  const dr = await drCard.innerText();
  assert.ok(dr.includes('证据不足') && dr.includes('有效样本 0 条') && dr.includes('表情') && !dr.includes('全部评论'));
  assert.equal(await drCard.locator('[data-yt-show]').count(), 0);
  assert.equal(await drCard.locator('[data-yt-extra="comments"]').count(), 0);
  assert.ok(!dr.includes('完整总结'));
  assert.ok((await readBasis(drCard)).includes('仅表情/符号反应'));
  // 0SL 两个讨论主题不再重复讲衣帽间/优惠码。
  const zCard = p.locator('.yt-card[data-yt-id="0SL1ARoWqrY"]');
  const zText = await zCard.locator('.yt-discussion').innerText();
  assert.ok(zText.includes('优惠码与视频节奏') && zText.includes('皮夹克与饰品评价'));
  assert.equal((zText.match(/衣帽间/g) || []).length, 1);
  assert.ok((zText.match(/优惠码/g) || []).length <= 2);
  // 二组复核采纳：价格、温标、清单章节、仿版、来源矛盾。
  // 简介精简后这些细节不一定默认可见，改为核对数据层原文（仍可被搜索命中并展开）。
  const rawSections = id => p.evaluate(id => ((YOUTUBE_DATA.videos.find(x => x.videoId === id).summary || {}).sections || []).map(x => x.text).join('\n'), id);
  const r0 = p.locator('.yt-card[data-yt-id="0SL1ARoWqrY"]');
  const r0Text = await r0.innerText();
  assert.ok(r0Text.includes('35 英镑') && r0Text.includes('94% OFF') && !r0Text.includes('20 英镑'));
  const ru = p.locator('.yt-card[data-yt-id="utqtMMl_QL8"]');
  const ruText = await rawSections('utqtMMl_QL8');
  assert.ok(ruText.includes('15–45°F') && ruText.includes('温标不一致'));
  const rz = p.locator('.yt-card[data-yt-id="zrPkQwnA0ng"]');
  const rzText = await rawSections('zrPkQwnA0ng');
  assert.ok(rzText.includes('仿版黏土人'));
  const rc = p.locator('.yt-card[data-yt-id="caV_x6JxCsE"]');
  const rcLead = await rc.locator('.yt-lead').innerText();
  assert.ok(rcLead.includes('音乐游戏') && !rcLead.includes('吉他英雄'));
  const rcText = (await rc.innerText()) + '\n' + (await rawSections('caV_x6JxCsE'));
  assert.ok(rcText.includes('舞台巡游') && rcText.includes('不一致'));
  const rp = p.locator('.yt-card[data-yt-id="5pWzeM0IdMQ"]');
  assert.ok((await rp.innerText()).includes('互相矛盾'));
  const ro = p.locator('.yt-card[data-yt-id="OKCy9PfwLWk"]');
  assert.ok((await ro.innerText()).includes('11 项'));
  const roText = await rawSections('OKCy9PfwLWk');
  assert.ok(roText.includes('自动滑动鸡蛋盒') && roText.includes('26:26 充气沙发还是踩雷？'));
  const rv = p.locator('.yt-card[data-yt-id="-V05DGzhac4"]');
  const rvText = await rawSections('-V05DGzhac4');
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
  for (const word of ['拆机查看内部配置', '二手 PC', '谨防非正版 Office']) assert.ok(sumText.includes(word), '简介要点缺少: ' + word);
  // 「过程 / 细节」等空标签不再显示，要点以无标签列表呈现。
  assert.ok(!sumText.includes('过程') && !sumText.includes('细节'));
  assert.equal(await sCard.locator('.yt-summary h5').count(), 0);
  assert.ok(!sumText.includes('作者章节 · 点击跳转') && !sumText.includes('字幕时间点 · 点击跳转'));
  const sStats = await sCard.locator('.yt-stat').count();
  assert.equal(sStats, 0);
  // 后续刷新兼容 + 转义安全：保留自动稿兜底（无可靠简介、仅其他讨论长评截取兜底、具体主题合并、来源去矛盾与 XSS 转义）。
  const synth = await p.evaluate(() => {
    const host = document.createElement('div');
    const mockAuto = {
      videoId: 'mock_auto_1',
      title: '测试商品开箱 <img src=x onerror=alert(1)>',
      views: 1200,
      briefAuto: true,
      intro: '测试商品开箱 <img src=x onerror=alert(1)>',
      summary: { basis: 'metadata', basisText: '依据：标题与元数据（未取得字幕与有效简介）', coverage: '平台简介原文；未核实全片画面与音频', sections: [{ label: '过程', text: '请在我的社交网络上关注我' }] },
      discussion: [
        { topic: '其他讨论', points: [{ s: '这是一条不应出现在摘要里的其他讨论原句' }] },
        { topic: '价格与税费', points: [{ s: '原评论甲说这个东西含税后比当地贵一倍还不包邮' }, { s: '原评论乙说折合三十美元根本不划算' }] },
        { topic: '质量与尺寸', points: [{ s: '原评论丙说寄来的尺寸偏小做工也比较粗糙' }] },
      ],
      tendency: { label: '负向', reason: '批评占多数 <script>1</script>', scope: '样本 12 条' },
      commentStats: { analyzedComments: 12, total: 15, displayed: 12 },
      comments: [{ text: '原评论甲说这个东西含税后比当地贵一倍还不包邮', likes: 5 }],
    };
    const mockScattered = {
      videoId: 'mock_auto_2',
      title: '无简介且评论分散的自动稿',
      views: 800,
      briefAuto: true,
      intro: '',
      summary: { basis: 'metadata', basisText: '依据：标题与元数据（未取得字幕与有效简介）', coverage: '平台简介原文；未核实全片画面与音频', sections: [] },
      discussion: [
        { topic: '其他讨论', points: [{ s: '这是一段自动截取的很长原始评论内容，不应当直接充当评论总结摘要' }] },
      ],
      tendency: { label: '中性', reason: '未形成明确倾向。', scope: '样本 3 条' },
      commentStats: { analyzedComments: 3, total: 4, displayed: 3 },
      comments: [{ text: '这是一段自动截取的很长原始评论内容，不应当直接充当评论总结摘要', likes: 2 }],
    };
    host.innerHTML = ytCardHTML(mockAuto) + ytCardHTML(mockScattered);
    const c1 = host.querySelector('[data-yt-id="mock_auto_1"]');
    const c2 = host.querySelector('[data-yt-id="mock_auto_2"]');
    return {
      intro: c1.querySelector('.yt-intro').textContent,
      discItems: [...c1.querySelectorAll('.yt-discussion li')].map(x => x.textContent),
      discText: c1.querySelector('.yt-discussion').textContent,
      basisText: c1.querySelector('[data-yt-basis-body]').textContent,
      injectedNodes: host.querySelectorAll('img[src="x"], script').length,
      s2Intro: c2.querySelector('.yt-intro').textContent,
      s2Disc: c2.querySelector('.yt-discussion').textContent,
      s2Comments: c2.querySelector('[data-yt-extra="comments"]').textContent,
      s2Basis: c2.querySelector('[data-yt-basis-body]').textContent,
    };
  });
  assert.ok(synth.intro.includes('暂无可靠简介'), '与标题重复的简介应回退为暂无可靠简介');
  assert.ok(!synth.intro.includes('社交网络'));
  assert.ok(synth.discItems.length >= 2 && synth.discItems.length <= 3, '自动具体主题应合并为 2-3 句短句');
  assert.ok(synth.discText.includes('价格与税费') && synth.discText.includes('质量与尺寸'));
  assert.ok(!synth.discText.includes('其他讨论') && !synth.discText.includes('原评论甲') && !synth.discText.includes('原评论乙'));
  assert.ok(!synth.basisText.includes('平台简介原文'));
  assert.equal(synth.injectedNodes, 0, 'HTML 特殊字符必须转义');
  assert.ok(synth.s2Intro.includes('暂无可靠简介') && !synth.s2Intro.includes('依据：') && !synth.s2Intro.includes('无简介且评论分散'));
  assert.ok(synth.s2Disc.includes('评论较分散，暂未归纳出共同话题。') && !synth.s2Disc.includes('其他讨论') && !synth.s2Disc.includes('自动截取的很长原始评论'));
  assert.ok(synth.s2Comments.includes('自动截取的很长原始评论'), '自动稿原评论应保留在全部评论');
  assert.ok(!synth.s2Basis.includes('平台简介原文'));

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
  // 搜索命中依据内文本时自动展开依据并高亮。
  await p.fill('#ytSearch', '69 位去重观众');
  await p.waitForTimeout(250);
  const tzBasisSearch = p.locator('.yt-card[data-yt-id="TZv0yEbRUh8"]');
  assert.equal(await tzBasisSearch.count(), 1);
  assert.equal(await tzBasisSearch.locator('[data-yt-basis-body]').isVisible(), true);
  assert.ok((await tzBasisSearch.locator('[data-yt-basis-body] mark.hl').count()) > 0);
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
  // 已读只标记状态，不再收起其余板块；全部评论与依据仍保持默认折叠。
  const readCard = p.locator('.yt-card:not(.read)').first();
  await readCard.locator('[data-yt-read]').click();
  assert.equal(await p.locator('.yt-card.read').count(), 1);
  const marked = p.locator('.yt-card.read');
  assert.equal(await marked.locator('.yt-intro').isVisible(), true);
  assert.equal(await marked.locator('.yt-tendency').isVisible(), true);
  assert.equal(await marked.locator('[data-yt-extra="comments"]').isHidden(), true);
  assert.equal(await marked.locator('[data-yt-basis-body]').isHidden(), true);
  assert.equal(await marked.locator('[data-yt-read]').getAttribute('aria-pressed'), 'true');
  // 深色模式切换无异常。
  await p.evaluate(() => { document.documentElement.dataset.theme = 'dark'; });
  assert.equal(await p.locator('.yt-card').count(), 68);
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
    console.log('通过 · 四段顺序、简介去噪、评论总结过滤、紧凑倾向与可展开依据、分页、搜索、转义与深色/移动布局');
  } finally { await browser.close(); }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
