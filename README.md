# 每日新闻汇总台

追踪育碧、拼多多 / Temu、Temu 相关视频和两款游戏的 Steam 在线人数。打开 `index.html` 即可阅读快照。页面脚本、样式和数据全部内联，原文、视频和远程封面需要联网。旧站点的升级步骤和回归测试见 [HANDOFF.md](HANDOFF.md)。

## 阅读方式

默认进入新闻动态。话题、星标、收录日期、分类、未读和关键词可同时筛选。关键词按空格拆成多个词，需全部命中（可分别命中标题、摘要、来源、分类或话题），命中处会在标题、摘要和来源中高亮。新闻按北京时间收录日分组，同一组内按原发布日期降序排列。点标题打开原文，点圆圈切换已读，点星形收藏。精简阅读会收起摘要。

顶部导航的「新闻动态」「视频速览」带今日未读徽标，跨板块浏览时也能看到当天还剩多少条未读。视频页支持「最新」（按上榜日分组）与「最热」（按播放量排行）两种排序，搜索同样支持多关键词与高亮。

右上角菜单提供自动、电脑、手机布局及 JSON 备份和 CSV 导出。筛选菜单里可以只导出当前筛选结果（含关键词、话题、日期、分类和未读条件）。浏览器会保留话题、关键词、阅读密度、星标、已读和视频折叠状态。日期、分类及未读条件只在当前页面有效。第一次打开时主题采用系统偏好，之后可手动切换。

## 定时更新

