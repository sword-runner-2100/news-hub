# 每日新闻汇总台 · WorkBuddy / DeepSeek 交接

本次基于 2026 年 12 月 29 日的压缩包修改。可直接双击 `index.html` 预览。预览保留了 687 条新闻、68 个视频和 2 款游戏。新闻和 Steam 数据块与原包相同。视频区补译了 16 处标题、简介或评论，保留相应原文、视频编号及原有统计。没有从线上重新抓取新闻。

## 每天怎么读

- 默认进入「新闻动态」。按北京时间的收录日分组，卡片中的发布日期取自来源。打开原文会另开标签，已读由自己勾选。
- 先选育碧、Temu 或星标，再按日期、分类、未读筛选。按 `/` 搜索当前板块。搜索范围覆盖完整记录。精简阅读只保留标题和来源等信息。
- 当日或本组批量已读只作用于当前匹配结果，点提示中的「撤销」可以恢复。右上角菜单里的全部已读作用于整个新闻库，会先确认。
- 电脑端右侧柱形图按天筛选，手机使用「筛选」里的时间选项。视频和 Steam 可独立打开，返回新闻时保留滚动位置。
- 阅读状态保存在当前浏览器。同一网址的旧记录可迁移。在线页面和本地文件通常不共享缓存，换设备或地址前从原页面右上角导出 JSON，再在新页面导入。CSV 仅供表格查看。清空前先备份，原有标记不会随下次新闻更新恢复。

## 建议先做的三件事

1. **对齐现有仓库数据。** 这份 ZIP 是代码和数据快照，线上有可能已经新增内容。先在现有仓库的独立分支或工作副本比较差异，尤其是三个内联块和 `DATA_VERSION`。沿用现有 Git 远端、工作目录及私有配置。`setup.sh` 是旧版新建公开仓库的脚本，更新现有站点用不到它。
2. **核实发布设置。** 代码假定 Pages 从默认分支根目录构建。刷新任务需要 `contents: write`，独立 Pages 任务需要 `pages: write`。保持原有的可选密钥名称。不需要在聊天或源码粘贴任何密钥。待站点所有者决定上线后，再用 Actions 的手动刷新记录验证数据写入及 Pages 构建，手动刷新会提交变更但不会发企业微信。
3. **用真实来源校对内容。** 重点检查英文品牌词、官方帖和评论。例子包括标题中的“Temu 版”比喻、账号名称里含 Temu 的视频，以及育碧搜索里混入的无关游戏。优先加低相关标识并抽查误判，保留原文链接。新闻摘要来自来源文本，不补写没有证据的情节。

### 有新数据时如何沿用新版界面

从解压的新版目录运行下方两条命令。把路径替换为当前仓库中的页面位置。输出文件必须尚不存在。

```bash
python3 scripts/compose_page.py --data /path/to/current/index.html --output ../candidate.html
python3 scripts/validate_page.py ../candidate.html --check-js
```

工具只取指定页面的新闻、Steam、视频三块数据及新闻版本。它使用新版界面，把组合结果写入新文件。任意一块比模板旧都会拒绝生成。同一时间戳也以指定页面为准，因此旧页面中的视频原文可能替换本次补译。将候选页与现有站点及本包对照，确认没有漏掉独立改动，再把选定版本作为工作副本的 `index.html`。如果仓库与原压缩包完全相同，直接使用本包页面即可。更新时应把 `scripts/`、`.github/workflows/refresh.yml` 和页面作为配套改动一起合并。

## 主要代码位置

| 文件 | 后续改动时需留意 |
|---|---|
| `index.html` | 首屏只渲染新闻。`visit` 管理板块和阅读位置，`matchNews` 负责条件组合，`renderTimeline` 负责按日分组。`stateKey` 将旧版 4 组重复 ID 的阅读状态拆开。 |
| `scripts/page_io.py` | 解析标记、转义内联 JSON、写入临时文件、检查快照是否过期、替换和备份。 |
| `scripts/refresh_source.py` | 每个来源在单独副本里抓取和合并。更新通过校验后，才允许相应数据块进入待提交页面。 |
| `scripts/validate_page.py` | 提交前检查三块数据、格式、唯一性及内联脚本语法。 |
| `scripts/fetch_news.py` | 先选入围新闻再解析 Bing 链接。新闻和 LinkedIn 分别有 90 秒翻译预算，超时保留原文。 |
| `scripts/fetch_youtube.py` | 云端字幕尝试窗口 80 秒，单条最多 10 秒。失败时用简介。 |
| `scripts/update_steam.py` | 一款游戏更新失败时保留该款的旧统计和旧时间。 |
| `.github/workflows/refresh.yml` | 北京时间 09:00 和 21:00 两次排期。同分支串行。主新闻失败会明确报错，其他已验证的数据仍可提交。仅首次早间定时任务、主新闻成功、提交成功且有新增时尝试企业微信早报。 |
| `scripts/push_wechat.py` | 以完整新闻条目控制早报字节数，优先兼顾两个话题，并注明省略数量。 |

## 复验

```bash
python3 scripts/validate_page.py --check-js
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/check_baseline.py --self-test
python3 scripts/check_baseline.py --map
```

Python 测试用标准库。`--check-js` 需要 Node，静态校验不会执行抓取。可选浏览器测试 `node scripts/test_reader.cjs` 使用已安装的 Playwright 和 Chromium，可通过 `CHROME_PATH` 指定 Chrome。它在临时浏览器环境里运行，阻止 HTTP 请求。

本次在交付快照上通过了 58 项 Python 测试、47 项基线检查、7 项故障自检和 Chrome 下 7 种宽度的三个板块检查。另做了工作流语法检查与模拟，覆盖早晚场次、手动触发、重跑、旧版本和发布失败。新视频出现未译文字时，内容基线可能再次提示，需要按原文复核。它与提交前结构校验分开运行。

本次没有部署、调用带密钥的真实外部抓取或发送微信。仓库权限、实际外部接口、在线封面和早报送达仍需在现有部署环境中确认。项目包保留了原来的历史报告，未复制私有 `.workbuddy/` 记忆目录。该目录留在原始压缩包中，无需上传到网站。

## 可复制给 DeepSeek 的任务

> 请先阅读 HANDOFF.md，在现有 news-hub 工作副本对齐最新的三个数据块，复跑离线检查。沿用新闻优先的单文件页面、原有存储键和网址。优先校对官方帖译文和低相关视频，核实当前的 Pages 发布来源与刷新日志。把已经验证和仍需在线验证的事项分别列出。现阶段先完成本地修改，发布与外发消息由我另行安排。


## 2026-12-29 第二轮完善（WorkBuddy）

只改界面脚本与样式，三个内联数据块和 `DATA_VERSION` 未动，新闻 687 条、视频 68 条、Steam 2 款与原包一致。

- **搜索**：关键词按空白（含全角空格）拆成多个词，全部命中才保留；各词可分别命中标题、摘要、来源、分类或话题。命中处在新闻标题/摘要/来源、视频标题/简介/评论汇总/完整简介/热评/字幕要点中高亮（`<mark class="hl">`，先转义再包裹，正则特殊字符按字面处理）。
- **导航未读徽标**：`#sections` 里「新闻动态」「视频速览」各有一个 `[data-badge]`，显示今日未读（新闻按收录日，视频按上榜日），为 0 时隐藏；在 `renderFilters`、`renderYtActs`、`markGroup` 中刷新。
- **视频最热排行**：视频页新增「最新 / 最热」切换（`ytSort`，只在本次会话有效）。最热模式按播放量降序平铺，封面左上角显示名次 `.yt-rank`，不出现按日折叠按钮，`yt-readall` 等批量操作仍作用于当前筛选结果。单卡就地切换已读时保留名次。
- **导出当前筛选**：筛选菜单新增 `#exportFiltered`，按当前话题、日期、分类、未读和关键词导出 CSV（`news-hub-filtered-日期.csv`）；`exportCSV(items, suffix)` 兼容原有无参调用。
- 其余：菜单按钮补 `aria-haspopup`。

新增 `scripts/test_browser_features.cjs`（同样拦截全部外网请求）。本轮已在本地通过：`validate_page.py --check-js`、58 项 Python 测试（本机 WorkBuddy 沙箱的 sitecustomize 会让 `mkdir(exist_ok=True)` 误报，改用 `python3 -S -m unittest ...` 验证）、`check_baseline.py --self-test`、`test_reader.cjs` 和 `test_browser_features.cjs`，并在 1440/390/320 宽度、明暗主题下截图核对。仍未做：真实仓库对齐、Pages 发布验证、外发消息，以及交接文档里提到的官方帖译文与低相关视频复核。

## 上线记录（2026-12-29）

- 已把本包合并进现有仓库 `sword-runner-2100/news-hub` 的 `main` 分支（提交 `2c06dbe`）：`index.html`、`scripts/`、`.github/workflows/refresh.yml`、`README.md`、`.gitignore`（保留原有 `.workbuddy/` 与 `reports/`）。数据块沿用本包版本，线上旧页面的 YouTube 译文比本包少 8 条，新闻与 Steam 数据一致。
- 推送前在仓库副本复跑：`validate_page.py --check-js`、58 项 unittest、`check_baseline.py --self-test`（54 项）、`test_reader.cjs`、`test_browser_features.cjs`、工作流 YAML 解析，均通过。
- GitHub Pages 已为 `2c06dbe` 自动构建成功（`pages-build-deployment` success）。线上 `https://sword-runner-2100.github.io/news-hub/` 与本地 `index.html` 字节一致，真实浏览器打开核对：徽标 3 / 8、搜索 `temu 财报` 27 条含 12 处高亮、视频 68 张卡片、最热排行 68 个名次、Steam 2 块面板、无脚本报错。
- 新工作流 `刷新新闻汇总台` 已被 GitHub 识别为 active；尚未手动触发刷新，`WECHAT_WEBHOOK` 仍未配置，首次定时运行前如需验证可在 Actions 手动运行（会真实抓取并在有变化时提交，不发早报）。