1. GitHub Actions 按北京时间 09:00、21:00 两个时段排期。每个分支同时只运行一个刷新任务。实际启动时间取决于调度队列。
2. 新闻、LinkedIn、Steam、YouTube 及视频补译各自在临时副本运行。每一步只可更新指定的数据块。失败的来源保留先前数据，其他正常结果仍能提交。主新闻失败会在最后报告。
3. `scripts/validate_page.py --check-js` 检查关键字段、标记和脚本语法。只在内容改变时提交 `index.html`，推送冲突时保留远端提交。
4. 企业微信仅在首次早间定时任务、主新闻成功且提交成功时检查本次新增。有新增且已配置 webhook 才会发送。手动触发、历史重跑、晚间均不推送。
5. 独立 Pages 任务仅在默认分支有新提交时请求构建，并检查最新构建的提交编号。GitHub 说明 [GITHUB_TOKEN 提交不会自动触发分支发布](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。本项目使用 [Pages 构建接口](https://docs.github.com/en/rest/pages/pages#request-a-github-pages-build)，仅该任务申请 `pages: write`。如果仓库已改为自定义 Pages 工作流，应在部署前按实际配置调整该任务。

## 可靠性与数据保留

- 批量新闻翻译优先标题，每批有 90 秒预算。单次请求最多等待 8 秒，无法翻译时保留原文。只对入选的 Bing 报道解析中转链接。
- 云端字幕有时限，超时使用视频简介。执行本地抓取时保留完整字幕流程。单款 Steam 游戏抓取失败时，沿用该款的旧时间。
- 各数据更新脚本共用 `scripts/page_io.py`。替换前重新核对原文，防止慢任务覆盖新页面。默认保留最近 10 个本地页面备份。云端临时副本随步骤结束清理，已提交历史可从 Git 找回。
- 导入只接受格式正确的新闻和 HTTP 或 HTTPS 外链，导入时按编号加链接合并。重复编号的旧星标、已读会先分配给各条新闻，再独立保存。损坏缓存或写入受限时页面会提示，换浏览器前先导出 JSON。

## 数据源

### 新闻：双源互补

| 源 | 作用 | 说明 |
|---|---|---|
| Google News RSS | 保数量与时效 | 支持 `when:3d` 语法精准过滤最近 3 天，单话题 20–60 条，提供准确来源名 |
| Bing News RSS | 保质量 | `description` 是正文前几句的**真实摘要**，且链接是标准 302 中转，可解析出原文直链 |

- **不用 Google News 的链接做直链**：它是加密的 protobuf 中转地址（`news.google.com/rss/articles/CBMi...`），只能逆向 Google 内部接口解码，太脆弱。浏览器点击仍能跳转原文。
- **Bing 只抓英文**：实测 `setmkt=zh-CN` 时 Bing 返回 HTML 而非 RSS。
- **摘要不靠 AI 编造**：全部来自 Bing 的正文片段，不做任何推测或补充。
- **全网英文源**：Google 13 路 + Bing 14 路，共 27 路并发抓取。抓到的英文条目会尝试自动译成中文，页面中文标题占比长期接近 100%（2026-11-11 实测 449/449）。
- **不抓中文源**：Google News 的中文源博彩 SEO 站占比过高（实测 24 条里 15 条是垃圾），清洗成本远高于收益。
- **翻译走免费接口**：Google 公开翻译端点为主、MyMemory 为备，无需任何 API key。想保留英文原文加 `--no-translate`。
- **垃圾过滤**（必须做）：博彩/SEO 站会把广告词混进 Google News 中文源，实测「育碧」24 条里能有 15 条是这类垃圾。脚本内置关键词黑名单、来源黑名单、标题竖线数判定，以及 `'s Library` 这类个人频道噪声，自动丢弃。

### 翻译质量的三道保险

机器翻译直接套用会出不少洋相，所以加了几层处理：

1. **品牌名占位符保护** —— 翻译前把 Temu / PDD Holdings / Ubisoft / Rainbow Six 等 38 个专有名词换成占位符，译后还原。不这么做 Temu 会被音译成「特姆」「特木」。
   - 占位符必须带词边界 `(?<!\w)...(?!\w)`：否则 `Anno`（纪元这款游戏）会把 `announces` 切成 `QXnQXunces`，整句结构被打断，翻译接口就会乱翻。
2. **术语预替换** —— Trailer→预告片、Season Pass→赛季通行证、price target→目标价、year-on-year→同比 等 25 条。同样走占位符，否则译好的中文术语会被翻译接口二次处理（「免费游玩」曾被改成「免费站立」）。
3. **中英混合标题豁免** —— 含 3 个以上中文字符就不送翻译，避免把「Ubisoft正式确认Rainbow Six自己的XCOM」这类标题翻坏。

**历史条目回填**：翻译功能是后来加的，之前抓的还是英文。
`scripts/backfill_translate.py` 可把存量英文条目批量回译（幂等，可重复运行）。

### 去重：为什么不能只靠 url

早期只按 url 去重，而 Google 源的链接是**加密中转地址**（`news.google.com/rss/articles/CBMi...`），
同一篇文章换个关键词或市场抓回来 url 就变了。结果同一事件反复入库 ——
实测全站 168 条里有 48 条是重复，「Ubisoft 出售了一款游戏…」一条出现 4 次。

三道去重（逻辑集中在 `scripts/dedupe_lib.py`，增量和存量共用）：

1. **精确键** —— 标题去标点后取前 40 字比对
2. **2-gram 相似度** —— 兜住「同一事件、不同译法」。翻译接口不是确定性的，
   同一篇报道会译出「结束对多个平台的支持」和「结束多平台支持」这种字面不同但同源的标题
3. **url** —— 兜底

相似度用 **overlap 系数**（交集 / 较小集合）而非 Jaccard：同一事件的两条报道常常一长一短，
Jaccard 惩罚长度差（0.275），overlap 才如实反映「短的被长的包含」（0.483）。

两个反直觉的坑：

- **剔除 25 字符以上的英文专名**。`Assassin's Creed Black Flag Resynced` 归一化后有 31 个字符，
  单它一个就贡献几十个 gram，会把「更新 1.0.7 发布」和「传言将登陆 Switch 2」这两条**不同新闻**
  顶到 0.66 判定为重复。但短专名（Temu、Ubisoft、Poşta Română）必须保留 ——
  剔掉后「Temu 与罗马尼亚邮政签署协议」和「Poşta Română 与 Temu 达成合作」就对不上了。
- **阈值宁松勿紧**。0.45 是实测卡出来的（同一事件 0.46~0.82，不同新闻 0.00~0.29）。
  漏合并只是多显示一条重复，误杀是真的丢新闻，后者找不回来。

`scripts/dedupe_news.py` 用于清洗存量（幂等，可重复运行），本次把 131 条洗到 94 条。

### Steam 在线人数

SteamCharts 的非公开数据端点：

```
https://steamcharts.com/app/<appId>/chart-data.json
→ [[毫秒时间戳, 在线人数], ...]
```

前段是月度点，后段细化到**每小时采样**。按 UTC 日期分桶，取 max 作日峰值、mean 作日均值。

| 游戏 | AppID |
|---|---|
| Delta Force（三角洲行动） | 2507950 |
| Arena Breakout: Infinite（暗区突围：无限） | 2073620 |

**添加与删除游戏**：Steam 面板底部有「添加游戏」按钮，弹窗里可以搜索内置的 Steam 游戏目录（957 款热门游戏，简中/英文名、AppID 均可搜），也可以直接粘贴 SteamDB 链接或 AppID。每款结果带 Steam 方形游戏图标（`community_assets/images/apps/<appid>/<hash>.jpg`）。点「添加」后云端会自动抓取在线人数与走势，约 1 分钟看板出现完整卡片（图标、在线、24h/历史峰值、7 日 / 30 日 / 半年折线），不需要在 GitHub 上逐次确认。

- **一次性连接**：在线数据来自 SteamCharts，浏览器不能直接读取（无 CORS），静态页也没有写仓库的凭据。所以第一次添加时弹窗会引导你粘一个 GitHub 细粒度令牌（只需 `Actions: Read and write` 权限，页面已预填名称/权限/90 天有效期的创建链接，仓库只选 `sword-runner-2100/news-hub`）。令牌只存在本机 `localStorage`（`wb_newshub_steam_v2`），只用于调 `workflow_dispatch`；之后每次点「添加」都直接触发 `steam-game.yml`，页面每 6 秒拉 `raw.githubusercontent.com` 上的 `STEAM_DATA` 合并，取到后卡片自动变成带图表的云端卡片。找不到令牌或过期时弹窗底部会提示重新连接。
- **删除**：每张卡片右上角有删除按钮。已连接令牌时，确认后立刻隐藏并在云端清单移除（`action=remove`，约 1 分钟，所有设备同步）；尚未连接时只在当前浏览器隐藏，可用「已隐藏 N 款看板游戏 · 恢复显示」找回。至少保留一款游戏。
- **时间范围**：Steam 面板标题旁的 `7 日 / 30 日 / 半年` 切换全部卡片，选择记在 `prefs.steamRange`。数据来自每款游戏的 `history`（`fetch_steam.py` 聚合 SteamCharts 近 180 天：近约 30 天小时点、约 90 天日点、更早为月度点，所以半年视图较早月份是月度采样，卡片脚注有说明）；没有 `history` 的旧数据会退回 `daily` 并提示下次刷新补全。
- **云端脚本**：`.github/workflows/steam-game.yml`（`workflow_dispatch`，输入 `action=add|remove` 与 `appid`）调用 `scripts/steam_game.py`：添加时取 Steam 商店元数据（简中名、英文名、开发商、图标）+ SteamCharts 7/180 天数据，整页校验后写入 `STEAM_DATA.games`（最多 10 款；旧游戏记 `updatedAt=原顶层时间`，下次定时刷新会清掉 partial 标记）；移除时直接删条目。工作流负责提交推送与 Pages 构建，令牌权限只能触发工作流，不能改仓库内容。
- `fetch_steam.py` 的关注列表读取页面 `STEAM_DATA.games`，云端清单里的游戏会被 09:00 / 21:00 的定时刷新带着走（也会补齐 `history`）。
- 旧版「本机清单」`wb_newshub_local_games_v1` 会自动迁移成待取数项，连接令牌后自动补数据；「导出 JSON 备份」带 `steam.hidden` 与 `steam.pending`（不含令牌），导入时合并。
- 弹窗搜索用的是内联在 `index.html` 的 `STEAM_CATALOG` 块，由 `scripts/build_steam_catalog.py` 从 Steam 官方榜单/接口与 SteamSpy 公开榜单生成（不抓 SteamDB 页面，SteamDB 对所有抓取 IP 返回 403）。需要更新目录时手动运行该脚本。

### YouTube · Temu 视频速览

独立的「视频速览」板块由 `fetch_youtube.py` 驱动：

```
YouTube Data API v3（需要免费的 API key，存仓库 Secret：YOUTUBE_API_KEY）
   ├─ search.list ×2     过去 48h 内的 Temu 视频（一路按播放量、一路按最新）
   ├─ videos.list        批量拉详情：时长 / 播放 / 点赞 / 评论数 / 描述
   └─ commentThreads ×N  每个视频的热门评论（relevance 前 20 条）
```

- **横向视频卡片**。电脑宽屏每行两张，窄屏每行一张。小图旁直接展示中文简介、评论汇总和最多三条热评。
  可点开较长的字幕总结、时间点及其他热评。已读状态和按日期折叠的偏好继续使用原来的存储键。
- **购物反馈**。卡片显示样本条数、明确好评及差评的数量。色条以好评和差评之和为分母。
  夸博主、提问、纯互动和难以判断的留言不计入色条，样本不能代表全体买家。
  校对过的评论样本与汇总按视频编号一起保留。新视频由 `scripts/product_feedback.py`
  对已取得的热评进行保守匹配，实际样本量显示在卡片内。没有明确反馈时显示原因。
- **封面和备用翻译**。云端 `scripts/localize_cards.py` 使用
  [RapidOCR](https://pypi.org/project/rapidocr-onnxruntime/) 检测新封面文字，生成网页中文标注。
  标注坐标以 320×180 为基准，原图来自视频站。低清小字、特殊字体及后续换封面可能导致漏识别或标注错位。
  接口未译出的文字由 [M2M-100 的量化版本](https://huggingface.co/mydubber-org/m2m100-418M-ct2-int8)
  在运行任务的机器上尝试补译。模型按需下载并校验文件，约 496 MB，不会打包进网页。
  该步骤有独立的超时和降级处理。未通过校验的标注不显示，原始文本留待后续补译。
- **中文展示和补译**。抓取和合并使用同一套语言判断（`scripts/youtube_zh.py`），覆盖
  标题、字幕总结、视频简介、字幕摘句、章节和热评，保留 `titleOriginal` 供对照和搜索。
  合并时还会补译没有再次上榜的历史视频。译文缓存在本机 `inbox/yt-translation-cache.json`。
  对暂时无法取得中文的摘要，卡片显示翻译状态，可从视频链接核对原文。缺少字幕和有效简介时只显示标题。
  可用 `python3 scripts/translate_youtube_content.py --dry-run` 检查待译量，去掉参数可单独补译。
- **阅读操作**。可按视频标题、原始标题、频道和摘要搜索，筛选有字幕或未读的条目。
  摘要可展开，点时间戳可定位原视频。筛选期间批量已读只作用于筛选结果。
  新闻按七个收录日分批显示，搜索和导出仍覆盖全部历史数据。
- **过滤**：时长 < 60 秒的 shorts 默认丢弃（`--min-duration` 可调），标题+描述须含 "Temu"。
- **配额**：每天约 210 units（搜索 200 + 详情 1 + 评论 8），免费额度 10000 units/天。
- **合并**：`update_youtube.py` 按 videoId 去重，新数据覆盖旧数据（但高级总结来源不会被低级来源降级），
  中文优先于未译原文。用原标题和简介原文指纹识别重复抓取，保留校对过的译文。
  近 10 天内抓到过的视频保留在页面上，上限 **96 条**（`MAX_VIDEOS`）。数据没变化不改动文件。
- **没配 key 时的行为**：`fetch_youtube.py` 打印 `[SKIP]` 后 exit 0，不影响其他抓取步骤。
- **配置只需两步**：
  1. 到 [Google Cloud Console](https://console.cloud.google.com/) 新建项目 → 启用 **YouTube Data API v3** →
     凭据 → 创建 **API 密钥**（免费额度，无需绑卡）
  2. `gh secret set YOUTUBE_API_KEY --repo sword-runner-2100/news-hub --body "<API key>"`

## 目录结构

```
index.html                      页面本体（数据内联在 SEED / STEAM / YOUTUBE 三个标记块里，另有 STEAM_CATALOG 搜索目录）
scripts/
  fetch_news.py                 抓新闻（Google + Bing 双源，自动译中）
  fetch_linkedin.py             抓 Temu 官方 LinkedIn 帖（SDUI/RSC 解析，需 LI_AT）
  fetch_steam.py                抓 Steam 日度数据
  fetch_youtube.py              抓 Temu 视频 + 字幕 + 热评（需 YOUTUBE_API_KEY）
  update_news.py                把新闻合并进 index.html（去重、排序、备份、幂等）
  update_steam.py               把 Steam 数据合并进 index.html
  build_steam_catalog.py        生成「添加游戏」弹窗的内联搜索目录（STEAM_CATALOG 块）
  steam_game.py                 云端清单增删：抓 Steam 元数据与 SteamCharts 7/180 天数据并写回页面
  update_youtube.py             把视频合并进 index.html（总结来源优先级继承）
  push_wechat.py                企业微信群机器人早报（读 inbox/added.json）
  backfill_translate.py         把存量英文条目批量回译（幂等）
  dedupe_lib.py                 去重工具（精确键 + 2-gram 相似度），增量与存量共用
  dedupe_news.py                清洗存量重复条目（幂等）
  compact_comment_summaries.py   把存量评论区总结压成一行结论（幂等）
  youtube_zh.py                  YouTube 中文检测、并发翻译、校验与缓存
  translate_youtube_content.py   单独补译存量视频
  check_baseline.py             不可回退基线检查 / 自检 / 最小上下文包（只读）
  page_io.py                    共享读写、转义、备份与过期快照保护
  refresh_source.py             分来源隔离抓取、仅合并通过校验的改动
  validate_page.py              提交前结构检查与可选脚本语法检查
  compose_page.py               用指定的现有数据生成独立候选页
  test_reader.cjs               可选浏览器回归
  test_browser_features.cjs     可选浏览器回归：搜索高亮、徽标、视频最热排行、导出筛选
  test_game_add.cjs             可选浏览器回归：时间范围、令牌连接、云端取数、删除/恢复、导出
  test_fetch_steam.py           离线验证 fetch_steam 的关注列表读取与 180 天历史聚合
  test_steam_game.py            离线验证 steam_game 的元数据解析、追加/移除与上限
.github/workflows/refresh.yml   定时刷新及 Pages 构建
.github/workflows/steam-game.yml 「添加/删除游戏」触发的 workflow_dispatch（抓取并写回云端清单）
```

数据在 HTML 里用标记块包裹。脚本按标记整段替换，**仅在新闻数据变化时**更新 `DATA_VERSION`，视频和 Steam 各自使用 `updatedAt`（空变化不写文件、不备份）：

```js
/* <<<SEED_DATA_START>>> */
const SEED_DATA = [...];
const DATA_VERSION = "...";
/* <<<SEED_DATA_END>>> */
```

## 本地跑一次

```bash
python3 scripts/fetch_news.py --no-update    # 只抓不写，看看抓到了什么
python3 scripts/fetch_news.py                # 抓 + 写入 index.html
python3 scripts/fetch_steam.py               # 刷新 Steam 数据
```

常用参数：

| 脚本 | 参数 | 说明 |
|---|---|---|
| fetch_news.py | `--days 3` | Google 源保留最近 N 天 |
| fetch_news.py | `--bing-days 7` | Bing 源时间窗（它带摘要但更新慢，窗口放宽） |
| fetch_news.py | `--max 8` | 每个话题最多保留 N 条 |
| fetch_news.py | `--no-translate` | 跳过中文翻译 |
| fetch_steam.py | `--days 7` | 保留最近 N 天 |
| translate_youtube_content.py | `--dry-run` | 只统计待译量，不请求接口、不改动文件 |
| translate_youtube_content.py | `--workers 6` | 存量补译并发数（默认 6） |

数据合并没有变化时不改动页面。新闻版本和其他两个板块的更新时间相互独立。
`inbox/added.json` 按「同一抓取日累加、跨天重置」维护，避免 LinkedIn 那一步覆盖新闻步骤的新增，
导致早报漏发或重发旧条目。

## 抓取 LinkedIn 公司帖子（可选）

把 Temu 在 LinkedIn 发的帖子也收进汇总台。抓到的条目归入 `temu` 话题，
来源标 `LinkedIn`、分类标「官方」，不需要改页面结构。

**为什么必须配 cookie**：LinkedIn 未登录时拿不到任何帖子。实测——

| 尝试 | 结果 |
|---|---|
| 公司主页直接抓 | 只有粉丝数，帖子字段出现 0 次 |
| 帖子页 `/posts/` | 302 跳登录页 |
| RSSHub 官方实例 | 403（该路由需自托管配 cookie） |
| Bing `site:linkedin.com/...` | 0 条（搜索引擎不索引帖子） |
| Voyager 内部接口（voyager/api/...） | 全部 404 / 403，端点已下线 |

**解析方式（页面现在是 SDUI + RSC，不再是老 DOM）**

带 cookie 能拿到页面（4.8 MB，标题 "Temu: Posts"），但老的那套
`feed-shared-update-v2` DOM 已经一个都没有了：
`<code>` 标签 0 个、`permalink` 0 次、`createdAt` 0 次、可见文本里只有公司简介。
真正的数据在内嵌的 RSC 树里（组件状态用 `proto.sdui.State` protobuf 序列化）。

所以解析改成**按组件名定位**，不依赖任何 CSS 类名：

| 要什么 | 靠什么定位 |
|---|---|
| 正文 | `viewName":"feed-commentary"`，正文是里面的字符串字面量 |
| 发布时间 | `viewName":"feed-full-update"`，其后紧跟 `1d` / `2d` 这类相对时间 |
| 永久链接 | `postSlugUrl":"https://www.linkedin.com/posts/..."` |

两个坑，代码里都处理了：

- **正文被切成四种形态**：`{"children":[null,"一句话"]}`、
  换行后的 `{"children":[["$","br",null,{}],"一句话"]}`、
  中间夹 @提及/链接的 `[null,"前半句",[...]]`（结尾也可能是 `,null]`）、
  以及被加粗链出去的机构名 `{"children":["ICQRF"]}`。
  少抓任何一种都会丢掉帖子第一句。同一种模式按位置排序后拼接，
  撞上第一句就停（同一条帖子会被连续渲染两遍）。
- **链接和正文对不上号**：`postSlugUrl` 在文档里的位置跟正文顺序不一致，
  不能按下标配对。但 slug 本身是由正文前几个词生成的
  （`temu-has-signed-of-a-memorandum-of-understanding-...`），
  所以按「slug 词序列 ∩ 正文前缀」的最长公共前缀做贪心分配即可，3 条全部对上。

抓到的英文帖同样走 `fetch_news.py` 的翻译链路（品牌名占位符 + 术语表）再上页面。

**配置：**

1. 浏览器登录 linkedin.com（**建议用小号**，自动化访问违反 LinkedIn 用户协议，主号有风险）
2. F12 → Application（应用）→ Storage → Cookies → `https://www.linkedin.com`
3. 复制 `li_at` 的 Value
4. 存进仓库：

```bash
gh secret set LI_AT --repo <用户名>/<仓库名> --body "<复制的值>"
```

**没配置时**：脚本静默跳过，不影响新闻抓取。

**cookie 会过期**（几个月到一年）。失效时 LinkedIn 会回一个 `li_at=delete me`
并把请求 302 回原地址，脚本据此明确报「登录态失效」，重新取一次即可。
这一步在 workflow 里标了 `continue-on-error`，即使失效也不影响新闻和 Steam 的更新。

想换公司：改 `fetch_linkedin.py` 里的 `COMPANY`（默认 `temuapp`），
或设环境变量 `LI_COMPANY`。

## 推送到微信（可选）

有两条路，互不冲突：

**路 A：WorkBuddy 云端自动化（每天 9:20）**

自动化「news-hub · 推送当天网页新闻摘要」会去读线上页面，把当天新增条目
按板块整理成中文摘要输出。WorkBuddy 侧已连的微信只能**读**（有读会话/读消息
接口，没有发送接口），所以这是唯一能流到微信的路子。
不需要在仓库里配任何密钥。

**路 B：企业微信群机器人（GitHub Actions 里推送）**

早间定时刷新将本轮新增新闻发给已配置的企业微信群机器人。仅发送满足文首条件的更新。

**配置只需三步：**

1. 企业微信里建一个群（拉一个人进来，或用内部群）→ 群设置 → 群机器人 → 添加机器人 → 复制 Webhook 地址
   （形如 `https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxxx`）
2. 仓库 **Settings → Secrets and variables → Actions → New repository secret**
3. Name 填 `WECHAT_WEBHOOK`，Value 粘贴上面的地址，保存

也可以一条命令搞定：

```bash
gh secret set WECHAT_WEBHOOK --repo <用户名>/<仓库名> --body "<Webhook 地址>"
```

**没配置时的行为**：脚本检测到没有 `WECHAT_WEBHOOK` 就静默跳过，不影响抓取和提交。
所以你可以先跑通抓取，回头再配推送。

推送内容是企业微信 markdown：按话题分组，每条带标题链接、一句话摘要、来源与分类，
剩余空间足够时附 Steam 在线人数和采集时间。正文限 3800 字节，以完整条目为单位取舍。

**想换成别的服务**（Server酱 / PushPlus / 钉钉等）：改 `scripts/push_wechat.py` 的
`build_content()`（消息正文）和 `send()`（POST 地址与请求体）两个函数即可，
其余流程不用动。

## 部署步骤

站点发布位置如下，由 `main` 分支根目录通过 GitHub Pages（Deploy from a branch）构建。

- **网址**：https://sword-runner-2100.github.io/news-hub/
- **仓库**：https://github.com/sword-runner-2100/news-hub
- **Pages 来源**：main 分支根目录

若要在别处重新部署：

1. 在 GitHub 上新建一个**空仓库**（不要勾选 README / .gitignore）
2. 在本目录执行 `bash setup.sh`，会自动完成登录、建仓、推送、开启 Pages
3. 或手动：
   ```bash
   git remote add origin https://github.com/<用户名>/<仓库名>.git
   git branch -M main
   git push -u origin main
   ```
   然后到 **Settings → Pages**，Source 选 `Deploy from a branch`，Branch 选 `main`、目录选 `/ (root)`

上线后可在 **Actions** 中手动触发刷新。此操作会真实抓取并在有变化时提交，不会发送早报。

## 改动前先跑回归检查

三个数据块都保存在 `index.html` 内，重构前先跑以下离线检查。

```bash
python3 scripts/validate_page.py --check-js     # 校验数据及脚本语法，需 Node
python3 scripts/check_baseline.py --self-test   # 功能基线和故障自检
python3 -m unittest discover -s scripts -p 'test_*.py'  # 离线翻译与刷新回归测试
python3 scripts/check_baseline.py --map         # 输出不含数据的逻辑骨架，给模型当固定上下文
# 可选：浏览器离线交互回归（需安装 Playwright，拦截全部外网请求）
node scripts/test_reader.cjs
node scripts/test_browser_features.cjs
node scripts/test_game_add.cjs
```

覆盖：三个标记块、`DATA_VERSION`、localStorage 键与 STATE 五字段、话题枚举、AppID、
去重阈值 0.45、官方帖免去重、官方徽章、`loadItems` 补新 / `noReseed` / 复合键防 id 碰撞、
09:00 / 21:00 排期、导入导出与清空二次确认、AI 总结优先级、幂等语义、
评论区总结精简、YouTube 内容全中文与 `titleOriginal` 原文留存；浏览器回归另外覆盖
多关键词搜索与高亮、导出当前筛选、导航今日未读徽标、视频最热排行与名次、7 日 / 30 日 / 半年时间范围、令牌连接与云端取数卡片、删除与恢复。
脚本只读、零依赖，**不挂在 Actions 上**，避免误报阻断数据刷新。

> 运行时不引入任何付费 LLM / 新密钥。Hy4 这类模型只在**会话侧改代码**和**离线内容审阅**环节使用，
> 定时抓取的执行体始终是 GitHub Actions。

## 已知限制

- **自动翻译**使用免费机器翻译接口，偶尔会有生硬或轻微误译（尤其是双关语）。原文链接始终保留，可点开核对。
  极少数混合语种碎片（实测 1 条罗马化马拉雅拉姆语）接口在 `sl=auto/ml/ta/en` 下都吐回原文，
  按「失败保留原文、不编造」如实留白，已在共享语言检查中登记。
- **YouTube 内容总结分三档**：AI 字幕总结（仓库外自动化根据可用字幕写入）> 字幕摘句（带时间戳可回溯）>
  视频描述摘录；卡片标签会如实标注来源，评论区小结是统计结果而非逐条人工阅读。想看完整内容点卡片进原视频。
- **字幕在 Actions 上常被拦**：数据中心 IP 抓不到字幕，字幕总结主要靠本地 Mac 抓取后提交，
  或由外部自动化补写；云端无字幕时按既有降级链处理。
- **历史 id 碰撞**：早期 id 由截断后的 URL 生成，Bing 链接前 60 字符相同，现存 4 组共 9 条共享 id。
  新条目已改为「截断名 + 完整 URL 的 8 位哈希」，页面合并改用 `id + url` 复合键，刷新不再丢条目；
  旧标记会继承到各条同编号新闻，后续可分别修改。
- **链接**：Google 源的条目是 `news.google.com` 中转地址，浏览器点击会自动跳转到原文，但不是原文直链。Bing 中转解析失败时保留原链接。
- **摘要覆盖率**：Bing 和部分官方帖附有摘要，缺少来源摘要时只显示标题。
- **Actions 推送冲突**：如果本地也改了 `index.html`，推送前记得先 `git pull --rebase`，因为 Actions 会往同一个分支提交。