## 2026-12-29 第三轮：Steam「添加游戏」（WorkBuddy）

线上提交：`25c4db2`（功能）→ `74c390d`（联调时工作流自动添加的 Counter-Strike 2）→ `415de1e`（回复 Issue 显式指定仓库的修复）→ `6694616`（回滚测试游戏，恢复两款基础游戏）。

- **数据**：`STEAM_DATA.games` 每款新增可选 `icon`（Steam 方形社区图标，32px，`shared.akamai.steamstatic.com/community_assets/images/apps/<appid>/<hash>.jpg`）。`SEED`、`YOUTUBE`、`DATA_VERSION` 未动；线上当前仍是三角洲行动、暗区突围：无限两款。
- **内联搜索目录**：新增 `STEAM_CATALOG` 数据块（957 款：Steam 官方最多人在玩 Top100 + SteamSpy 榜单，用 `IStoreBrowseService/GetItems` 批量取简中/英文名、开发商、图标 hash），由 `scripts/build_steam_catalog.py` 生成，页面约 800 KB。SteamDB 对本机与 Actions IP 均返回 403，故不抓其页面，改用 Steam 官方商店接口与上述方图标。
- **页面**：Steam 面板底部新增「添加游戏」按钮与 `<dialog id="gameDlg">`：可搜简中/英文名或 AppID，支持粘贴 SteamDB 链接 / AppID 直连；结果带方形图标，「已在看板」置灰。点「添加」后：写入 `wb_newshub_pending_v1` 并显示虚线待抓取卡片（可取消），同时打开预填 GitHub 新建 Issue（标题 `[添加游戏] 名称（AppID N）`，正文含 `<!-- steam-appid: N -->`）；弹窗切到等待视图。页面每 8 秒拉 `raw.githubusercontent.com/.../main/index.html` 解析 `STEAM_DATA` 就地合并、清理 pending、toast（最多 36 次，pending 30 分钟过期）。图标加载失败回退字母头像；卡片底部补 SteamDB 链接，数据来源链接按游戏生成；卡片配色扩为 6 色。
- **云端**：`.github/workflows/add-game.yml` 监听 `issues.opened`，仅处理站长创建且标题含 `[添加游戏]` 的 Issue。`scripts/add_steam_game.py` 取元数据 + SteamCharts 7 天数据，追加到 `STEAM_DATA.games`（上限 8 款；旧游戏记 `updatedAt=原顶层时间`、顶层 `updatedAt=now`，下次定时刷新会清除 partial 标记），整页 `check_page` 通过后写回。工作流负责校验并提交、冲突时 reset 到远端重跑、请求并等待 Pages 构建、最后评论并关闭 Issue（`GH_REPO` 显式指定，避免未检出仓库时 `gh` 推断失败）。
- **抓取**：`fetch_steam.py` 的关注列表改为读取页面 `STEAM_DATA.games`（读不到退回默认两款），新加游戏会被下次定时刷新带上。
- **校验与测试**：`validate_page.py` 改为「至少 2 款、含基础两款 2507950/2073620、AppID 唯一、图标可选且为 https」，新增 `check_catalog`；`check_baseline.py` 放宽两条 Steam 断言并新增添加游戏/图标/来源链接检查（49 项全过，自检 57 项）；新增 `test_add_steam_game.py`，unittest 共 70 项；新增 `test_game_add.cjs` 浏览器回归。
- **联调**：Issue #1 触发工作流真实添加 Counter-Strike 2 成功（3 张卡片、图标与数据正确、Pages 构建成功），其间暴露 `finish` 任务 `gh` 未指定仓库的报错；修复后用 Issue #2（重复添加三角洲行动）验证评论与自动关闭均正常。两个测试 Issue 已关闭，测试游戏已回滚。

## 2026-12-29 第三轮修正：改为页面内直接增删（去掉 GitHub Issue 确认）

站长反馈「添加不该要我去 GitHub 确认，另外加一个删除按钮」。上一节的 GitHub Issue 添加流程已整套移除，改为本机即时增删：

- **移除**：`.github/workflows/add-game.yml`、`scripts/add_steam_game.py`、`scripts/test_add_steam_game.py`；新增 `scripts/test_fetch_steam.py`（`fetch_steam.load_apps` 离线用例）。
- **添加**：弹窗搜索（目录 / AppID / SteamDB 链接）点「添加」后立即写入 `wb_newshub_local_games_v1`（`{games:[{appId,nameZh,nameEn,dev,icon,at}], hidden:[]}`），看板出现「本机添加」卡片（方形图标、名称、开发商、SteamCharts / SteamDB 链接），弹窗关闭，提示条带「撤销」。不打开任何新窗口、不改仓库、不需要登录。
- **删除**：每张卡片头部（云端与本机都算）有 `.gp-del` 删除按钮。云端游戏删除 = 本机隐藏（写入 `hidden`），下方出现「已隐藏 N 款看板游戏 · 恢复显示」；在弹窗里对已隐藏的云端游戏点「添加」等于取消隐藏。本机游戏删除 = 从 `games` 移除，确认框后生效，提示条可撤销。
- **清理**：pending 卡片、等待视图、raw.githubusercontent 轮询合并、Issue 链接生成相关代码与样式全部删掉；`exportJSON` 增加 `steam:{games,hidden}`，`importBackup` 合并恢复，用于跨设备带走。
- **校验**：`check_baseline.py` 去掉 add-game.yml 依赖，新增「添加游戏：入口、目录与本机增删」「添加游戏不再要求 GitHub 确认」两项（50 项通过，自检 58 个 OK）；unittest 共 61 项；`test_game_add.cjs` 重写，覆盖直连添加、不弹新窗口、刷新保留、导出含 steam、删除与撤销、隐藏/恢复、SteamDB 链接直连、已在看板状态。
- **取舍说明**：浏览器读不到 SteamCharts（无 CORS 响应头，公开 CORS 代理对 SteamCharts/Steam 均失败），静态页也没有可写入仓库的凭据，所以本机添加的卡片不显示在线人数与走势，只给 SteamCharts / SteamDB 链接；云端清单（带人数、走势、定时刷新）仍由维护者用脚本/提交扩展。若某天想要「点一下就能进云端」，需要再引入有凭据的后端（Cloudflare Worker 等）或站长一次性配置令牌，目前未做。
- **上线时保留站长已添加的游戏**：站长在旧流程上线后通过 Issue #3 添加了「彩虹六号：围攻」（AppID 359550，提交 `fd9d751`，来自 SteamCharts 的在线 36,928 / 24h 峰值 98,886）。合并新版界面时用 `scripts/compose_page.py --data <origin/main 的 index.html>` 以新版界面为模板、取线上最新数据，保留了这款游戏和它的图标；当前线上云端清单为三角洲行动、暗区突围：无限、彩虹六号：围攻三款。

## 2026-12-29 第四轮：添加的游戏恢复人数与走势，新增 7 日 / 30 日 / 半年（WorkBuddy）

站长反馈「本机添加的卡片不显示在线人数和 7 日走势……把它添加回来，同时加上 30 日、半年时间范围」。改动如下：

- **数据**：`fetch_steam.summarize` 新增 `history`（近 180 天日度聚合：近约 30 天为小时点聚合、约 90 天为日点、更早为 SteamCharts 月度点，故更早日期 `n=1`）；`STEAM_DATA.games[]` 每款同时保留 `daily`（7 天）与 `history`。`update_steam.py` 的 `SERIES_FIELDS` 加入 `history` 并校验行字段。已在 19:34 重新抓取：三款游戏（三角洲 / 暗区 / 彩虹六号）各有 92 行 `history`。
- **校验**：`validate_page.py` 放宽为「≥1 款、AppID 唯一」，可校验可选 `history`；`check_baseline.py` 同步放宽并新增「Steam 历史序列（30 日 / 半年视图）」「添加游戏：一次连接后自动云端取数」两项（共 51 项；自检含删入口、删云端提交函数、删范围按钮）。
- **云端增删**：新增 `scripts/steam_game.py`（`--action add|remove --appid`）与 `.github/workflows/steam-game.yml`（`workflow_dispatch`，`contents: write` + 独立 `pages: write` 任务，冲突时 reset 到远端重跑）。add：`IStoreBrowseService` 取元数据 + SteamCharts 7/180 天数据，追加（上限 10）并整页校验；remove：删条目（至少留 1 款）。不再使用 Issue 确认。
- **页面**：`wb_newshub_steam_v2` 保存 `{token, hidden, pending}`；弹窗新增「连接 GitHub 云端（只需一次）」视图——粘贴仅含 `Actions: Read and write` 的细粒度令牌（创建链接预填 name/description/target_name/expires_in=90/actions=write），用 `GET /repos/...` 验证后保存；之后点「添加」→ 乐观出现「云端取数中」卡片 + `POST .../actions/workflows/steam-game.yml/dispatches`（`{ref:"main", inputs:{action:"add", appid}}`）→ 每 6 秒拉 raw `index.html` 解析 `STEAM_DATA` 合并，完成即变完整云端卡片（重建 `renderSteam`、`syncSteamCloud`、`ensureSteamWatch`、`pendingAddHTML`；旧 `wb_newshub_local_games_v1` 自动迁移为待取数项）。删除：已连接→云端 remove + 本地隐藏 + 「云端处理中」提示（可重试/不再等待）；未连接→仅本机隐藏可恢复。导出备份含 `steam.hidden/pending`，不含令牌。
- **时间范围**：Steam 标题旁 `7 日 / 30 日 / 半年` 分段控件（`data-srange`，写入 `prefs.steamRange`）；`gameSeries(g, days)` 从 `history`/`daily` 截取，`gameChartSVG` 重写为按点数自适应坐标标签与圆点（7 日全标、30/180 取 6 个刻度与约 14 个圆点，均可悬停/聚焦看气泡）；`gameNoteHTML` 更新文案并提示缺少 history 的情况。
- **测试**：unittest 72 项（新增 `test_steam_game.py`、`test_fetch_steam.py` 的 history 聚合与 `test_validate_page` 的 history 用例）；三套浏览器回归中 `test_game_add.cjs` 重写（7/30/半年点数、令牌连接、dispatch 请求体与 Bearer、mock raw 合并、删除与恢复、导出）；修复布尔 `data-*` 属性用 `dataset` 取到空串的 bug（改 `hasAttribute`）。
- **说明**：SteamCharts 与 Steam 接口都无 CORS，公开 CORS 代理（allorigins / codetabs / corsproxy / r.jina.ai / ntfy / jsonblob 等）在本机与 Actions 均失败或 403，匿名队列也不可达，所以「点一下就能让云端取数」只能靠一次性令牌；令牌仅 Actions 写权限、只存本机，90 天到期需重新粘贴。

### 第四轮上线与联调记录

- 提交：`bc49476`（历史序列 + 30 日/半年视图 + 令牌连接 + `steam-game.yml` / `steam_game.py` + 校验/测试/文档）；此前 `8c78e36` 为本机增删版本，`fd9d751` 为站长用 Issue 流程加的彩虹六号（已保留）。
- 线上联调：`gh workflow run steam-game.yml -f action=add -f appid=1172470` → 运行成功，工作流提交 `2d93d14`（Apex Legends™，abbr AL，current 114,051，daily 7 + history 92 + 图标），Pages 构建成功，线上页面 4 款；再 `action=remove` → 提交 `b4dea06` 移除，Pages 构建成功，线上恢复 3 款（三角洲 / 暗区 / 彩虹六号），每款 daily 7 + history 92。工作流添加时旧游戏带 `updatedAt=19:34`、顶层 `19:40`，页面显示「部分更新于 19:40」，下一次 21:00 定时刷新生效后自动清掉。
- 线上浏览器实测：3 张卡片图标全部加载、3 个删除按钮、`7 日 / 30 日 / 半年` 切换后首卡圆点数 7 → 11 → 14，脚注随范围变化；未连接令牌时点「添加」进入连接视图；无脚本报错；手机宽度无溢出。
- 注意：`test_game_add.cjs` 用 `window.fetch` mock 覆盖 `api.github.com` / `raw.githubusercontent.com`，不触网；`gh workflow run` 的 dispatch 权限来自站长令牌（细粒度 PAT，Actions: Read and write，存本机 `wb_newshub_steam_v2.token`，不随导出 JSON 备份写出）。


## 2026-12-31 第五轮：视频速览卡片简介与评论重写（DeepSeek）

- **数据模型**：`YOUTUBE_DATA.videos[]` 改用 `intro`（导语）、`briefPoints`（`{s}` 分点）、
  `briefSource`（transcript / description / mixed / curated / none）、`discussion`（`{s}` 评论讨论）与
  精简后的 `topComments`（仅 `text`、`likes`）。彻底删除 `feedback / sampled / sentiment / themes /
  commentSummary / summary / summarySource / summaryPoints / aiSummary / chapters` 等旧字段。
- **页面**：移除 `ytRating`、`yt-meter`、`yt-count`、`yt-base`、`yt-feedback` 及相关样式与清样；
  卡片默认展示简洁导语、独立信息分点（默认最多 2 条，其余可展开）与精炼的「评论讨论」，无有效信息整块省略；
  原始热评默认收起，可点「查看热评」展开；搜索覆盖全部新字段（含收起的分点与热评）。筛选、排序、已读、
  折叠与其它板块保持不变。旧记录若缺新字段仍可按旧字段回退渲染，但不会显示购物反馈。
- **生成源**：新增 `scripts/youtube_brief.py`（离线清洗简介、生成导语/分点、过滤无效热评；
  `build_discussion` 从有效评论截取精炼讨论草稿，全新 ID 也会生成）；`fetch_youtube.py` 不再生成情绪/主题/抽样/评论结论，输出 `briefAuto` 草稿（含 `discussion`）；`update_youtube.py`
  按 `briefAuto` 保护整理过的简介与评论并在合并时清除旧字段；`localize_cards.py` 只补译；
  删除 `product_feedback.py`、`test_product_feedback.py`、`compact_comment_summaries.py`。
- **存量内容**：68 条视频全部重写为简短版本（64 条有导语，25 条有补充分点，54 条有评论讨论，54 条有有效热评；
  3 条无有效材料仅保留标题与元数据）。验收样例 `S_-TGoT9wVM` 与 `TZv0yEbRUh8` 已按原始简介/字幕要点/评论
  核实后写入；法国案例中流量与消费额口径不一致的 60% 降幅等数字已删除，不含真假判定、满意度套话或乱码。
- **测试**：unittest 74 项、`validate_page.py --check-js`、`check_baseline.py --self-test`、Chrome 下
  `test_reader.cjs`、`test_browser_features.cjs` 与新增 `test_youtube_cards.cjs`（桌面 1320、移动 390）。

## 2026-12-31 第六轮：空卡补全、完整总结、更多评论与总体倾向（DeepSeek）

- **根因排查**：`ePNPhPNfXyQ` 的旧简介全是社交/商务链接与版权声明，被清洗规则整段丢弃；`DRJKaAK0IqI` 简介只有 @ 账号标签、评论全是表情；`5IBHOJ1sP64` 简介为空、评论为德语且旧流程只保留 5 条且译错。全量层面：旧流程每视频只取 5 条热评、无回复，部分日韩含汉字评论被错误当作中文跳过翻译，8 条标题为机翻误译（KXl/gXW/3d5/7ud/cudE/BOrh/yy02/dPvp），部分封面 OCR 译文与图不符或被叠加成残句。
- **数据与页面**：`YOUTUBE_DATA.videos[]` 使用 `summary`（`basis` / `basisText` / `coverage` / `sections` / `timeline`）、`discussion`（`{topic, points}` 主题结构）、`tendency`（正向/负向/中性/分歧/证据不足 + 理由 + 样本范围）、`comments`（全部采集并翻译的有效评论，含 `isReply`）、`commentStats`；`stats` 区分视频总数与有效评论样本。卡片默认展示简短导语与依据覆盖、至多 2 个主题的讨论和独立倾向框；完整总结（过程/细节/结论与时间点）默认收起可展开，其余主题可展开，全部评论分页每页 6 条；搜索覆盖所有字段，命中隐藏总结或评论时自动展开到对应页。
- **评论与倾向**：通过 YouTube Data API v3 补抓 68 条视频的详情、评论与回复（67 条可读取，`xFA8fsQ8KUs` 返回 404 沿用原页面 3 条热评），批量翻译为中文并过滤推广/纯表情/无有效文本；有效评论 8944 条（含回复 2066 条），原为 182 条、0 回复。倾向仅基于评论；作者评分不计入；提问、比价、历史分享不计正负。
- **纠错**：KXlqzUaET8w、gXWYJ_ghc0U、3d5TR2JajcE、7udCHTBT_eQ、cudE_B-K4pM、BOrh4En6i0w、yy02wZrLtS0（Napoleon Dynamite 保留专名）、dPvpngOxV6Y（去除“发表于 3 小时前”）标题/导语已按原文修正；ePN/yy02/CNW/JoK/6aN 等封面译文纠正，无法核实的残句清空。`7udCHTBT_eQ` 的 91 赞长帖经 API 核实为创作者本人留言，不计入观众评价；`PgO7NnOpFEI` 任天堂仿制品质疑可在评论追溯，作者评分不进倾向，回归倾向为中性；`6aN7dHi5iyk` 历史/身份讨论回归倾向为中性。
- **依据与限制**：本机匿名访问 YouTube 仍要求登录，无法取得视频画面与音频，未绕过限制；字幕通道也不可用。因此按依据分层标注：字幕分段要点 19 条、简介与作者章节/原文 42 条、简介+评论 2 条、评论 1 条、元数据+评论 3 条、沿用旧记录 1 条；其中 26 条带时间点（19 条字幕时间点 + 7 条作者章节）。未使用付费模型。
- **测试**：unittest 76 项、`validate_page.py --check-js`、`check_baseline.py` 57 项及 `--self-test`、`test_reader.cjs`、`test_browser_features.cjs`、`test_youtube_cards.cjs`（桌面+移动）全部通过。

## 2026-12-31 第七轮：预览验收修正（DeepSeek）

- **章节与措辞复核**：`S_-TGoT9wVM` 时间线按日文原简介重译，05:01 由“办公室的真实身份”改为“Office 的真实身份（授权核验）”，补入 01:32 先拆机、07:54 收尾只需 6 分钟、09:22 7 台没见过的电脑、06:50 12 个 Key 等；其余作者章节（bXPo、7ud、m5v、QeE、O7A、6aN、Q13）由原文重译，删除 `TZv0yEbRUh8` 时间线里 9:07 的 150 万/60% 争议数字并改为“6 月至 9 月下滑趋势”。`ePNPhPNfXyQ` 用“看后反应”替代 reaction，“绝对影院”改为“简直是电影名场面”，评论原文同步修正；全局“无字幕/未取得字幕”统一为“未获取字幕”。
- **归因与倾向**：`5IBHOJ1sP64` 导语/依据/要点改为“据观众讨论”；仅元数据/评论/沿用的卡片完整总结按钮改为“查看依据与范围”，不再称作完整总结。`S_-TGoT9wVM` 总体倾向由“分歧”改为“中性”（成本估算、重装建议与新手提醒不构成相反立场）；`JoK-YVPUAG8` 游戏内猜测改为中性；当前“分歧”仅 `TZv0yEbRUh8` 与 `dULgrFJQjYY`。清理非购物卡片中重复的商品/平台免责声明与统计栏重复提示。
- **阅读与评论**：完整总结入口移到简介下方并就地展开；卡片顺序为视频内容（简介+完整总结）→ 评论讨论（含其余主题）→ 全部评论 → 总体倾向。全部评论按主楼分组、回复缩进归属；默认显示 20 个主楼，提供“加载更多 50 个主楼”和“显示全部”，不再 6 条一页翻 37 页；搜索命中深页评论时自动展开并加载到该主楼。
- **测试**：unittest 76 项、validate_page --check-js、check_baseline 59 项与自检、test_youtube_cards.cjs（含 Office 章节、加载更多与深页搜索定位、移动首屏）、test_reader.cjs、test_browser_features.cjs 全部通过。预览位于 `/Users/darcy/work/news-hub-previews/v4/`。

## 2026-12-31 第八轮：按钮按来源命名、原文对照与评论存疑标注（DeepSeek）

- **来源按钮与无额外信息**：`ePNPhPNfXyQ`、`DRJKaAK0IqI`、`KXlqzUaET8w`、`JoK-YVPUAG8` 仅重复简介/元数据的信息已移除展开块且不再显示展开按钮；`ePNPhPNfXyQ` 导语改为“RICHLEV 观看 Zack Dih Films 广告视频后的反应（25:43）…”。按钮按来源命名并随状态切换：字幕要点→展开/收起字幕总结；简介→展开/收起简介；纯评论→查看/收起讨论线索；旧记录→查看/收起来源。页面不再出现“完整总结”。依据与覆盖合并为单行。
- **ePN 玩梗原文**：为 ePN 全部 220 条评论对齐并保留英文原文，`Absolute cinema`→“简直是电影名场面”、`LEV HAS POSTED!` 保留人名 LEV；`speed died first on the 2011 Jupiter incident` 标注“原文梗，含义待核”，`Feels how it how feels it feels feelings feel` 标为“语义不明的英文玩梗（见原文）”；两条均标记 `uncertain`，不计入倾向分析，并展示原文。后续抓取评论保留 `orig`，翻译后数字不一致或未译出时自动标 `uncertain`，讨论/倾向生成跳过存疑评论。
- **评论展示**：默认展示 30 个主楼，保留“加载更多 50 个主楼”和“显示全部”，回复缩进归属主楼；搜索深页评论自动加载到对应主楼；宽窄屏均无横向溢出。
- **测试**：unittest 78 项、validate_page --check-js、check_baseline 59 项及自检、test_youtube_cards.cjs、test_reader.cjs、test_browser_features.cjs 全部通过。预览位于 `/Users/darcy/work/news-hub-previews/v5/`。

## 2026-12-31 第九轮：二组复核并入与依据口径统一（DeepSeek）

- **字幕依据口径**：主分支 20 个字幕标记与新版之差来自 `xFA8fsQ8KUs`（旧版有字幕摘要+5 个时间点，API 已 404）；现恢复其 transcript 依据并标“沿用旧记录，平台当前返回 404”，使字幕依据仍为 20 条。所有字幕依据改为“字幕片段与旧摘要（非逐字稿）”，不再出现“全篇字幕/完整总结”。
- **二组复核采纳**：`ocuF3x8Y19U` 改为最便宜拖车式锯木机；`dULgrFJQjYY` 分开原简介与旧摘要的冲突案例；`PgO7NnOpFEI` 补充皮套、USB-C/3.5mm、500 合 1 掌机 3/10 等细节并清理时间线；`-rP1N95gqjg` 补 60 兹罗提与 HOLY 广告信息；`Hx6LzX9Xks0`/`okDGvFaHefQ` 标明“零元/全部免费”为博主口播口径、未核实规则；`utqtMMl_QL8` 采用原简介 15–45°F 睡袋并并列冲突说明，不改写为“零下 40 度”；`-MOeGZrcRy4`、`caV_x6JxCsE`（音乐游戏，不写死《吉他英雄》）、`OKCy9PfwLWk`（标题 10 件 vs 简介 11 项清单+6 章节）、`zrPkQwnA0ng`（仿版黏土人）、`xFA8fsQ8KUs`、`hb2TkN6m4wo`、`9g1bbLsGClw`、`TZv0yEbRUh8`（70 亿美元、6 月 100 件→9 月不足 40 件；字幕 150 万人/60% 注明为消费口径；2 亿罚单标低置信+4 作者章节）、`l4rXmbdWqc8`（150 PSI 充气泵与 18 项清单）、`5pWzeM0IdMQ`（标题/简介与字幕来源矛盾）、`-V05DGzhac4`（14 件清单+15 作者章节）、`0SL1ARoWqrY`（599→35 英镑 94% OFF，去掉旧摘要 20 英镑）、`K7CjZQyIBrk`（6 件商品与价格）均已并入；未采纳任何促销码/商务链接，仅保留必要的赞助披露。
- **无额外信息不展开**：删除 30 张仅复述导语或元数据卡片的展开块，ePN/DRJ/KXl/JoK 等无额外信息卡片不再显示展开按钮；按钮按来源与开合状态显示“展开/收起简介、字幕总结、讨论线索、来源”。作者章节作为独立字段渲染并参与搜索。
- **测试**：unittest 78 项、validate_page --check-js、check_baseline 60 项及自检、test_youtube_cards.cjs（含 TZ 口径、OKC 章节搜索、-V05 章节、复核样例、深页评论与手机首屏）、test_reader.cjs、test_browser_features.cjs 均通过。预览位于 `/Users/darcy/work/news-hub-previews/v6/`。

## 2026-12-31 第十轮：第三路评论复核并入与观众样本统计（DeepSeek）

- **评论复核并入**：`ePNPhPNfXyQ` 讨论改为“粉丝玩梗与互动”，注明 Absolute cinema/Hugging 的反讽与内部梗，倾向仍证据不足；`5IBHOJ1sP64` 补“词语与发音玩梗 / ‘健康’反讽与真实反馈 / 反讽还是真实”三主题，倾向中性；`PgO7NnOpFEI` 分开观众正负体验、创作者本人评论（《我的世界》评论带创作者标识）、反讽 Switch 仿制品质疑与使用提问/中性比价/4GB 测试争议；`6aN7dHi5iyk` 修正 Zosia.B 与 slavomoslavo 译文（“被灭绝并被德国化”“波拉布斯拉夫人”“马佐夫舍公爵康拉德”“齐格蒙特一世”“博娜·斯福尔扎”），讨论分为“家族口述史与个人记忆 / 历史归责与争议史实 / 语言复兴的不同意见”，明确争议史观不能当定论，倾向中性。`0SL1ARoWqrY` 重复的“优惠码+衣帽间”讨论合并为“优惠码与视频节奏”，第二主题改为“皮夹克与饰品评价”。
- **样本口径**：为全部评论补作者短哈希与创作者标记（官方 API 重抓；ePN 0 条、5IB 7 条、PgO 1 条、7ud 10 条、TZ 25 条等创作者评论被识别）；新增 commentStats 字段：平台显示评论总数、已采集展示数（顶层/回复）、创作者本人剔除、译文存疑剔除、纳入分析评论数与去重观众数、表情/无文本反应。ePN 展示 220 条、剔除 2 条译文存疑后纳入分析 218 条/209 位去重观众；全页平台总数 20749 条、展示 8944 条（回复 2066）、纳入分析 8537 条/7571 位去重观众（剔除创作者 405 条、译文存疑 2 条）。倾向样本范围与评论面板、面板总览统计同步；创作者与存疑评论从讨论/倾向规则中排除，并给创作者评论加“创作者”徽标。
- **更新流程**：fetch_youtube 抓取作者哈希与创作者标记；youtube_brief 新增 comment_stats/scope_text/refresh_comment_stats 并排除 creator/uncertain；update_youtube/localize_cards 在翻译与合并后刷新统计，自动草稿视频的倾向随最终样本重算；新增视频同样区分平台/展示/分析样本。
- **测试**：unittest 79 项、validate_page --check-js、check_baseline 62 项及自检、test_youtube_cards.cjs（桌面+移动，含创作者徽标、样本口径、0SL 去重、三路复核）、test_reader.cjs、test_browser_features.cjs 全部通过。预览位于 `/Users/darcy/work/news-hub-previews/v7/`。

## 2026-12-31 第十一轮：移除视频字幕总结（DeepSeek）

- **页面与数据**：删除 20 条字幕来源视频的 `summary.sections` / `summary.timeline`（字幕总结与时间点）；3 条带作者章节的视频（`OKCy9PfwLWk` 6 条、`TZv0yEbRUh8` 4 条、`-V05DGzhac4` 15 条）只保留原简介作者章节并把 `basis` 改为 `description`，其余 17 条移除 `summary`。卡片仍保留导语、评论讨论、总体倾向与评论。页面去掉“展开/收起字幕总结”入口与“字幕时间点”渲染，数据来源说明同步修改。
- **生成流程**：`fetch_youtube.py` 抓到字幕时只用其整理导语，不再生成字幕总结/时间点；若原简介含作者章节则按 `description` 保留章节，否则 `summary` 为空。
- **测试**：unittest 79 项、`validate_page.py --check-js`、`check_baseline.py` 62 项、`test_youtube_cards.cjs`（桌面+移动）、`test_reader.cjs`、`test_browser_features.cjs` 通过；`check_baseline.py --self-test` 在原始 main 副本上同样因既有的 `vids` 未定义崩溃（与本次改动无关）。
