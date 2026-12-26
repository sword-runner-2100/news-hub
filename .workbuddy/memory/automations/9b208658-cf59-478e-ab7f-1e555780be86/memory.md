# YouTube Temu 视频抓取自动化 — 执行记录

## 2026-09-23 20:30
- 状态：成功（[OK]，无 SKIP/FAIL）
- 抓取：8 个视频，全部带字幕（summarySource=transcript）
- AI 总结：6 个（写入 aiSummary + summarySource 改为 "ai"，title/热评已翻译中文）
- 剔除噪声：2 个 → {"videoId":"...","exclude":true}
  - 7cfI_KyhOBg：阿拉伯语家庭故事，temu 仅出现在标签
  - 1sAJ5oAol8k：塞尔维亚真人秀，"temu" 为斯拉夫语"话题"词义巧合
- 合并：update_youtube.py 成功，页面共 19 个视频（新增/更新 7）
- 推送：首次 git pull --rebase 因工作区有未提交改动失败；调整顺序（先 commit 再 pull --rebase 再 push）后成功，commit 9acb4e9
- 经验：rebase 前若工作区有改动，先 commit 本地改动再 rebase

## 2026-09-24 20:30
- 状态：抓取成功（[OK]），但 **push 失败**
- 抓取：8 个视频，全部带字幕
- AI 总结：5 个（x3Btp0JsXJM 翻车合集、_xmQWD8CD98 翻车合集P1、PNfl-QetgSc 阿塞拜疆秋装Vlog、zSvxm8s86BE 西语假金条、lu5f9dJJnhs 捏捏乐带货）
- 剔除噪声：3 个 → exclude:true
  - 7cfI_KyhOBg：阿拉伯语家庭故事（与昨日同视频），temu 仅在标签
  - uYCYriR5nQk：阿尔巴尼亚语纯引流码推广
  - U59LwDHDB-E：律师反应视频，"Temu" 仅是标题玩梗（山寨版 Zack D Films），内容与 Temu 购物无关
- 合并：update_youtube.py 成功，页面共 22 个视频（新增/更新 6）
- push：本地先 commit（96a049b）后 pull --rebase，回放今晨旧 commit 7f5c0cc（08:36 的 YouTube 刷新）时与云端 900a152..213567f 冲突；abort 重试一次仍同冲突 → 按预案放弃 push
- 遗留：本地 main 领先远端 2 个 commit（7f5c0cc、96a049b），未推送；云端 21:00 的 GitHub Actions 9 点档可能跑在云端，其有保护逻辑不会覆盖，但本地 AI 总结需用户手动解决冲突后 push（建议下次执行前先处理 rebase 冲突或 drop 旧 commit）
- 经验：早晨那次任务如果 push 失败遗留本地 commit，晚上 rebase 时会被再次回放导致冲突；冲突根源是 7f5c0cc 而非本次 96a049b

## 2026-09-25 20:30
- 状态：成功（[OK]，push 成功 c9c466e）
- 抓取：8 个视频，全部带字幕
- AI 总结：5 个（zSvxm8s86BE 西语假金条加热露馅、lu5f9dJJnhs 捏捏乐推广码带货、sx3CGofrc4A 俄语装修+Temu 开箱、ywE8595N0F8 希伯来语泳池用品测评、lNDPkUkmktg 意语加拉斯科案评论+Temu 赞助段，已如实注明主体非 Temu）
- 剔除噪声：3 个 → exclude:true
  - U59LwDHDB-E：律师反应视频（连续第三天出现），Temu 仅标题玩梗
  - 5hKSjl39voM："TEMU GTA 6"AI 恶搞短剧，Temu 为"山寨"俚语，与 Temu 购物无关
  - XEOORQGckI4：阿拉伯语"Temu Zack D Films"反应视频，同上玩梗
- 合并：update_youtube.py 首次跑 28 个视频
- push：pull --rebase 与远端新 commit 847afc1（Actions 新闻数据刷新 06:03 UTC）在 index.html 冲突；abort 重试一次仍冲突 → 改用机械解法成功：checkout --ours（远端为底）+ 重跑 update_youtube.py 重放 YouTube 数据 + rebase --continue，两侧数据都保留，最终页面 29 个视频
- 经验：与 Actions 数据刷新冲突时，"远端为底+重跑 update 脚本"比手工解冲突标记更稳，优于放弃 push

## 2026-09-26 20:30
- 状态：成功（[OK]，push 成功，最终 commit f22cfb1）
- 抓取：8 个视频，7 个带字幕（sh_F8m6Oj6E 捏捏乐视频 TranscriptsDisabled 降级为描述摘录）
- AI 总结：5 个（sx3CGofrc4A 俄语装修+Temu开箱已注明施工为主线、vr3GDuL1dj4 西语"如果Temu是一个人"讽刺拉新套路小品、DbZrtKbb1ro Temu超跑故障诊断、yQIiuhYTD6c 怪异Temu科技、mD9x-97tY8Q Fiat 500 Temu改装）；1 个无字幕仅翻译（sh_F8m6Oj6E）
- 剔除噪声：2 个 → exclude:true
  - XEOORQGckI4：阿拉伯语"Try Not To Laugh At Temu Zack D. Films"反应视频，Temu 仅标题玩梗
  - zJoks4O0G1I：波兰语 GTA6 典藏版评测（1800兹罗提不含游戏），"TEMU"是"山寨廉价"俚语
- 合并：update_youtube.py 首次 36 个视频，冲突重放后 37 个
- push：pull --rebase 与远端 7db8a1d（Actions 06:02 UTC 刷新）冲突，abort 重试一次仍冲突 → 机械解法成功（checkout --ours 远端为底 + rebase --continue + 重跑 update_youtube.py 重放），页面共 37 个视频，AI 总结验证完好（页面 summarySource=ai 共 11 条）
- 机械解法第二次成功验证，已作为标准流程

## 2026-09-27 20:30
- 状态：成功（[OK]，push 成功，最终 commit e10f65b）
- 抓取：8 个视频，全部带字幕
- AI 总结：6 个（DbZrtKbb1ro Temu超跑故障排查-连续第二天上榜、yQIiuhYTD6c 怪异Temu科技-连续第二天、rEEGeojYdjU 斯里兰卡语一年后再开箱、AbqubLeXVuo 孟加拉语捏捏乐推广码带货、TC5vk83ehS4 阿塞拜疆语订单开箱、1ko2bqQozLA 4小时直播Temu生存装备实测）
- 剔除噪声：2 个 → exclude:true
  - RwN8VbmEE88：阿拉伯语/摩洛哥方言道德故事，temu 仅在标签
  - YLqImiloSv0：MMA 柔术黑带故事短视频，"Temu" 是"地摊货/假货"俚语玩梗
- 合并：update_youtube.py 首次 44 个视频，冲突重放后 46 个
- push：pull --rebase 与远端 9f6963b（Actions 刷新）冲突 → 机械解法一次成功（checkout --ours 远端为底 + rebase --continue + 重跑 update_youtube.py 重放），页面 46 个视频，AI 总结验证完好（summarySource=ai 共 17 条）
- 机械解法第三次成功验证，标准流程稳定

## 2026-09-28 20:30
- 状态：成功（[OK]，push 成功，最终 commit 70a688a）
- 抓取：8 个视频，仅 2 个拿到字幕（当天 YouTube 直连+Invidious 大面积失败，6 个降级为描述摘录，其中含本应有字幕的英语视频）
- AI 总结：2 个（CGQ1uHMl96Q Drew 1星vs5星实测-结论一半惊喜一半翻车、ltZ05e1a60o simon42 德语智能家居坑货实测-300欧/投影仪疑连香港新加坡服务器）
- 仅翻译：4 个（0fPjzG-fsyQ 与 BiToIuubmes Tibo InShape 法语健身器材短视频、BqKAb8H9Syc 200美元沙发开箱、g5tRqPQ0Or0 充气帐篷露营）
- 剔除噪声：2 个 → exclude:true
  - CQmcyB9p31c：西语"Temu 小丑"恐怖短剧，Temu 为"山寨"俚语
  - Vz22V6HLy6o：印尼语家庭剧电影解说，"temu"是印尼语"遇见/得到"词义巧合
- 合并：update_youtube.py 首次 52 个视频，冲突重放后 53 个
- push：先 commit（f5a3903）再 pull --rebase，与远端 076fc8a（Actions 06:35 UTC 刷新）冲突，abort 重试一次仍冲突 → 机械解法第四次成功（checkout --ours 远端为底 + rebase --continue + 重跑 update_youtube.py 重放），页面 53 个视频，AI 总结验证完好（summarySource=ai 共 18 条）
- 踩坑：Write 工具会把中文文本里的弯引号「""」写成 ASCII 双引号导致 Python 脚本字符串断裂；临时脚本内嵌套引号一律用「」
- 注意：抓取耗时 10 分钟（字幕重试导致），远超平时 1 分钟，后台运行不影响结果

## 2026-09-29 20:30
- 状态：成功（[OK]，push 成功，最终 commit fcc27f3）
- 抓取：8 个视频，全部带字幕（耗时约 5 分钟）
- AI 总结：7 个（0fPjzG-fsyQ 与 rMzBiMlb72A 与 BiToIuubmes 均为 Tibo InShape 法语健身器材测评 Shorts——同一博主当天连发三条、内容不重复；CGQ1uHMl96Q Drew 一星vs五星-连续第二天（字幕被自动译成阿拉伯语）、g5tRqPQ0Or0 Matt Slays 充气帐篷-昨日无字幕今日补上总结（暴雨渗水+山火疏散）、4rVBHMnsHgQ 德语 0 欧捏捏乐兑换码带货（热评纠正小怪物=六角恐龙+童工批评）、XZYcGyG0W5c 孟加拉语 1800 美元 Temu 越野摩托组装）
- 剔除噪声：1 个 → exclude:true
  - CQmcyB9p31c：西语麦当劳小丑恐怖故事（连续第二天），Temu 仅标题玩梗
- 合并：update_youtube.py 首次 56 个视频，冲突重放后 56 个
- push：先 commit（b72b69c）再 pull --rebase，与远端 9c29f71（Actions 刷新）冲突，abort 重试一次仍冲突 → 机械解法第五次成功（checkout --ours 远端为底 + rebase --continue + 重跑 update_youtube.py 重放，重放显示新增/更新 8 个），页面 56 个视频，AI 总结验证完好（summarySource=ai 共 24 条 = 昨日 18 + 新增 6，CGQ1uHMl96Q 为沿用更新），噪声视频确认不在页面
- 机械解法已连续 5 次成功，标准流程稳定

## 2026-09-30 20:30
- 状态：成功（[OK]，push 成功，最终 commit a399d83）
- 抓取：8 个视频，7 个带字幕（EbP-k9kfqBE 印尼语无字幕，耗时约 2.5 分钟）
- AI 总结：6 个（127AeMh2DFY 罗语 Temu 摩托装备二期实测、2TDl3AbBhoQ 西语母女捏捏乐带货码 kff6759、5t__8fYvw5I 捷克语差评最多商品实测-含被删差评被平台清除的观察、QbPSlaOOdN8 Tibo InShape 法语最烂健身器材-腕器4分卷腹板2分、VUZEfG0ebbE 英语只用 Temu 食材做五星晚餐-牛排好评但餐具套装只有一把叉、PdLEnJlxLEA 西语 Temu 爆款窗式空调-90 天退货+真人客服带货码 kjp6985）
- 剔除噪声：2 个 → exclude:true
  - EbP-k9kfqBE：印尼语家庭重逢 vlog（"temu kangen"=印尼语"见面"，非 Temu 购物），无字幕
  - wU1-6bneE1k：摩洛哥方言出租车司机道德故事，temu 仅 hashtag
- 合并：update_youtube.py 首次 62 个视频，冲突重放后 63 个
- push：先 commit（d83c720）再 pull --rebase 与远端 c0529ab（Actions 06:33 UTC 刷新）冲突，abort 重试一次仍冲突 → 机械解法第六次成功（checkout --ours 远端为底 + rebase --continue + 重跑 update_youtube.py 重放），页面 63 个视频
- 事故与修复：远端 Actions 刷新把昨日 AI 总结视频 rMzBiMlb72A（Tibo InShape）降级回 description（同昨日 4rVBHMnsHgQ 事故，云端保护逻辑不彻底）；从旧 commit fcc27f3 提取该视频对象，用 python 花括号定位+补回 aiSummary/title/summarySource/热评译文，commit a399d83 已推送
- 经验：每次 push 后应 grep 校验全部历史 ai 视频的 summarySource，云端降级事故已连续两天发生，恢复方法=git show 旧 commit 提取 JSON 对象块回补
- 页面最终：summarySource=ai 共 30 条，噪声视频确认不在页面

## 2026-10-01 20:30
- 状态：成功（[OK]，push 成功，最终 commit 86588a4）
- 抓取：8 个视频，6 个带字幕（woH8ikyrdvo 日语巧克力甜品 Shorts TranscriptsDisabled、D9GyGgtcMRI 西语 El Muñe 开箱 无字幕降级），耗时约 3 分钟
- AI 总结：6 个（i0JtDOaeoLI BoostedBoiKyle 5600美元Turbo思域525匹上直线赛、QbPSlaOOdN8 Tibo InShape 腕力器4分卷腹板2分-连续第二天上榜、PdLEnJlxLEA 窗式空调-连续第二天、2bAfrvVoh0I 韩国主播金圣泰与女儿开箱+奇葩外设打游戏、uSLG7dhAmJA 阿语免费码和面机送妈妈、4RApBIZcMvc 波兰双人组畅销榜-吊床/AI眼镜/智能戒指/战术手电）
- 仅翻译：2 个（woH8ikyrdvo、D9GyGgtcMRI）
- 剔除噪声：0 个（当天 8 条全是真实 Temu 内容）
- push：先 commit（6d6b839）再 pull --rebase 与远端 e46f82e（Actions 07:06 UTC 刷新）冲突，abort 重试一次仍冲突 → 机械解法时出事故：checkout --ours 后 rebase --continue 产生空补丁，我们的 commit 被丢弃，随后的 commit --amend 误改写了远端 bot 提交（变成 95ce775），push 被 non-fast-forward 拒绝
- 修复：cp 备份好的 index.html → reset --hard origin/main → 恢复文件 → 重新 commit（f978d65）→ push 成功；随后发现云端又降级了 127AeMh2DFY 的 AI 总结、并把已剔除噪声 U59LwDHDB-E/EbP-k9kfqBE 重新加回页面（云端 re-add 噪声系首次发现）→ 从 a399d83 提取旧对象回补 + 删除两个噪声视频，commit 86588a4 推送成功
- 页面最终：70 个视频，summarySource=ai 共 34 条
- 经验：
  1) 机械解法中 rebase --continue 若本地 commit 成空补丁会被丢弃，之后千万别对 HEAD 做 commit --amend（可能改写远端提交）；改用「备份文件 + reset --hard 远端 + 重新 commit + push」最稳
  2) 云端 Actions 会把此前已剔除的噪声视频重新加回页面（机器翻译标题），每次 push 后噪声校验名单要包含全部历史剔除过的 videoId
  3) 云端降级 AI 总结已连续三天发生（保护逻辑只认 transcript 不认 ai），每次 push 后必须全量 grep 校验历史 ai 视频

## 2026-10-02 20:30
- 状态：成功（[OK]，push 成功，最终 commit 96dbc96）
- 抓取：8 个视频，全部带字幕（约 4 分钟）
- AI 总结：6 个（i0JtDOaeoLI Temu思域换离合器后首上直线赛道-连续第二天、3ZmoMQUUQRs 阿塞拜疆语400马纳特开箱、uSLG7dhAmJA 阿语和面机免费码送妈妈-连续第二天、4RApBIZcMvc 波兰畅销榜-连续第二天、D9GyGgtcMRI El Muñe 摩托边箱（昨日无字幕今日补上总结）、GW7ktkQAt3o 200美元沙发三天后复盘-28日开箱视频续集）
- 剔除噪声：2 个 → exclude:true
  - 5onNmbtq5Uo：阿语/摩洛哥方言突尼斯女孩被拐犯罪故事，temu 仅 hashtag
  - neJAWdLViAk：COD Mobile 抽皮肤视频，"Temu Ghost"是"山寨"俚语，与 Temu 购物无关
- 合并：update_youtube.py 成功，72 个视频（新增/更新 6）
- push：网络两次 SSL 闪断；pull --rebase 确认与远端 86e8d1a（Actions 06:53 UTC）冲突 → 直接用 10-01 稳妥法：reset --hard origin/main + 恢复备份 index.html + 重新 commit（39451b0）+ push 一次成功，全程未进 rebase 冲突态（推荐作为默认流程，比 rebase 机械解法更简单）
- push 后校验发现两处遗留问题（均系云端 Actions 重建页面造成，非本次产生）：
  1) 4 个历史 AI 总结被降级回 description：_xmQWD8CD98、ywE8595N0F8、vr3GDuL1dj4、AbqubLeXVuo → 花括号提取对象从旧 commit（f22cfb1/86e6e25/e10f65b）回补，修复后 ai 总数 41（34+3 新增+4 回补）
  2) 5 个历史噪声被云端加回为完整条目：5hKSjl39voM、XEOORQGckI4、zJoks4O0G1I、RwN8VbmEE88、wU1-6bneE1k → 从页面删除，修复 commit 96dbc96 已推送
- 新踩坑：校验正则 `.{0,400}?summarySource` 会跨对象误报/漏报（transcriptText 很长）；正确做法=花括号配对提取完整对象再查字段。最终用 node/python JSON.parse 整块验证（注意剥离块尾 `};` 与 `/*` 注释）
- 页面最终：67 个视频，summarySource=ai 共 41 条，全部 15 个历史噪声视频确认不在页面

## 2026-10-03 20:30
- 状态：成功（[OK]，push 成功，最终 commit fbaedc8）
- 抓取：8 个视频，全部带字幕（约 1 分钟，本次很快）
- AI 总结：7 个（VIp4XYMw0nE Dr.Ethan Kwan「Amir from Temu」Hinglish 搞笑短剧-配送员角色扮演已注明非购物测评、GW7ktkQAt3o 200美元沙发三天复盘-连续第二天/字幕被自动译成阿语、k7KHVevAz-w 与 1JrjDnZWCg8 Tibo InShape 同日双测俯卧撑板 2 分/支架 7 分、goFKBEVnMXE 乌克兰 Неїжко 20 件厨房用品-草莓切片器崩齿、vfDOv2zCL-s The OtherStuff 福特嘉年华最终集-10镑机盖通风口+120镑CarPlay、pVibmRyTXc4 波兰 Kuba1qba 小玩意合集回归-关税解读+拆三条短合集）
- 剔除噪声：1 个 → exclude:true
  - bCV9rNv1fJ0：印尼语西爪哇省长 KDM 晨间问候视频，"TITIK TEMU"=印尼语「会合点」，词义巧合
- 合并：update_youtube.py 成功，页面 74 个视频（新增/更新 7）
- push：commit（c480e04）后 pull --rebase 与远端 6d7b98e（Actions 06:19 UTC）冲突 → abort 后用 10-01 稳妥法：reset --hard origin/main + 恢复备份 + 重新 commit（fbaedc8）+ push 一次成功，未进 rebase 冲突态
- push 后校验：今日 7 个 ai 全 OK；16 个噪声 videoId（15 历史+今日 bCV9rNv1fJ0）零回归；页面 ai 总数 48（41+7）无降级
- 校验踩坑修正：ai 计数正则要匹配 `"summarySource": "ai"`（冒号带空格），此前模式漏空格导致误报 0；实际分布 48 ai / 15 description / 4 transcript

## 2026-10-04 20:30
- 状态：成功（[OK]，push 成功，最终 commit b8d125f）
- 抓取：8 个视频，7 个带字幕（5YbePSTahbM 日语生ジェラート TranscriptsDisabled 降级描述摘录）
- AI 总结：7 个（VIp4XYMw0nE Amir from Temu 续集-连续第二天、Wk_0qmhes7I Drew 一星vs五星、0Kntn7OYT8Y Dude Life 1000美元充气帐篷生存挑战、k7KHVevAz-w Tibo 俯卧撑板2/10-连续第二天、qGKVHlXHpBY 西语家庭免费码 kkd6388 带货、TI-Np0150no Greg 豪华露营打猎捕鱼+码 KM5358、6kyO0jtZWi8 意语加拉斯科案评论+Temu 赞助段已注明）；1 个仅翻译（5YbePSTahbM，热评指出冰淇淋实为国货只是顺便上 Temu）
- 剔除噪声：0 个（8 条全是真实 Temu 内容）
- 事故与修复：备份 index.html 的时机错了——在 update_youtube 之前备份，冲突恢复时把合并前旧状态推上去，第一推（708295f）实际是今晨 8:30 档本地 run 的数据（我的 AI 总结没上站，且 TI-Np0150no/6kyO0jtZWi8 缺失）；通过 grep 校验发现后重跑 update_youtube 合并 inbox JSON 再推一次（b8d125f）修复
- 关键教训：稳妥法的「备份文件」必须是 update_youtube.py 合并之后的 index.html；push 后必须 grep 校验当日 AI 总结文本确实在页面上
- 云端观察：Actions 今晨按 fetchedAt 滚动清理了 18 个 9-23 前上榜的旧视频（74→60），其中含 4 个带 AI 总结的老视频（_xmQWD8CD98/E9iiFEykA3M/yzBXRezNa7w/PNfl-QetgSc）；属 RETAIN_DAYS=10 滚动窗口策略，非降级事故，不回补
- 页面最终：62 个视频，summarySource=ai 共 49 条（昨日 48 - 云端清理 4 + 新增 5，VIp4XYMw0nE/k7KHVevAz-w 为沿用更新）；16 个历史噪声 videoId 零回归

## 2026-10-05 20:30
- 状态：成功（[OK]，push 成功，最终 commit 985d734）
- 抓取：8 个视频，6 个带字幕（6kyO0jtZWi8 意语加拉斯科、NszDvQEHQ5w 德语 AI 小玩意 无字幕降级描述摘录），耗时约 3.5 分钟；开头有瞬时代理 503 导致 [SKIP] 详情拉取失败提示，但脚本降级后仍选出 8 个并完成全流程，按 [OK] 处理
- AI 总结：4 个（Wk_0qmhes7I Drew 一星vs五星-连续第二天/字幕被自动译成阿语-烤面包机真能烙人像+越野摩托超预期、TI-Np0150no Greg 充气帐篷豪华露营-连续第二天-松鸡狩猎+码 KM5358、qGKVHlXHpBY 西语零元购开箱-连续第二天-码 KKD638、1-6617ujgcs 阿语 Temu 翻车搞笑合集）
- 仅翻译：2 个（6kyO0jtZWi8 沿用昨日 AI 总结未动、NszDvQEHQ5w 无字幕无热评只译标题）
- 剔除噪声：2 个 → exclude:true
  - Kk8kxGXfCmo：摩洛哥方言家庭伦理剧（19 岁女孩怀孕故事），temu 仅 hashtag
  - XpjArY648PI：西语 Roblox 假冒频道打假剧，「TEMU 版我的频道」=山寨俚语，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 69 个视频（新增/更新 7）
- push：commit（d1d621f）后 pull --rebase 与远端 707ff0d（Actions 06:47 UTC 刷新）冲突 → abort 后用稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 985d734 + push）一次成功
- push 后校验：4 条新 AI 总结全部在页面；ai 总数 54（昨日 49 + 新增 5，含沿用更新）；18 个噪声 videoId（16 历史 + 2 今日）零回归
- 流程稳定，无新踩坑

## 2026-10-06 20:30
- 状态：成功（[OK]，push 成功，最终 commit 7410586）
- 抓取：8 个视频，5 个带字幕（R2ImfKqrJx4 塞尔维亚语、1pRaG1rIUbw 捏捏乐 ASMR、ftHT4Qeh5vg 克罗地亚语均 TranscriptsDisabled 降级描述摘录），耗时约 3.5 分钟
- AI 总结：3 个（NszDvQEHQ5w 德语 AI 小玩意-昨日无字幕今日补上总结-1033 欧实测 9 件 AI 产品结论 AI 含量名不副实/3D 打印机实为 Creality、JpBa6dABzAI 英语 31 美元 Temu 求婚戒指情感故事-热评指疑似 AI 生成-已注明非购物测评、d5Awt1IdSnw 乌克兰语校园小物开箱-含战乱无法回家过万圣节背景）
- 仅翻译：3 个（R2ImfKqrJx4 塞语母女 haul、1pRaG1rIUbw 捏捏乐 ASMR、ftHT4Qeh5vg 克罗地亚语秋品 haul 码 kfp3647）
- 剔除噪声：2 个 → exclude:true
  - XpjArY648PI：西语 Roblox 假冒频道剧（连续第二天）
  - 7h6KFkysZyw：摩洛哥方言「sanaa 怀孕」猎奇故事，temu 仅 hashtag
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 6）
- push：commit（27e2c8f）后 pull --rebase 与远端 0e7b631（Actions 07:26 UTC 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 7410586 + push）一次成功
- push 后校验：3 条新 AI 总结全部在页面；近期 AI 视频（Wk_0qmhes7I/TI-Np0150no/qGKVHlXHpBY/1-6617ujgcs/VIp4XYMw0nE/0Kntn7OYT8Y/k7KHVevAz-w）全部保持 ai 无降级；19 个噪声 videoId（18 历史 + 今日 7h6KFkysZyw）零回归；页面 ai 共 53 条（昨日 54，1 条属 10 天滚动窗口自然淘汰，非降级）
- 流程稳定，无新踩坑

## 2026-10-07 20:30
- 状态：成功（[OK]，push 成功，最终 commit 9bc9781）
- 抓取：8 个视频，6 个带字幕（1pRaG1rIUbw 捏捏乐、R2ImfKqrJx4 塞尔维亚语均 TranscriptsDisabled 降级描述摘录），耗时约 2.5 分钟
- AI 总结：4 个（I-QRt_qagNk 英语 1.5 万美元 Temu 折叠小屋-喜剧挑战已注明、_xmQWD8CD98 Temu 翻车合集 P1-2D 印花当 3D 是重灾区、X43Erz10Do8 阿塞拜疆语 Ayka 手机壳/锅具开箱-实体店对比性价比、d5Awt1IdSnw 乌克兰语校园小物开箱-连续第二天-烛热 fondu+巨型笔实测能写）
- 仅翻译：2 个（1pRaG1rIUbw 捏捏乐打分、R2ImfKqrJx4 塞语母女 haul-连续第二天）
- 剔除噪声：2 个 → exclude:true
  - J7N6du3HdJQ：摩洛哥阿拉伯语「女性着装」道德说教视频，temu 仅 hashtag
  - UJ3lrHn0BqQ：波兰语翼骑兵盔甲考古捐博物馆视频，"temu"=波兰语「之前」，词义巧合
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 6）
- push：commit（918bb52）后 pull --rebase 与远端 2b4822c（Actions 07:05 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 9bc9781 + push）一次成功
- push 后校验：4 条新 AI 总结全部在页面（aiSummary 齐）；近期 12 个 AI 视频全部保持 ai 无降级；21 个噪声 videoId（19 历史 + 今日 2，含 YLqImiloSv0 补录）零回归；页面 68 视频 / ai 53 条（含旧 ai 自然滚动淘汰，非降级）
- 校验踩坑修正：页面 JSON 里 videoId 不一定是对象首键，`{"videoId"` 模式抓不到；改为正则定位 `"videoId": "..."` 后 rfind 回溯最近 `{` 再花括号配对，68/53 全对上
- 流程稳定，无新事故

## 2026-10-08 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 410a839，无冲突未触发稳妥法）
- 抓取：8 个视频，6 个带字幕（-W7c4JkSA7k AgeRestricted、TJTY_W5mtUQ TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（kkHltZqxFbU 罗马尼亚语 10 列伊×100 件实测-九成物有所值拟做成系列、X43Erz10Do8 阿语 Ayka 手机壳/浴袍-3-5马纳特壳质感超预期、VFLkGOCO-RA Ayka 七层鞋架 90 马纳特组装、EE5YZq0-ZAE 德语厨房小工具-芒果切片器焊接粗糙吐槽为主、TnvXELThO4w 英语 Katie 迷彩帐篷-无拉链单门/冷凝水严重/仅睡垫同宽）
- 仅翻译：2 个（-W7c4JkSA7k Dope As Yola 420 商品、TJTY_W5mtUQ 克罗地亚语秋装 haul）
- 剔除噪声：1 个 → exclude:true
  - LROBGBZXj5s：英语「TEMU SOLO LEVELING」吐槽山寨动画视频，Temu 为「山寨」俚语，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 69 个视频（新增/更新 8）
- push 后校验：今日 5 条 AI 总结全部在页面；近期 14 个 AI 视频无降级；22 个噪声 videoId（21 历史 + 今日 1）零回归；页面 ai 共 51 条
- 流程稳定，无新踩坑

## 2026-10-09 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit bd5dc32）
- 抓取：8 个视频，7 个带字幕（TJTY_W5mtUQ 克罗地亚语秋装 haul TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（EE5YZq0-ZAE 德语厨房小工具-连续第二天-芒果切片器焊接粗糙+玉米热狗机、vv6dyLyTUiA 日语 Shorts Temu 批量买 20 根 USB 优盘实测无虚标+蓝牙标签打印机、TnvXELThO4w Katie 迷彩帐篷-连续第二天-字幕这次被自动译成阿语-无拉链单门/冷凝水/仅睡垫同宽、cRxxajisgL4 Tibo InShape 法语走步机 150 欧 9/10 高分、GUFuzSDn9TQ Sturmwaffel Shorts 芒果切片器负 5 分 8.28 欧）
- 仅翻译：1 个（TJTY_W5mtUQ 克罗地亚语秋装 haul）
- 剔除噪声：2 个 → exclude:true
  - LROBGBZXj5s：英语「TEMU SOLO LEVELING」山寨动画吐槽（连续第二天）
  - Ii9LrghHMSM：印尼语时政直播（Prabowo 会见 Jokowi），「temu」是印尼语「会面」词义巧合
- 合并：update_youtube.py 成功，页面 67 个视频（新增/更新 6）
- push：commit（0ec2fa0）后 pull --rebase 与远端 af4175a（Actions 07:19 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 2ce0ca1 + push）一次成功
- push 后校验：今日 5 条 AI 全在页面；噪声 23 个 videoId（22 历史+今日 2，去重后）零回归；发现 6kyO0jtZWi8（意语加拉斯科案）AI 总结被降级为 description（fetchedAt 10-04，历史遗留）→ 从旧 commit b8d125f 提取对象回补，修复 commit bd5dc32 推送成功
- 页面最终：67 个视频，summarySource=ai 共 50 条
- 踩坑记录：index.html 中视频数组变量名是 YOUTUBE_DATA（不是 videos），校验脚本需先定位变量名再花括号配对提取

## 2026-10-10 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 0658d73）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个（DJUcmfE4qrs Sturmwaffel 面包切割板 13.81 欧-切面不直 3/5 分、cRxxajisgL4 Tibo InShape 走步机 150 欧 9/10-连续第二天、ZSAZCjdq5l0 阿语 Ayka 14 家庭 Vlog-Temu 开箱+便宜窗帘+回应恶评、jI1aBtRSpSQ 主播 Mega 试穿 Temu 服装-裙子勒肋骨娱乐向无结论、6mlYu40r9_0 Sturmwaffel 热狗机 37.6 欧-签太短面衣少 5/10、FoWeKBwtNzE Temu 买 Switch 2 多账号被砍单-港版无封条疑二手）
- 剔除噪声：2 个 → exclude:true
  - Ii9LrghHMSM：印尼语时政直播（Prabowo/Jokowi），「temu」=印尼语「会面」（连续第二天）
  - S6eD8KhE89w：「TEMU MK」街头篮球 1v1，Temu=「山寨」俚语玩梗，与购物无关
- 合并：update_youtube.py 成功，页面 69 个视频（新增/更新 6）
- push：commit（6e18179）后 pull --rebase 与远端 d197ffc（Actions 06:54 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit f7e351a + push）一次成功
- push 后校验：今日 6 条 AI 全在页面；24 个噪声 videoId 零回归；发现 _xmQWD8CD98（Temu 翻车合集 P1）被云端降级为 description → 从昨日 commit bd5dc32 提取对象回补（fc725e7/96d04fe 等旧提交也已降级或 absent，bd5dc32 是最近的好版本），修复 commit 0658d73 推送成功
- 页面最终：69 个视频，summarySource=ai 共 52 条
- 无新踩坑，流程稳定

## 2026-10-11 20:30
- 状态：成功（[OK]，push 三次成功，最终 commit 46676fc）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：8 个（首次全部带字幕、零噪声的一天：6mlYu40r9_0 Sturmwaffel 玉米热狗机 37.6 欧 5/10-连续第二天上榜、zOyxpgVVerk Sturmwaffel 3D 打印垃圾袋提手 2.12 欧 10/10-热评指手部不便者实用、JKmDb-0iras NerdECrafter Temu 山寨万圣节 Needoh 礼盒对比官方版-字幕被自动译成阿语、A2CWtlDUQ7A Sturmwaffel 多功能咖啡杯垫 1.29 欧 1/10、hi361S3cHOI Denki 科技小玩意开箱-火车汽笛/电动行李箱/Fingerbot-字幕译成阿语、h_7MbIGnayk 阿塞拜疆家庭频道 Temu 服饰开箱、jiOqAB7HltM 日本主播怜 Temu 赞助 Fortnite 伤害×10 日元购物企划、q7oRfSaL6f4 罗语 ChatGPT 代选 Temu 商品开箱）
- 剔除噪声：0 个（8 条全是真实 Temu 内容，首次出现）
- 合并：update_youtube.py 成功，页面 71 个视频（新增/更新 8）
- push：commit（ac548d1）后 pull --rebase 因 .workbuddy/memory 与 reports/ 未提交改动报「unstaged changes」→ 用 git stash -u 后 rebase，与远端 7cd39f4（Actions 07:00 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 004d400 + push）一次成功，stash pop 恢复本地文件
- push 后校验：今日 8 条 AI 全在页面；24 个噪声 videoId 零回归；发现 cRxxajisgL4（Tibo 走步机，10-09/10-10 两日上榜）与 FoWeKBwtNzE（Temu 买 Switch 2，昨日）被云端降级为 description → 从昨日好版本 0658d73 提取对象回补（只覆盖 title/aiSummary/summarySource/topComments，保留当前元数据），修复 commit 46676fc 推送成功
- 页面最终：71 个视频，summarySource=ai 共 54 条
- 新经验：rebase 前如有 memory/reports 等本地未提交改动，git stash -u 即可（push 后 stash pop 恢复）；云端降级回补时若当前页面仍有该视频，只覆盖 AI 四字段、不整体替换对象更安全

## 2026-10-12 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 194e6ad）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：8 个（bGeMBdiUXqw 日语おーがすと SHEIN vs Temu 3000 日元穿搭对决-结论 SHEIN 更时髦、opOBQR49Z2U Ina Yu Temu 中国站 3600 元 PS5-最大问题是锁区需自己破解、cZUi-c2duVI Sturmwaffel Temu 新上线食品-波兰版 Milka 棉花糖棒 6.23 欧价格离谱、zOyxpgVVerk 垃圾袋提手 10/10-连续第二天、hgXygJ4E6kY 最烂弹射开瓶器 1.52 欧已下架、hi361S3cHOI Denki-连续第二天-Fingerbot/电动行李箱/火车汽笛、x_AT0ctikNI 阿尔巴尼亚语万圣节带货码 kev5423、3NYuzjq47qI 蜘蛛侠腕式发射器-儿童尺寸）
- 剔除噪声：0 个（8 条全是真实 Temu 内容，第二天连续零噪声）
- 合并：update_youtube.py 成功，页面 70 个视频（新增/更新 8）
- 事故与修复（新坑）：rebase 前 git stash -u 把刚 update 过的 index.html 一起 stash 掉了 → commit 报 nothing to commit，随后 fast-forward pull 把云端 Actions 版本（8 条全 description、缺 3NYuzjq47qI）检出覆盖工作区 → 用 /tmp 备份（update 后版本）恢复 index.html + 从 stash（含 ^3 untracked 树）checkout 回 memory/reports 文件 + 重新 commit（7b8c539）push 一次成功
- 新经验：stash 前必须先 commit index.html；正确顺序 = 先 commit 本次改动 → 再 stash 无关文件 → pull --rebase；恢复 stash 用 git checkout stash@{0} -- 与 stash@{0}^3 --（untracked），不要盲目 stash pop
- push 后校验发现云端降级 3 条昨日 AI 总结（jiOqAB7HltM/h_7MbIGnayk/q7oRfSaL6f4）→ 从 46676fc 提取对象只覆盖 title/aiSummary/summarySource/topComments 四字段回补，修复 commit 194e6ad 推送成功
- 页面最终：70 个视频，summarySource=ai 共 55 条；今日 8 条 + 回补 3 条全在页面；24 个噪声 videoId 零回归；YOUTUBE_DATA JSON 整体校验通过
- 附注：本次 commit 顺带把 stash 恢复出的 reports/2026-10-11、2026-10-12 每日摘要提交进了仓库（无害）

## 2026-10-13 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 85bc75b）
- 抓取：8 个视频，7 个带字幕（bGeMBdiUXqw 日语 SHEIN vs Temu 短视频 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（GgoSemqgyns More WillNE「奢侈品」实测-Van Cleef 手链平替/镀金扑克/狮子雕像-字幕被自动译成孟加拉语、CPFa2_oa-Ls Mohi Toys 德语 Amazon vs Temu 玩具对比-本期 Temu 大胜、opOBQR49Z2U Ina Yu 国行 PS5 锁区破解-连续第二天-字幕被自动译成阿语、IzsGMxNIdac Chris Slix 宾利套件被骗-后部尺寸不对需切割原车、_5STtQUHvC8 捷克语 3000 克朗钓鱼装备实测-人生第一条鱼）
- 仅翻译：1 个（bGeMBdiUXqw 无字幕，只译标题和热评，summary 未动）
- 剔除噪声：2 个 → exclude:true
  - lik2iCqzVjs：阿语「新婚夜提离婚」道德故事，temu 仅 hashtag
  - WbdR48UQB7o：印尼语爪哇婚礼视频，「temu manten」=爪哇传统「会亲」仪式，词义巧合
- 合并：update_youtube.py 成功，页面 72 个视频（新增/更新 6）
- push：先 commit（46278e4）再 stash -u 再 pull --rebase 与远端 f9edff3（Actions 07:36 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit 2142f2e + push）一次成功
- push 后校验发现 bGeMBdiUXqw 被本地 update_youtube 合并降级回 description（昨日是 ai）——注意：降级这次是本地 update 脚本造成的，不是云端 Actions；从 194e6ad 提取对象只覆盖 title/aiSummary/summarySource/topComments 回补，修复 commit 85bc75b 推送成功
- 页面最终：72 个视频，summarySource=ai 共 55 条；今日 5 条新 AI + bGeMBdiUXqw 回补全在页面；24 个噪声 videoId（22 历史 + 今日 2）零回归
- 无其他新踩坑，流程稳定

## 2026-10-14 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit aa9a701）
- 抓取：首次因代理 503 搜索失败（[SKIP]/[FAIL]），立即重试一次成功；8 个视频全部带字幕，耗时约 1 分钟
- AI 总结：6 个（GgoSemqgyns More WillNE 奢侈品实测-连续第二天-字幕自动译成孟加拉语、IzsGMxNIdac Chris Slix Temu 汽车配件被骗-连续第二天-宾利后部尺寸不对、xsIyvLk_ZAE Joe Bart 直播录像-已如实注明主体是 reacts、_5STtQUHvC8 捷克语钓鱼装备-连续第二天-人生第一条鱼、dV0UAd6kHy4 TikTok Shop vs Temu 对决-More 团队、faF5S0e5NGQ Joe Bart Shorts 观众投票买 Temu）
- 剔除噪声：2 个 → exclude:true
  - lik2iCqzVjs：阿语「新婚夜提离婚」道德故事（连续第二天），temu 仅 hashtag
  - yVq9ppQeGD8：Steak & Cruz 反应 Zack D Films 山寨版，From Temu=山寨俚语玩梗
- 合并：update_youtube.py 成功，页面 69 个视频（新增/更新 6）
- push：先 commit（697e9d5）再 stash -u 再 pull --rebase 与远端 133e351（Actions 06:00 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit c936727 + push）一次成功
- push 后校验发现云端把昨日噪声 WbdR48UQB7o（爪哇婚礼 temu manten）重新加回页面（历史噪声 re-add 第二例）→ 从页面删除，修复 commit aa9a701 推送成功（中途一次 SSL 闪断，重试即成）
- 页面最终：68 个视频，summarySource=ai 共 51 条；今日 6 条 AI 全在页面；26 个噪声 videoId（24 历史 + 今日 2）零回归
- 无新踩坑，流程稳定

## 2026-10-15 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 2c8656d）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个（dV0UAd6kHy4 More 团队 TikTok Shop vs Temu 对决续集-连庄第三天-字幕自动译成孟加拉语、A6FWUflgpdE Klengan 德语揭秘 Temu 脏广告套路-假网红/46 万包裹每日/无安全检测、57S_cfkCTT0 阿语 Sara 服装 haul-涤纶裙偏宽太透、oPVB9BER2QY 伊拉克家庭免费码开箱-码 KNB953、eZuRQsuBkWw Ginger Fisherman 全套 Temu 装备钓到巨物-字幕自动译成阿语、xX4tPEUwbNU 阿塞拜疆 Tacir 接发+服饰开箱-无热评、fPCfzDSPoXc Sturmwaffel 棉花糖鸡块 3.31 欧-纯糖炸弹灾难级差评）
- 剔除噪声：1 个 → exclude:true
  - o3oHsJZFnb8：WSJ「Temu Range Rover」讲中国车 Jaecoo 7 在英国热卖，Temu 仅是「山寨」俚语昵称，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 67 个视频（新增/更新 7）
- push：先 commit（53c3629）再 stash -u 再 pull --rebase 与远端 f6b9fbb（Actions 05:46 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit 2c8656d + push）一次成功
- push 后校验：今日 7 条 AI 全在页面；28 个噪声 videoId（27 历史 + 今日 1）零回归；页面 67 视频 / ai 共 52 条
- 流程稳定，无新踩坑

## 2026-10-16 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit e59be4d）
- 抓取：8 个视频，6 个带字幕（rmyhhT5GSMI Minecraft、6qsJn4A73YA 格鲁吉亚语均 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：3 个（oPVB9BER2QY 伊拉克家庭免费码开箱-连续第二天-码 KNP953、A6FWUflgpdE Klengan 脏广告揭秘-连续第二天-46 万包裹每日/AI 假网红/无安全检测、4LnAHQxtELA 西语 Islas Plus Temu 烧烤实测-便携烤架和清洁刷好评愿回购）
- 仅翻译：1 个（6qsJn4A73YA 格鲁吉亚语互送 TEMU 露营装备挑战-无字幕只译标题热评）
- 剔除噪声：4 个（单日最多）→ exclude:true
  - o3oHsJZFnb8：WSJ「Temu Range Rover」Jaecoo 7 中国车报道（连续第二天），Temu=山寨俚语
  - X8wW0TwuZ_c：摩洛哥方言屋顶晾晒衣物宗教故事，temu 仅 hashtag
  - WFoRLY_EngU：僧伽罗语斯里兰卡时政评论节目（Anojan 死刑案），Temu Version=山寨玩梗
  - rmyhhT5GSMI：Minecraft 模组武器 Temu 版 vs 原版对比，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 57 个视频（新增/更新 5）
- push：commit（1a99f99）→ stash -u → pull --rebase 与远端 3632e51（Actions 05:43 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit e59be4d + push）一次成功
- push 后校验：今日 3 条 AI 全在页面；近期 24 个 AI 视频无降级；29 个噪声 videoId（26 历史 + 今日 3，去重后）零回归；页面 57 视频 / ai 共 44 条
- 流程稳定，无新踩坑

## 2026-10-17 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 1a86187）
- 抓取：8 个视频，5 个带字幕（6qsJn4A73YA 格鲁吉亚语、ticrQ47fAdM 阿塞拜疆语、7U1nmNeoNKw 意大利语均无字幕降级描述摘录），耗时约 9 分钟
- AI 总结：4 个（4LnAHQxtELA 西语 Islas Plus Temu 烧烤实测-连续第二天-清洁刷愿回购、JOWnxKalOWM 俄语家庭 Vlog+Temu 开箱修复-已如实注明主体为家庭日常、2DMp5MkQZUg 罗语 100 件婴儿用品实测-马桶高尔夫 9.5 分、v5gcbaoRVQw 摩洛哥带货码 ali753212 Shorts-唇膜见效/蓝牙耳机正常）
- 仅翻译：3 个（6qsJn4A73YA 格鲁吉亚语互送露营装备-连续第二天、ticrQ47fAdM Ayka 400 马纳特送婆婆包裹、7U1nmNeoNKw Blur 直播开箱）
- 剔除噪声：1 个 → exclude:true
  - OD6RldzjTHw：Wackawackamunv2 反应山寨动画频道 Kcraft 3D，Temu=山寨俚语，与购物无关
- 合并：update_youtube.py 成功，页面 60 个视频（新增/更新 7）
- push：commit（11029a9）→ stash -u → pull --rebase 与远端 17dc85d（Actions 05:28 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit 1a86187 + push）一次成功
- push 后校验：今日 4 条 AI 全在页面；近期 60+ 个历史 AI 视频仍在页者无降级；30 个噪声 videoId（29 历史 + 今日 1）零回归；页面 60 视频 / ai 共 47 条
- 流程稳定，无新踩坑

## 2026-10-19 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 9aefdd1）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：8 个（GJVYoxHhOHE Beluga 充电器搞笑短剧-已注明非真实测评、L63K-21a3Ek 旁遮普语厨房用品带货码 KEU7399、tBk7uvx6VqM REPerformance 修 Chris Slix 的 Temu 迈凯伦-减振器漏油/转向泵烧毁-字幕自动译成阿语、se55EyGL1RI 西语送货员带货短剧码 caretillo、FhtCyY65WFQ 哥伦比亚时评 Arturo Calle 因 Temu/Shein 裁员 2000 人-「总统阿韦拉多」疑为虚构角色已注明、nmncbhNoHiU 乌克兰科技周报-Temu/AliExpress 20% 增值税最早 2027-07-01 生效、nFGFeGgRf9k 阿语 600 马纳特服饰开箱、GI6DaGFyGQQ 捷克语 Temu 山寨签名球 450 克朗-售价低于生产成本）
- 剔除噪声：0 个（8 条全是真实 Temu 内容）
- 合并：update_youtube.py 成功，页面 63 个视频（新增/更新 8）
- push：commit（39dc6f2）→ stash -u → pull --rebase 与远端 1f5d28f（Actions 05:57 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash pop + 重新 commit 9aefdd1 + push）一次成功
- push 后校验：今日 8 条 AI 全在页面；噪声 32 个 videoId 零回归；页面 63 视频 / ai 共 52 条
- 流程稳定，无新踩坑

## 2026-10-20 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 343b98e）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个（nFGFeGgRf9k 阿语 600 马纳特服饰开箱-尺码教训+IG 求链接、IsIprdcFgno 零元码 kop8458 捏捏乐开箱、qgL0DgCvWqo 西语 1 美元翻新 PS5/Xbox-无封条但真机+非广告声明、VtWet3AW5qw 51 美元车载 CarPlay 装 99 款雪佛兰-结论留着、bNgK43Js1Pk 德语反应 Temu 内幕揭秘视频-AI 假网红/无仓库中间商、ds_KcSrk3Eg 法语捏捏乐-字幕显示实购于 Smyths Toys 与标题 Temu 不符已注明）
- 剔除噪声：2 个 → exclude:true
  - bCdGuZ1Yg1U：名人八卦播客（梅根哈里/维密大秀），Temu Royal Tour=山寨俚语玩梗
  - TObkaHTwP3c：波兰语德餐排名视频，temu 是波兰语词形巧合
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 6）
- push：commit（f998d7f）→ stash -u → pull --rebase 与远端 c9fb16a（Actions 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash 文件 checkout 回工作区 + 重新 commit 343b98e + push）一次成功；本次 stash 恢复的 memory/reports 文件被顺带 commit 进仓库（同 10-12 情况，无害）
- push 后校验：今日 6 条 AI 全在页面；近期 48 个历史 AI 视频无降级；34 个噪声 videoId（32 历史 + 今日 2）零回归；页面 68 视频 / ai 共 56 条
- 流程稳定，无新踩坑

## 2026-10-21 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 1b2bf41）
- 抓取：8 个视频，6 个带字幕（bZQbYZzC_FE 捏捏乐 Shorts TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：2 个（Qt33Qy5_-rM Ginge+ Temu 零食实测-字幕自动译成孟加拉语-仿 Menuards 软糖酸牙/纯糖棉花糖被批/Divine 巧克力最受期待-结论大多名不副实；VtWet3AW5qw You Betcha 51 美元 CarPlay 装 99 款雪佛兰-字幕自动译成阿语-连续第二天上榜-点烟器取电蓝牙即用/可投屏看 YouTube/偶尔需拔插重连-结论保留）
- 剔除噪声：6 个（单日第二多）→ exclude:true
  - 3b_kymZp-Oc：摩洛哥方言蛋糕烘焙视频，temu 仅 hashtag
  - CW-c3A57niI：西语 Free Fire 直播录像，标题 de Temu=山寨俚语
  - TObkaHTwP3c：波兰语德餐排名视频，temu=波兰语「之前」词形巧合（连续第二天）
  - bCdGuZ1Yg1U：名人八卦播客，Temu Royal Tour=山寨玩梗（连续第二天）
  - g2357DlxMqg：Link Reacts「Temu Royals」反应视频，同玩梗
  - bZQbYZzC_FE：捏捏乐 Shorts，热评证实内容盗用自 Joyfultingles 且并非购自 Temu，虚假引流搬运号（首次以此理由剔除）
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 2）
- push：commit（a1e9777）→ stash -u → pull --rebase 与远端 e7d27fb（Actions 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + checkout stash 文件回工作区 + 重新 commit 1b2bf41 + push）一次成功；本次恢复 stash 后先 unstage memory 文件再 push，避免顺带入库
- push 后校验：今日 2 条 AI 全在页面；近期 37 个 AI 视频无降级；35 个噪声 videoId 零回归；页面 68 视频 / ai 共 52 条
- 流程稳定，无新踩坑

## 2026-10-24 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit ca29dde）
- 抓取：8 个视频，7 个带字幕（sP9jVTMWAUg 捏捏乐 Shorts TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：6 个（iVRwS29seKA 西语母女开学用品带货码 kjb6985-连续第二天、Q8ghWQtRjS8 阿塞拜疆 150 马纳特开箱-连续第二天-吐槽实物比图片小、4QA_tdL6zyw El Muñe 露营装备-连续第二天、h07kcjuS9tU Brillager 万圣节三套 Cosplay-连续第二天、59VS29m8GqM 英语 17 美元独腿折叠椅-首次试坐当场断裂、riM4iHIvjHo 匈牙利物流纪录片-Temu/AliExpress 包裹从中国到布达佩斯全链路+假货销毁+碳排放）
- 仅翻译：1 个（sP9jVTMWAUg 捏捏乐 haul 码 khr2933）
- 剔除噪声：1 个 → exclude:true
  - np2hXcqW1iU：西语 2.7 小时 Free Fire 直播录像，「CUÑADO YT de TEMU」=山寨俚语，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 7）
- push：commit（aa0e692）→ stash -u → pull --rebase 与远端 bfb1f35（Actions 05:38 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + checkout stash 及 stash^3 文件 + 先 unstage 再 commit afa12ad + push）一次成功
- push 后校验发现 4QA_tdL6zyw 被本地 update_youtube 降级（aiSummary 是新文本但 summarySource 变回 transcript，同 10-13 已知本地脚本坑）→ 花括号定位单对象替换 summarySource 为 ai，修复 commit ca29dde 推送成功
- 页面最终：68 个视频，summarySource=ai 共 47 条；今日 6 条 AI 全在页面；40 个噪声 videoId（39 历史 + 今日 1）零回归
- 流程稳定；stash 恢复顺序（先 checkout 后 unstage）按既有经验执行，本次未把 memory 文件带入 commit

## 2026-10-23 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 3502b7a）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个（RUceq57Cf-M 阿根廷 Ale Wang 试吃约 20 件 Temu 食品-鸡肉芝士零食 10 分/风干牛肉 8 分量少、iVRwS29seKA 西语母女开学用品带货码 kjb6985、eVl0ebCfhu4 Sturmwaffel 德语 Temu 零食实测-近一半商品已过期摆「墓地」/肝肠味棉花糖 5 分、Q8ghWQtRjS8 阿塞拜疆 150 马纳特开箱-部分与图片不符、mBSg_NUA8Dg 哥伦比亚 Semana 新闻-Shein/Temu/AliExpress 竞争或致 2000 岗位流失/桑坦德 16 家公司倒闭、4QA_tdL6zyw El Muñe 露营装备实测-防潮垫薄但隔热/头盔颜色翻车、h07kcjuS9tU 阿根廷 Brillager 万圣节三套 Cosplay-芭比/绫乃/初音未来）
- 剔除噪声：1 个 → exclude:true
  - u8ENGfm3LzA：西语 4.4 小时 Free Fire 直播录像，「CUÑADO YT de TEMU」=山寨俚语，与 Temu 购物无关
- 合并：update_youtube.py 成功，页面 66 个视频（新增/更新 7）
- push：commit（fb2643d）→ stash -u → pull --rebase 与远端 a82c11b（Actions 05:54 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + 重新 commit 67e6d1e + push）一次成功；本次 stash 恢复时两个 automation memory 文件又被顺带 commit 入库（git checkout stash -- 会直接进暂存区，老坑重犯，无害但下次注意先恢复后 unstage）
- push 后校验：今日 7 条 AI 全在页面；发现云端把 10-21 剔除的噪声 bZQbYZzC_FE（盗用捏捏乐搬运号）重新加回页面 → 从 YOUTUBE_DATA 删除，修复 commit 3502b7a 推送成功
- 页面最终：65 个视频，summarySource=ai 共 47 条；36 个噪声 videoId（35 历史 + 今日 1）零回归
- 校验踩坑：YOUTUBE_DATA 是对象 {"videos":[...]} 不是数组，花括号配对后要取 ['videos']
- 流程稳定

## 2026-10-26 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 16468ee）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：8 个零噪声日（Wui4aQYB1Xk Serena 又买一星差评-鹌鹑蛋头盔测试+已怀孕、lUDQWdsTBOk Jesse 7 天实测 Temu 兴奋剂补剂+药检、npMP1xCV9wE RoMax 粉丝替花 5000 比索、7fZFxLFRYR8 阿塞拜疆 Ayka 新年装饰提前订、_pVbrnsfGI0 哈萨克语免费码开箱（字幕转写质量差已注明）、PhZda1WfFzg 翻车合集 P2-连续第二天、FC3IsMlT9Ok Badbishlily 万圣节怪装（第 1000 支视频）、QhlmdjW0YBs 西语零元购码 kge3432）
- 剔除噪声：0 个
- 合并：update_youtube.py 成功，页面 75 个视频（新增/更新 8）
- push：commit（9849a79）→ stash -u → pull --rebase 与远端 4ec260f（Actions 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash 及 stash^3 文件 checkout 回 + unstage）重新 commit 16468ee push 一次成功
- push 后校验：今日 8 条 AI 全在页面；41 个历史噪声 videoId 零回归；近期 21 个 AI 视频无降级；页面 75 视频 / ai 共 50 条
- 流程稳定，无新踩坑

## 2026-10-27 20:30
- 状态：**抓取失败（[FAIL]），未执行任何后续步骤，未 push**（按预案第 5 条）
- 抓取：连续 3 次尝试（含等待 60s 后重试）全部失败，YouTube 搜索 API 两次排序均 `<urlopen error timed out>`
- 根因：本机代理 MacPacketTunnel 在 127.0.0.1:1082 监听但上游隧道死亡——googleapis.com / youtube.com / github.com 全部超时或 SSL_ERROR_SYSCALL，国内直连（baidu 200）正常；属代理软件故障，非脚本/配额问题
- 影响：今晚无新抓取数据、无 AI 总结、未合并、未 push；inbox/youtube-2026-10-27.json 是今晨 08:35 运行产出（commit 849628d 已推送），本地与远端 main 0/0 无差异，页面数据停留在今晨版本
- 恢复条件：代理/VPN 恢复后，下次运行会正常抓取并做 48 小时窗口补抓，无需人工补数据
- 提示：若用户看到本报告，可检查 MacPacketTunnel（或所用代理软件）节点是否掉线


- 状态：成功（[OK]，push 两次成功，最终 commit 756f820）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个（riM4iHIvjHo 匈牙利物流纪录片-连续第二天、TvHokJqgyYY 西语厨具带货-热评含 PFAS 涂层安全科普、PhZda1WfFzg 英语翻车合集 P2、JtFPBKVUkcE 阿语零欧码开箱、xzkmoXz_sME 西语万圣节 haul 码 AGJ3273、Y1dHBnijPBM 阿塞拜疆语 50 马纳特庭院鱼池实测-与帮工妻子互怼喜剧）
- 剔除噪声：2 个 → exclude:true
  - _9KGhrv7PjM：波兰 TVP3 燃气爆炸悲剧新闻，「12 LAT TEMU」=波兰语「12 年前」，词形巧合
  - uqSZmqSTCRI：西语农场小品（邻居偷土造园），「去 Temu 买地」仅玩梗笑点
- 合并：update_youtube.py 成功，页面 73 个视频（新增/更新 6）
- push：commit（8e4ac85）→ stash -u → pull --rebase 与远端 18d789d（Actions 05:52 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 恢复 update 后备份 + stash 及 stash^3 文件 checkout 回 + unstage）重新 commit 756f820 push 一次成功
- push 后校验：今日 6 条 AI 全在页面；近期 54 个历史 AI 视频无降级；42 个噪声 videoId（40 历史 + 今日 2）零回归；页面 73 视频 / ai 共 49 条
- 流程稳定，无新踩坑

## 2026-11-11 10:30
- 状态：成功但**中途发生基线回退事故，已修复**，最终 commit 27fb603，push 三次
- 抓取：首次 SSL 握手超时 [FAIL]，立即重试一次成功；8 个视频，5 个带字幕（gGfevbujppg/yFP9PjVXJjU/C9IcBKizPX4/Ez6ZoY6-LK4/sMk17KAYMfg），3 个无字幕降级
- AI 总结：5 个（ALECCHI 西语试吃 Temu 食品-秘鲁语磕巴转写、Clare Walch 英语 11 月大采购-40%折扣+试穿褒贬、El rey y la jefa 西语圣诞树翻车短剧-字幕被自动译成阿语-已注明非真实测评、Mama Bed 捷克语零元码 KFJ9757 圣诞好物-热评骂 scam、Noah Jansen 零元捏捏乐码 ALT617287）
- 仅翻译：2 个（j7Fahr218Zo 塞语 Temu 新用户礼+晒娃评论、jrSuWCXWOJ4 塞语咖啡机开箱）
- 剔除噪声：1 个 → exclude:true
  - Y2_HVDp6XU0：塞语「TEMU 选举投票穿搭」95 秒短视频，Temu=山寨俚语玩梗，无字幕无热评
- **重大事故**：本地仓库停留在 383f8e8（约 10-28），而远端被 Actions 每日刷新了 14 天（10-28~11-10 期间本地自动化未运行，automation memory 也中断）；稳妥法 reset --hard origin/main 后用**旧基线的备份**覆盖 index.html，把页面回退到 7 个视频、丢失远端 69 个视频数据，第一次 push（5c0ff29）推上去了
- 修复：git show 43fda53:index.html 恢复远端 69 视频基线 → 重跑 update_youtube.py（76 个视频）→ 从 756f820（10-28 最后 AI 版本）回补，仅 Le69FvqUNFk/PhZda1WfFzg 两条能回补（其余 69 个是云端期间新抓的，AI 总结本就不存在）→ commit 27fb603 push 成功
- 页面最终：76 个视频，summarySource=ai 共 7 条（今日 5 + 回补 2）；41 个噪声 videoId（40 历史 + 今日 1）零回归；云端期间 69 个视频全部无 AI 总结（14 天无本地运行的空窗，无法凭空补写，如实保留 description）
- 关键教训：**稳妥法的备份必须与远端基线同源**。reset --hard origin/main 之后绝不能用 reset 之前备份的 index.html 覆盖——正确顺序应是：先 commit 本地改动 → pull/rebase 冲突时 abort → reset --hard origin/main → 直接重跑 update_youtube.py 重放当日 inbox JSON（不需要备份文件）；update_youtube 是幂等合并，重放即可还原本地新增内容，远端新数据自动保留
- 经验：若本地仓库落后远端多天（memory 中断期），第一步应先 `git fetch && git rev-list --count HEAD..origin/main` 检查落后幅度，落后多时直接跳过「备份恢复」改用「远端为底+重放 inbox」

## 2026-11-11 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 8d1e65d，无冲突未触发稳妥法；pull --rebase 前先 fetch 确认 behind:0）
- 抓取：8 个视频，6 个带字幕（DnbPnXAGHW0 日语捏捏乐、jyoaICEL5LI 波黑语 haul 均 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：6 个（7k6-LXT8k8A 荷语超能力搞笑短剧-已注明非真实测评、ZGV6HPWKwfU Chris Slix 考虑卖掉 8 辆 Temu 改装车收藏-三家经销商估值/事故车先掉 20-30%、C4XD8wtei_8 乌克兰语 20 件厨房用品实测-开心果手指套 1 分/滤水嘴溢出、NKJxCikxZrI 格鲁吉亚语与 Nini 互拆包裹带货、CwSlZ4LM2NQ Anna Marisax 阿语赞助试穿-质量好于实体店、gGfevbujppg ALECCHI 试吃 Temu 食品-反应形式已注明，与今晨同一视频沿用更新）
- 仅翻译：1 个（jyoaICEL5LI 波黑语抱枕床品 haul，无字幕只译标题热评）
- 剔除噪声：1 个 → exclude:true
  - DnbPnXAGHW0：日语捏捏乐 Shorts（码 alc607836），56 赞热评证实是无授权搬运外国博主视频的引流号（同 bZQbYZzC_FE 先例）
- 合并：update_youtube.py 成功，页面 80 个视频（新增/更新 8）
- push 后校验：今日 6 条 AI 全在页面；42 个噪声 videoId（41 历史 + 今日 1）零回归；页面 ai 共 12 条
- 流程稳定，无新踩坑

## 2026-11-13 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 12afb10）
- 抓取：8 个视频，6 个带字幕（Cvt6X4z3YaU 法语 NoTranscriptFound、zYEiHL-CkiA 塞语 TranscriptsDisabled 均降级描述摘录），耗时约 5.5 分钟
- AI 总结：4 个（fmhus50RlSg 泰语营销策略师分析 Temu 在泰国失败原因-低价不等于值/Shopee+Lazada+TikTok Shop 占 92%/切换成本高、7Zf7gkUeKRQ 英语邪门 Temu 商品反应搞笑视频-字幕被自动译成阿语、9agAv51oIu8 Carly 开箱试穿-连续第二天- Hugo Boss 内裤 13.82 镑/改价退差找回 7.68 镑、pqnbzA6ZWK4 波兰 ArsMedia 战术夹克答疑-三件仅一件拉链坏仍推荐-含广告码）
- 仅翻译：1 个（zYEiHL-CkiA 塞语 Temu 新用户礼推广）
- 剔除噪声：3 个 → exclude:true
  - B7DG4r95oCk 与 p2H6zax07YQ：西语「BACKROOMS pero de TEMU/FAILROOMS」游戏实况（两个频道同款 Backrooms 山寨玩梗游戏）
  - Cvt6X4z3YaU：法语 2027 总统大选讽刺节目，「Casting Temu」=山寨玩梗
- 合并：update_youtube.py 成功，页面 72 个视频（远端基线重放后新增/更新 8）
- push：commit（f8a1ffb）→ stash -u → pull --rebase 与远端 9aa4901（Actions 07:45 UTC 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash 文件 checkout 回 + unstage memory/reports + 重新 commit 12afb10 + push）一次成功
- push 后校验：今日 4 条 AI 全在页面；页面 ai 共 18 条且均有 aiSummary；47 个噪声 videoId（44 历史 + 今日 3）零回归
- 流程稳定，无新踩坑

## 2026-11-14 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 4d91fbe）
- 抓取：8 个视频，7 个带字幕（zYEiHL-CkiA 塞语新用户礼码 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（fmhus50RlSg 泰语营销策略师分析 Temu 泰国失败-连续第二天-直连工厂模式/切换成本高/热评吐槽套路像骗局、9YhU6-z8ZdA TechSource 500 美元 Temu 全套游戏装备-惊喜多于翻车 1440p 能搭出来、AVjjUAlzew4 Greg Doucette 点评 Jesse 实测 Temu 健身补剂-大牌不上 Temu/L-肉碱口服差/GLP 须正规药房、pWenXZ58fJU 日语 Shorts 试吃 Temu 生鲜-扇贝鲔鱼超预期-热评指乐天同款店铺国内发货+商单质疑、431qmc2CHOQ 西语捏捏乐零元购开箱-面包香味等超预期-实为带货码）
- 仅翻译：1 个（zYEiHL-CkiA 塞语 Temu 新用户礼-连续第二天）
- 剔除噪声：2 个 → exclude:true
  - 9fDZN1D_c3U：「Temu Steph Curry」NBA 篮球视频（Jef 聊 Podziemski），Temu=山寨俚语玩梗
  - p2H6zax07YQ：西语 BACKROOMS FAILROOMS 游戏实况（连续第二天，昨日已剔除）
- 合并：update_youtube.py 成功，页面 74 个视频（远端基线重放后新增/更新 8）
- push：commit（8503401）→ stash -u → pull --rebase 与远端 b4d125e（Actions 07:31 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash checkout 回 + unstage + 重新 commit 4d91fbe + push）一次成功
- push 后校验：今日 5 条 AI 全在页面；49 个噪声 videoId（47 历史 + 今日 2）零回归；页面 ai 共 23 条且近期 AI 无降级
- 流程稳定，无新踩坑

## 2026-11-12 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 35083b7）
- 抓取：8 个视频，7 个带字幕（j7Fahr218Zo 塞语新用户礼码 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（7k6-LXT8k8A Temu 超级英雄荷语搞笑短剧-连续第二天-虚构创作已注明、C4XD8wtei_8 Неїжко 乌克兰语 20 件厨房用品-连续第三天-垃圾桶装废品形式、gGfevbujppg ALECCHI 试吃 Temu 食品-连续第三天-字幕被自动译成葡语、88rzfIfnljU 俄语夫妇服饰内衣试穿-开衫袖子偏紧/睡衣缝线粗糙、9agAv51oIu8 Carly 英语 designer dupes haul-好评居多）
- 仅翻译：1 个（j7Fahr218Zo 塞语 Temu 新用户礼码 dzg3262 推广短视频）
- 剔除噪声：2 个 → exclude:true
  - 2BJC49DuZx8：波兰语政论节目（TV Republika 失去牌照），「1,5 temu」=波兰语「1.5 年前」，词形巧合
  - umNjifGtzNw：波兰语名人假新闻（Karol Strasburger「悲惨结局」），「3 minuty temu」=「3 分钟前」，热评均在骂谣言
- 合并：update_youtube.py 成功，页面 80 个视频（新增/更新 8）
- push：commit（069ca03）→ stash -u → pull --rebase 与远端 ec60c82（Actions 08:08 UTC 刷新）冲突 → abort 后稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash 文件 checkout 回 + unstage + 重新 commit 1e8a054 + push）一次成功
- push 后校验发现两处云端回归：PhZda1WfFzg（10-26 翻车合集 P2）AI 总结被降级 description、昨日噪声 DnbPnXAGHW0（捏捏乐搬运号）被加回 → 从 756f820 提取 PhZda1WfFzg 的 AI 四字段回补 + 删除噪声，修复 commit 35083b7 推送成功
- 页面最终：78 个视频，summarySource=ai 共 16 条；今日 5 条 AI + 回补 1 条全在页面；43 个噪声 videoId（41 历史 + 今日 2）零回归
- 流程稳定，无新踩坑

## 2026-11-15 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 977e657）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：5 个（9YhU6-z8ZdA TechSource 游戏装备-连续第二天-沿用昨日总结、AVjjUAlzew4 Greg Doucette 补剂点评-连续第二天-沿用、431qmc2CHOQ 西语捏捏乐零元购-连续第二天-沿用、mwqof57ztNA Ale Wang 试吃 Temu 食品续集-Kinno 因被骂缺席-Lonely God 米圈好评/鸭爪差评/蜡笔小新饼干最爱-字幕自动译成阿语、Z2Dg6fIMOvE 296 美元充气狩猎小屋-容 4 人/修补包补玩具枪弹洞/计划夜宿猎鸭-字幕自动译成阿语）
- 剔除噪声：3 个 → exclude:true
  - 9fDZN1D_c3U：「Temu Steph Curry」NBA 视频（连续第二天，昨日已剔除）
  - YdU5oGKMiSQ：哥伦比亚「Temu 白宫」政治讽刺（阿韦拉多假白宫+空壳公司捐款洗钱指控），Temu=山寨俚语
  - DtZoqHfKSTw：法语「TEMU 版 Zack D Films」反应视频，山寨玩梗（同 U59LwDHDB-E/XEOORQGckI4 先例）
- 合并：首次 update 后 commit b42c28a → stash -u → pull --rebase 与远端 e7d71cc（Actions 07:44 UTC）冲突 → 稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash 文件 checkout 回 + reset + 只 add index.html）重新 commit 977e657 push 一次成功
- 注意：本次 stash 命令里的 `git rebase --abort` 在复合命令中先于 reset 执行导致一次 exit 128 噪声报错，实际 rebase 已被上一条命令中止，状态检查后正常走稳妥法
- push 后校验：今日 5 条 AI 全在页面；48 个噪声 videoId 零回归；页面 70 视频 / ai 共 26 条
- 流程稳定，无新踩坑

## 2026-11-16 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit d98ef38）- 抓取：8 个视频，6 个带字幕（ZUCqdsDctDM 波黑语 Emina、A4urcAcU1k0 捏捏乐 Shorts 均 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个（mwqof57ztNA Ale Wang 试吃 Temu 食品续集-连续第二天-Kinno 被骂缺席+Lonely God 脆圈好评+热评喊 Fricho 回归、tc20gttQwMM 阿根廷理发师 Temu 搭理发店-咖啡机好评+Temu 刚登陆阿根廷+赞助送测、o6XxmL4LW1I 墨西哥博主 3500 比索买全部山寨手机对比原机-OPPO 复刻版差 33 倍价+迷你 iPhone 实为电子宠物机、Z2Dg6fIMOvE Rip 'n Stik 296 美元充气狩猎小屋-连续第二天-朝新帐篷开枪打洞+屋顶渗漏+热评批枪械安全、fT5wjAMTOqY 格鲁吉亚 NanoNeko 600 拉里捏捏乐 Temu vs TopToys 对决-Temu 小鸡款化工味差评）
- 仅翻译：1 个（ZUCqdsDctDM 波黑语 Emina 家居惊喜开箱，无字幕只译标题热评，热评有观众不信 Temu 只信实体店）
- 剔除噪声：2 个 → exclude:true
  - BUmviu82gT4：西语工地喜剧短剧，工人被黑色防水涂料粘住变「Temu 版毒液」，山寨玩梗
  - A4urcAcU1k0：捏捏乐 ASMR 引流号（brieffnews 频道名与内容不符），带 40% off 推广码，热评指货购自 Five Below 并骂 scammer（同 bZQbYZzC_FE/DnbPnXAGHW0 先例）
- 合并：update_youtube.py 成功，页面 71 个视频（新增/更新 7）
- push：commit（eb9785e）→ stash -u → pull --rebase 与远端 0cba275（Actions 07:50 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash checkout 回 + reset + 只 add index.html）重新 commit 2e808fe push 一次成功
- push 后校验发现云端把昨日噪声 DtZoqHfKSTw（法语 TEMU 版 Zack D Films 玩梗）重新加回 → JSON 删除后 commit d98ef38 推送成功
- 页面最终：70 个视频，summarySource=ai 共 29 条且均有 aiSummary；54 个噪声 videoId（52 历史 + 今日 2）零回归；今日 5 条 AI 全在页面
- 流程稳定，无新踩坑

## 2026-11-19 01:33
- 状态：成功（[OK]，push 一次成功，最终 commit 41a7c96，无冲突未触发稳妥法）
- 背景：本地基线停在 ee8e532（11-17），落后远端 2 个 commit（11-18 两天本地未运行，仅云端 Actions 跑）；本地 index.html 无未提交改动 → 采用简化流程：stash -u → 快进 pull → 重放 inbox → 只 add index.html → push → stash pop + reset
- 抓取：8 个视频，7 个带字幕（IhyJ1i439e4 波黑语 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：7 个（OCBh8kFHgz0 Chris Slix 再修 Temu 迈凯伦-连续沿用更新-装座椅/换电池/排查保险丝盒/IG 抽奖送车、FyX1F6v7DtA 在华博主 15 美元网购生鲜-已注明「中国 Temu」系戏称、uJmDb3p_0ss 西语实测 9.9 美元 iPhone 18 广告-平板运动相机真免单但须 1 美元买无人机激活、yz9JyXNgLuE 乌尔都语家庭 vlog-已注明主体为家庭日常、r6D_H5sKBXE 法语 MatiFamily 全家穿搭带货码 khk9692、pyOrPpz059U 西语 24 小时纯 Temu 露营-自动帐篷实测真弹开、KJuzbZLnuqE 泰卢固语零元购家居带货）
- 仅翻译：1 个（IhyJ1i439e4 波黑语靴子开箱，热评夸家庭温馨）
- 剔除噪声：0 个（8 条全是真实 Temu 内容）
- 合并：update_youtube.py 成功，页面 67 个视频（新增/更新 8）
- push 后校验：今日 7 条 AI 全在页面且 aiSummary 完好；52 个历史噪声 videoId 零回归；页面 ai 共 40 条（11-17 的 34 + 今日 7，其中 OCBh8kFHgz0 为沿用更新计 1 次，另约 1 条属 10 天滚动窗口自然淘汰）；ai 条目均有 aiSummary
- 流程稳定，无新踩坑

## 2026-11-17 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit ee8e532）
- 抓取：8 个视频，7 个带字幕（ZUCqdsDctDM 波黑语 Emina TranscriptsDisabled 降级描述摘录，连续第二天）；详情拉取有瞬时 [SKIP] 超时提示但不影响选片，耗时约 1 分钟
- AI 总结：7 个（zOFMV3nqHoI Mohi Toys 德语 Amazon vs Temu 捏捏乐盲测-Temu 更便宜倾向 Temu、o6XxmL4LW1I 山寨手机对比-连续第二天沿用更新、tc20gttQwMM 阿根廷理发师搭理发店-连续第二天-字幕自动译成阿语、OCBh8kFHgz0 Chris Slix 副频道再修 Temu 迈凯伦-装座椅/换电池/查保险丝盒/宣布 IG 抽奖送车、9_TlEZicWZw 捷克语最便宜遥控车合集-飞行车没遥控器只会转圈、c9JSKx9dBV0 西语夫妻零元码 kkr6388 短剧带货、yMC32-AU2Ns 英语试吃 Temu 评分最低食品-皮皮虾像虫子/迪拜巧克力味百事难喝）
- 仅翻译：1 个（ZUCqdsDctDM 波黑语家居开箱，热评多在批评其公开家庭生活）
- 剔除噪声：0 个（8 条全是真实 Temu 内容）
- 合并：update_youtube.py 成功，页面 69 个视频（新增/更新 8）
- push：commit（4138c1c）→ stash -u → pull --rebase 与远端 db2f790（Actions 08:58 UTC）冲突 → abort 后稳妥法（reset --hard origin/main + 重跑 update_youtube.py 重放 inbox + stash 文件 checkout 回 + reset + 只 add index.html）重新 commit ee8e532 push 一次成功
- push 后校验：今日 7 条 AI 全在页面；54 个历史噪声 videoId 零回归；页面 69 视频 / ai 共 34 条且均有 aiSummary
- 流程稳定，无新踩坑

## 2026-11-20 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 89930d0，无冲突未触发稳妥法）
- 背景与流程优化：今天 14:43 已有一轮完整运行并推送（55cac2f/66fb915），本次 20:30 定时档照常执行；本地落后远端 1 个 commit（e62ccea，Actions 16:18 数据刷新）且 index.html 干净 → 采用最简流程：**先处理 inbox JSON → reset --hard origin/main（安全，index 无未提交改动）→ update_youtube.py 重放 → 只 add index.html → commit + push**，全程无 rebase、无 stash、无冲突，比旧稳妥法更简
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1.5 分钟；48 小时窗口滚动，与 14:43 批次只有 3 个重合（4FwDjqpCurw/efveCLYLXZo/7JLhupTGtjY），5 个新面孔
- AI 总结：4 个（4FwDjqpCurw 在 Temu 买假金条-摆拍短剧-与 14:43 同视频沿用页面既有总结、efveCLYLXZo Jonas Winkler 专业级夹钳-沿用、7JLhupTGtjY 290 美元游戏本-沿用、BfOvtFlhoqI 新-Civilian Tactical 实测 Temu 翻转射击靶-.22 能翻边缘变形/9mm 一枪击碎-只能配小威力弹）
- 重复视频处理技巧：翻新抓取会覆盖 inbox，但同视频可直接从 index.html 的 YOUTUBE_DATA 提取既有 aiSummary/title/热评译文复用，不必重写
- 剔除噪声：4 个 → exclude:true
  - AnUSgbAwsE0：阿语宗教男子杀子犯罪故事，temu 仅 hashtag（14:43 已剔除，同 videoId 再次入选）
  - kxDNpIdvtWE：哥伦比亚 Levy Rincón 政治评论（号召 11-19 全国大罢工反税改），「Tigre de Temu」是总统绰号玩梗（14:43 已剔除）
  - -kBMSoCMfWQ：Baki 漫画 72 话解说，「El Dorian de Temu」=山寨俚语
  - 8h-k1uDk71k：Gmod SCP-173 Nextbot 躲猫猫游戏视频，「SCP-173 FROM TEMU」=山寨玩梗
- 合并：update_youtube.py 成功，页面 80 个视频（新增/更新 6）
- push 后校验：今日 4 条 AI 全在页面且均有 aiSummary；57 个噪声 videoId（55 历史/14:43 + 今日 2 新）零回归；近期 39 个 AI 视频无降级（11 个 10-13~10-16 的 AI 视频超出 10 天滚动窗口自然淘汰属正常）；页面 ai 共 53 条
- 流程稳定；经验补充：当晚定时档若 inbox 已被 14:43 处理过，重抓是正常行为（48h 窗口滚动出新视频），重放即可，不必视为重复触发跳过

## 2026-11-22 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit cf51ab1；本地落后远端 1 commit → stash 无关文件后 reset --hard origin/main 重放 inbox，全程无冲突）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个，其中 4 个新写 + 3 个复用昨日总结
  - 新写：hK1Su-IKAL4 FaZe Rug 只用 Temu 食材做海鲜大锅煮-字幕被译成孟加拉语-热评吐槽厨艺+怀念 Sherman、j_4qcYAOD4g Grind Hard Plumbing Co 升级 Temu 碎木机清山路-两倍价中国产机开箱好评-字幕被译成阿语、yPGXCGDXpwQ 波语虚构搞笑短剧 Temu 妈妈-已注明非真实购物测评、wa6S8xI_ONE 日语 1.2 万日元买 NEC 翻新笔记本-2015 年出厂 11 年机龄-热评指这类翻新机亚马逊也常见
  - 复用：axwpX_OTfzE James Charles 彩妆、Za-4PrX-8Ag 马拉雅拉姆语圣诞带货、cn984jlvDBw 僧伽罗语生日 haul（均为昨日同 videoId，直接从 YOUTUBE_DATA 提取四字段复用）
- 剔除噪声：1 个 → exclude:true
  - YurzaX1BCNo：西语政治时评节目「EL TEMU DEL AMOR PROGRE」评进步派约会 App，Temu=山寨比喻，与购物无关
- push 后校验：今日 7 条 AI 全在页面且均有 aiSummary；58 个噪声 videoId 零回归（ZUCqdsDctDM 为校验名单误收录，实为 11-16 保留的合法视频）；页面 68 视频 / ai 共 51 条
- 流程稳定，无新踩坑

## 2026-11-24 02:00
- 状态：成功（[OK]，push 两次成功，最终 commit dc33a20；本地落后远端 2 commit → commit → stash -u → pull --rebase 冲突 → abort → reset --hard origin/main 重放 inbox → 只 add index.html → push）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个，其中 1 个复用 + 5 个新写
  - 复用：hK1Su-IKAL4 FaZe Rug 海鲜大锅煮（11-22 同视频，从 YOUTUBE_DATA 提取 aiSummary/title 复用，热评为新一轮已重新翻译，头评是请求做 DHgate 测评）
  - 新写：6Y6z2TnYacE 泰卢固语 Sandhya 家庭囤货带货码 KEQ3553-热评批「别推广有毒产品」、x9Qqj6sHNvc Sturmwaffel Temu 新零食实测-草莓米葵花籽化学味/发现过期商品指违法、VUCDMDPVHTM 巴西博主 Temu 魔法鱼卵孵化实验-显微镜见眼/年度鱼繁殖企划、Lhcp6qitvS0 Sam Pilgrim 14 件山地车配件-拖拽绳好评+100 镑券码、BwoPoOQzi-E Justina 派对礼服期待与现实-黑金 Midi 裙开衩偏险
- 剔除噪声：2 个 → exclude:true
  - 5q2BCi1XuNA：西语 Roblox Murder Mystery「my temu copy」，山寨玩梗
  - n1vZqhMTxsI：西语 BACKROOMS FAILROOMS 游戏实况（Chuy Mine 频道，同 B7DG4r95oCk/p2H6zax07YQ 系列先例）
- 合并：update_youtube.py 首跑 67 个（新增/更新 6），重放后 70 个
- push 后校验：今日 6 条 AI 全在页面；近期 41 个 AI 视频无降级；62 个噪声 videoId（61 历史 + 今日 2）中发现云端把 11-22 剔除的 YurzaX1BCNo（西语政治时评）重新加回 → 删除，修复 commit dc33a20 推送成功
- 页面最终：69 个视频，summarySource=ai 共 51 条
- 流程稳定，无新踩坑

## 2026-11-21 20:30
- 状态：成功（[OK]，push 两次成功，最终 commit 1c14c24；本地落后远端 1 commit → reset --hard origin/main 后重放 inbox，全程无冲突）
- 抓取：8 个视频，全部带字幕，耗时约 1 分钟；详情拉取有瞬时 [SKIP] 超时提示但不影响选片
- AI 总结：6 个（axwpX_OTfzE James Charles 全脸 Temu 畅销彩妆-字幕被自动译成阿语-大牌入驻+美国仓 4 天达-刷具好评粉扑差评、Za-4PrX-8Ag 马拉雅拉姆语圣诞礼物零元购码 kge6462、bmSgnntcD3I 罗语 27 寸 165Hz 曲面显示器带货码-500 列伊券、pnJqz-qaCb4 日语双 11 劣质品盘点-1+1=3 计算器/买 1 双到 4 双鞋/XO 白兰地酒驾谣言、FvfswO_DBV4 罗语 Temu 新增货到付款+开箱码 KGE2585、cn984jlvDBw 僧伽罗语 4 万卢比生日 haul-床品答疑+scam 店铺提醒）
- 剔除噪声：2 个 → exclude:true
  - AnUSgbAwsE0：阿语宗教男子杀子犯罪故事，temu 仅 hashtag（11-20 已剔除，同 videoId 再次入选）
  - kbBsBZG3xr4：捏捏乐 haul（码 ALC607836），热评证实造假搬运引流号（同 bZQbYZzC_FE/DnbPnXAGHW0/A4urcAcU1k0 先例）
- push 后校验：今日 6 条 AI 全在页面；近期 11 个 AI 视频无降级；发现云端把 11-20 剔除的噪声 kxDNpIdvtWE（哥伦比亚政治评论）重新加回 → JSON 删除，修复 commit 1c14c24 推送成功
- 页面最终：80 个视频，summarySource=ai 共 58 条；58 个噪声 videoId 零回归
- 流程稳定，无新踩坑

## 2026-11-24 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 0e7e13d；本地落后远端 1 commit → commit → stash -u → pull --rebase 冲突 → abort → reset --hard origin/main 重放 inbox → 只 add index.html → push）
- 抓取：[OK]，8 个视频，全部带字幕；但首次运行卡死 33 分钟——进程阻塞在无超时的 SSL_read（连接 localhost:3095 死代理隧道，socket 仍 ESTABLISHED；同 10-27 代理故障模式，但当时 1082 端口 curl 实测正常、3095 拒连，推测脚本某请求走了死路径）；kill 后立即重试一次成功（用 python -u 重定向日志文件监控进度，tail 管道缓冲看不到中间输出）
- AI 总结：7 个，其中 3 个复用 + 4 个新写
  - 复用（11-24 凌晨档同 videoId，从 YOUTUBE_DATA 提取 aiSummary/title 复用，热评同文本沿用既有译文、likes 取本轮）：x9Qqj6sHNvc Sturmwaffel 新零食实测、BwoPoOQzi-E Justina 派对裙、Lhcp6qitvS0 Sam Pilgrim 山地车配件
  - 新写：n4XjqzwOah8 斯里兰卡语小件 haul（文胸垫假体感/法式小夹/香水分装瓶，热评为僧伽罗语口语转写按大意翻译）、S1N0-fn4xHM 乌克兰广告冬裙试穿带货码 alc641826-热评吐槽廉价+照片版型不符、AHD_KzbIR0g 德语 15 欧 Temu 鼠标垫 vs RZ 对比-Temu 垫 2mm 翘边打滑货不对版-结尾带 rzgaming.de 推广已注明属竞品广告、dKQW3p1Gtc0 Temu 翻车合集 P7-山寨 Calvin Klein/5 码像童装/玩具尺寸摄像头/订门挡收到整扇门
- 剔除噪声：1 个 → exclude:true
  - n1vZqhMTxsI：西语 BACKROOMS FAILROOMS 游戏实况（Chuy Mine，11-24 凌晨档已剔，48h 窗口再次入选）
- 合并：update_youtube.py 首跑 77 个，重放后 78 个；页面 videos 数组实际 77
- push 后校验：今日 7 条 AI 全在页面且均有 aiSummary；62 个噪声 videoId 零回归；页面 ai 共 57 条，近期 16 个 AI 视频无降级
- 新经验：抓取脚本卡死时先 sample 进程看栈（SSL_read 无超时阻塞）+ lsof 看连接目标即可定性代理问题，kill 重试比干等高效；监控长时间脚本用 python -u 重定向文件而非 tail 管道
- 流程稳定

## 2026-11-25 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 22d175e；本地落后远端 1 commit → commit → stash -u → pull --rebase 冲突 → abort → reset --hard origin/main 重放 inbox → 只 add index.html → push）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：3 个，其中 1 个复用 + 2 个新写
  - 复用：AHD_KzbIR0g 德语 15 欧 Temu 鼠标垫 vs RZ 对比（11-24 同视频，从 YOUTUBE_DATA 提取 aiSummary/title/译文复用，likes 取本轮）
  - 新写：98ugBpkEXqg 阿尔及利亚语开箱带货-冰箱收纳盒+儿童房动物装饰+结尾提示先输码、UGbEs3gCpBk 英语黑五全场 1 美元推广码 KFZ8568-热评吐槽其接 Temu 商单「本该嘲讽大公司却替它们打工」
- 仅翻译：1 个（ttaOJC2jDUg 捏捏乐零元购码 ALT617287 无字幕，只译标题热评）
- 剔除噪声：4 个 → exclude:true
  - Zatq18Uytyo：西语搞笑小品，女方拒绝在 Temu/Shein/Amazon 快拍晒男友，Temu 仅作荒诞平台玩梗
  - K4aN4Q3kIzw：西语 RTVE 政治辩论，「Braveheart de Temu」=山寨俚语
  - k_skc2rNiTM：波兰语 VR 玩「GTA VI z TEMU」山寨游戏实况，与购物无关
  - DpgsNS3WxqE：「TEMU Kylian Mbappe」足球游戏视频，山寨玩梗
- 合并：update_youtube.py 重放后页面 76 个视频（新增/更新 7）
- push 后校验：今日 3 条 AI 全在页面且均有 aiSummary；翻译-only 条目正常；66 个噪声 videoId（62 历史 + 今日 4，去重后）零回归；近期 10 个 AI 视频无降级；页面 ai 共 55 条
- 流程稳定，无新踩坑

## 2026-11-26 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 9dd1576；本地落后远端 1 commit → commit → stash -u → pull --rebase 冲突 → abort → reset --hard origin/main 重放 inbox → 只 add index.html → push）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1.5 分钟（后台运行+日志重定向，无卡死）
- AI 总结：7 个，其中 1 个复用 + 6 个新写
  - 复用：UGbEs3gCpBk 英语黑五 1 美元推广码 KFZ8568（11-25 同 videoId，从 YOUTUBE_DATA 提取 aiSummary/title 复用，热评沿用译文、likes 取本轮）
  - 新写：w4atv2kC3OU 俄语年度收官开箱-3D 打印置物架/吸盘挂钩/香薰松果-提醒卖家图显大-字幕自动译成英语、LEivAVx_7SA 阿根廷无购汇额度硬买五大平台-包裹均正常送达-Temu 三件分三包未卡额度、_eApDsBhkz0 西语 Skishies 玩具罐零元购码 khc3877-热评质疑零元购实际自费-字幕自动译成阿语、fXjaeNmRCd8 澳洲印地语零元购带货码-Barbie 床单/排灯节夜灯-字幕自动译成阿语、gTFhMXM1I0U Sturmwaffel 实测 Temu 土耳其烤肉味牛肉干-鸡肉款更好但 25 克 2 欧偏贵-两款各 6 分、izPOZem2xqs 日语 Labubu+捏捏乐爆买-海贼王联名抽到萨博/罗-券码 khj8629-无热评
- 剔除噪声：1 个 → exclude:true
  - Zatq18Uytyo：西语搞笑小品，女方拒绝在 Temu/Shein/Amazon 快拍晒男友，Temu 仅作荒诞平台玩梗（11-25 已剔，48h 窗口再次入选）
- 合并：update_youtube.py 首跑 85 个，重放后 85 个（新增/更新 8）
- push 后校验：今日 7 条 AI 全在页面且均有 aiSummary；67 个噪声 videoId（66 历史 + 今日 1，去重后）零回归；页面 85 视频 / ai 共 62 条
- 流程稳定，无新踩坑

## 2026-12-15 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 1290d23；本地 behind:0 无冲突未触发稳妥法）
- 抓取：8 个视频，6 个带字幕（EOUtQw9Gx58 塞语真人秀、3M5i0PFYat0 巴西葡语优惠券包均 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：4 个（Dr27BYnbMNc 阿语 Ayka 生日 Vlog-Temu 包裹为礼物环节之一-集市热饮+迪拜巧克力+回应外貌恶评、e3Se45C7QhI 西语 9.99 比索 iPhone 18 骗局实测-须走广告链接加购解锁免单-部分商品真送达-AI 合成配音、ejOoVahFyE8 俄语 BANARU 圣诞家居开箱-100 个自粘挂钩灯串+床品+电视挂架高度、psstQvsWtH8 西语圣诞零元购开箱-睡衣/充气雪人/厨师机/灯串带货码）
- 仅翻译：1 个（3M5i0PFYat0 巴西葡语优惠券包 kem8287，无字幕只译标题热评）
- 剔除噪声：3 个 → exclude:true
  - BIwB0MTOGYY：西语 Free Fire 游戏视频，「Donato de Temu」=山寨 Donato 玩梗+Ragnarok 游戏广告，非 Temu 购物
  - WJeAKVe5FOk：印尼语时政播客（Prabowo/Jokowi 窃听风波），「Temu JKW-PS」=「会面」词义巧合
  - EOUtQw9Gx58：塞尔维亚 Zadruga 真人秀，「okrenula temu」=「转移话题」词义巧合
- 合并：update_youtube.py 成功，页面 58 个视频（新增/更新 5）
- push：commit（1290d23）→ fetch 确认 behind:0 → 只 add index.html → push 一次成功，无 rebase 无 stash
- push 后校验：今日 4 条 AI 全在页面且均有 aiSummary；68 个噪声 videoId（65 历史 + 今日 3）零回归；近期 6 个 AI 视频（12-07 批次）无降级；页面 58 视频 / ai 共 10 条
- 流程稳定，无新踩坑

## 2026-12-07 21:07
- 状态：成功（[OK]，push 两次成功，最终 commit b9af9b0；pull --rebase 无冲突未触发稳妥法，本地 behind:0 直接快进）
- 抓取：8 个视频，6 个带字幕（IQP5CPXACp0 波黑语 ZOV PRIRODE、paC8yOwgZP0 日语捏捏乐均 TranscriptsDisabled 降级描述摘录），耗时约 2 分钟
- AI 总结：5 个（1jthzHh_8yc Ha Sisters Temu 全盲盒开箱-肉桂卷挂件争抢/Heronos+Hello Kitty+Care Bears 惊喜为主、_qaUZuRjCds Josh Mayer 1900 美元充气高尔夫模拟器 24 小时搭建-8K 投影仪/Intex 充气沙发/邻居 Jim 帮搬、ORlxKRM2VhM Nageen 感恩节 vlog-两个月前 Temu 秋季厨卫装饰开箱+备菜心得、biSGwMKnmeY Throttle Bros Temu vs Amazon 1500 美元越野电自对决-自费无赞助/Temu 车 5500 瓦仿 Ultra Bee 但颠簸-热评判 Teegan+Tysen 队胜、z5kkehE2sc4 巴基斯坦博主 0 镑厨房好物+香辣煎饼带货码 kfb3982）；1 个仅翻译（IQP5CPXACp0 波黑语母女服饰 haul，热评夸质量）
- 剔除噪声：2 个 → exclude:true
  - 1UFYagUiJiw：英国政治视频（Political CUSTARD），「Temu Charlie Kirk」=山寨俚语玩梗，与购物无关
  - paC8yOwgZP0：日语捏捏乐 Shorts（coupo_ndeal，码 alc514614），三条热评全部指认「無断転載」无授权搬运，引流号（同 bZQbYZzC_FE/DnbPnXAGHW0/kbBsBZG3xr4 先例）
- 合并：update_youtube.py 成功，页面 64 个视频（新增/更新 7）
- push：commit（9629e57）→ stash -u → pull --rebase 无冲突直接 push 一次成功
- push 后校验发现 dKQW3p1Gtc0（11-24 翻车合集 P7）AI 总结被降级 description（fetchedAt 11-24，历史遗留，来源未知，本地/云端皆可能）→ 从 22d175e 提取四字段回补，修复 commit b9af9b0 推送成功
- 页面最终：64 个视频，summarySource=ai 共 12 条且均有 aiSummary；63 个噪声 videoId（61 历史 + 今日 2）零回归；今日 5 条新 AI 全在页面
- 流程稳定，无新踩坑

## 2026-12-17 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 512c4f5；本地 behind:1 → stash -u → reset --hard origin/main → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个，其中 1 个复用 + 6 个新写（零噪声日）
  - 复用：hWudoo-2xns 在美俄语家庭 vlog（昨日同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary 复用；远端该条 title 未译、热评为原文，本次补齐中文标题+热评译文）
  - 新写：A1XrxBRJQuE 格鲁吉亚语最贵商品开箱（电动机器人等，热评有观众称视频陪其度过母亲生病期）、vPOTeZnOxBE 沙特零元购带货码（热评骂 Temu 是骗子）、7rpEZpKxPgM 蒙古语情侣圣诞礼物开箱、lams6KJn5bg 蒙古语主播圣诞礼物送观众（玩具枪打不准）、kyPjyzP4zqs 意语 50 欧 2014 款 Mac Mini 实测（真品但键鼠延迟大，热评建议换 SSD）、TNYJGxbUMes 埃及语开箱（白款发成粉骂平台）、x9ma-8vA2jU HansumFella 1000 美元科技实测（VR 头显是手机绑脸支架/耳机两只全坏）
- 剔除噪声：0 个（8 条全是真实 Temu 内容）
- 合并：update_youtube.py 成功，页面 62 个视频（新增/更新 8）
- push 后校验：今日 7 条新 AI + 1 复用全在页面且均有 aiSummary；页面 ai 共 17 条；噪声 videoId 零回归（校验名单中 3M5i0PFYat0 为误收录——该视频系 12-15/12-16 正常保留的优惠券带货，非剔除项，同 ZUCqdsDctDM 先例）
- 流程稳定，无新踩坑

## 2026-12-16 20:30
- 状态：成功（[OK]，push 三次成功，最终 commit 8339d66；本地 behind:1 → reset --hard origin/main 后重放 inbox，全程无冲突）
- 抓取：8 个视频，6 个带字幕（3M5i0PFYat0 巴西葡语优惠券包、8MxmjnUP0WA 均 TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：4 个，其中 2 个复用 + 2 个新写
  - 复用（昨日同 videoId，从远端 YOUTUBE_DATA 提取四字段复用，热评重新翻译）：ejOoVahFyE8 俄语 BANARU 圣诞家居开箱、psstQvsWtH8 西语 Gloria 圣诞零元购开箱
  - 新写：tuPGSuv4gog 日语博主 Temu 购入 23528 日元徕卡 Leitz Phone 开箱-2022 年软银机型全新未拆-热评指正常上架商品、hWudoo-2xns 俄语在美家庭 vlog-Temu 硅胶喂食垫-已注明主体为家庭日常
- 仅翻译：1 个（3M5i0PFYat0 巴西葡语优惠券包 kem8287，无字幕只译标题热评）
- 剔除噪声：3 个 → exclude:true
  - BIwB0MTOGYY：西语 Free Fire「Donato de Temu」送礼视频（昨日已剔，48h 窗口再入选），字幕为阿语自动译-含 Ragnarok 广告
  - BQD0_h292Sg：西语盘点 Free Fire 山寨博主账号合集，「creadores de Temu」=山寨玩梗
  - 8MxmjnUP0WA：GTA Online「TEMU LUCIA」直播录像，山寨 GTA6 角色玩梗
- 合并：update_youtube.py 成功，页面 56 个视频（新增/更新 6）
- push：reset --hard origin/main 后重放，commit 08eded3 一次成功；校验发现 tuPGSuv4gog aiSummary 236 字超规格 → 两次修剪至 139 字，commit ceb6c8f/8339d66 推送
- push 后校验：今日 4 条 AI 全在页面且均有 aiSummary；64 个噪声 videoId（61 历史 + 今日 3，含校验名单修正）零回归；近期 AI 视频无降级；页面 56 视频 / ai 共 12 条
- 新经验：写 aiSummary 后先 len() 核对 80-150 字规格再合并，超长要当轮修剪，避免多推一次
- 流程稳定，无其他新踩坑

## 2026-12-18 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 1729863；本地 behind:1 → stash -u → reset --hard origin/main → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个，其中 4 个复用 + 3 个新写
  - 复用（昨日 12-17 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary/title 复用，热评重新翻译）：vPOTeZnOxBE 沙特零元购、A1XrxBRJQuE 格鲁吉亚最贵商品开箱、TNYJGxbUMes 埃及开箱、kyPjyzP4zqs 意语 Mac Mini
  - 新写：EIanThLGsWM 西语 Alfredo Larin 圣诞开箱-50 美元按压洗手机好评、ZjR9hYBjQPg Islas Plus 玩具实测-塔可摊位 3/5 分-字幕提到部分玩具实购自 TikTok Shop 与标题不符已注明、PXS0djyaCdI Val Random 捏捏乐日历 100 比索 vs Temu 1 美元对比
- 剔除噪声：1 个 → exclude:true
  - kCElPDECgzI：西语 Free Fire 游戏「Donato de Temu」账号展示视频，山寨 Donato 玩梗（同 12-15 BIwB0MTOGYY 先例），字幕为阿语自动译
- 合并：update_youtube.py 重放后页面 61 个视频（新增/更新 8）
- 事故与修复（新坑）：临时处理脚本里遗留了一行占位代码把 data['videos'] 清空后才重建列表，导致 inbox JSON 被写成 0 个视频 → 重跑 fetch_youtube.py 重新生成（48h 窗口选出同一批 8 个视频），再用修复版脚本处理；教训：写回前先 print 长度校验，临时脚本不要留占位/调试代码
- push 后校验：今日 7 条 AI（4 复用+3 新写）全在页面且均有 aiSummary（TNYJGxbUMes 复用文本 167 字超规格已修剪至 150）；72 个噪声 videoId（71 历史 + 今日 1）零回归；页面 ai 共 16 条无降级
- 流程稳定

## 2026-12-19 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 8943337；本地 behind:1 → commit → stash -u → pull --rebase 冲突 → abort → reset --hard origin/main 重放 inbox → 只 add index.html → push，全程按标准稳妥法）
- 新坑：`git add index.html inbox/xxx.json` 中 inbox/ 被 .gitignore 忽略导致 git add 报错（exit 1），&& 链断裂后 `|| git stash -u` 兜底把 index.html 改动误收进 stash、commit 未执行（同 10-12 老坑变体）。教训：inbox 不入库，别写进 git add；失败链里不要用 `|| git stash` 兜底，先查状态
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个，其中 2 个复用 + 4 个新写
  - 复用（昨日 12-18 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary/title 复用）：EIanThLGsWM Alfredo Larin 圣诞开箱（热评为新一轮，重新翻译）、ZjR9hYBjQPg Islas Plus 玩具实测（热评与昨日完全相同，整体沿用；复用文本 195 字超规格已修剪至 142）
  - 新写：Ius9qyyn1pI 德语 Jonas Winkler 45 欧整箱 LETS BASTEL 红色测量工具对标 Wera/Woodpeckers-多数精度合格/红色醒目-不看牌子量得准才重要、7XHLlTjl_ec 韩国主播선바生日礼物盲开（工作人员挑选+Pro Max 手机壳装不下+券码 KFG6839）、Br8qFfOrUg8 希腊语打赌买 10 件 AI 假广告商品实测-实物缩水-输者广场出丑、zLtjTi4bloY 泰卢固语零元购带货码 KGM5382（Aveeno 礼盒/灯串/三脚架）
- 剔除噪声：2 个 → exclude:true
  - kCElPDECgzI：西语 Free Fire「Donato de Temu」账号展示（12-18 已剔，48h 窗口再入选），字幕为阿语自动译
  - jJXwNSCw-Po：摩洛哥方言「Iman 被判 7 年」犯罪故事，temu 仅 hashtag
- 合并：update_youtube.py 重放后页面 66 个视频（新增/更新 8）
- push 后校验：今日 6 条 AI（2 复用+4 新写）全在页面且均有 aiSummary（80-150 字全达标）；69 个噪声 videoId（67 历史 + 今日 2，去重后）零回归；页面 ai 共 21 条
- 流程稳定

## 2026-12-20 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 9a9a473；本地 behind:1 → commit → stash -u → reset --hard origin/main → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：5 个，其中 1 个复用 + 4 个新写
  - 复用：Ius9qyyn1pI 德语 Jonas Winkler LETS BASTEL 测量工具（昨日 12-19 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary/title/热评译文复用，likes 取本轮）
  - 新写：_FPPs7FnjPY Daily Dose Of Internet 网络合集-开场 Temu 剪刀剪不断头发-其余与 Temu 无关已如实注明-主体仅标题玩梗但保留、gHBN3-yCM0c 阿语 baytZeinab 零元购带货码 KEQ8354-热评批需满额+有人因维吾尔劳工争议抵制、n_sE9yZ_GbE 俄语 ФУНТ 妻子圣诞包裹开箱-树裙穿老公身上/灯串买重、wOWIKI0RfTE 阿语 Sahar 蒸汽清洁机+扫拖机器人-热评吐槽广告变多
- 剔除噪声：3 个 → exclude:true
  - 52hv63Jw9Eg：捏捏乐 ASMR（Rose Salvatore，码 ALC607836 与搬运号网络一致），字幕自称商品来自 Need Squish、热评指认未标注原作者的搬运引流号（同 bZQbYZzC_FE/DnbPnXAGHW0 先例）
  - j5jk8KMLRN8：波兰 Polsat News WOŚP 慈善基金会主席辞职政治时评，temu 为词形巧合
  - Ehkboqi3Xx8：英语「Temu 版 Justin Wilson」山寨玩梗喜剧烹饪短剧（Velveeta+芝士酱辣狗），与 Temu 购物无关
- 合并：重放后页面 63 个视频（新增/更新 8）
- push 后校验：今日 5 条 AI 全在页面且均有 aiSummary（80-150 字达标）；75 个噪声 videoId（72 历史 + 今日 3，去重后）零回归；近期 7 个 AI 视频无降级；页面 ai 共 26 条
- 流程稳定，无新踩坑

## 2026-12-21 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 6856eb7；本地 behind:1 → commit → stash -u → reset --hard origin/main → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，7 个带字幕（r0U4C9iPy6I TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：5 个，其中 4 个复用 + 1 个新写
  - 复用（昨日 12-20 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary/title 复用，热评按本轮重译）：_FPPs7FnjPY Daily Dose Of Internet（超 150 字修剪至 149）、n_sE9yZ_GbE 俄语 ФУНТ 圣诞包裹（修剪至 123）、gHBN3-yCM0c 阿语 baytZeinab 零元购码 KEQ8354（热评两轮差异大全部重译）、wOWIKI0RfTE 阿语 Sahar 大扫除
  - 新写：K7CjZQyIBrk 阿语 Amjad&Bushra 家庭 vlog-主线全家抽签给宝宝选名字-Temu 浴室用品开箱仅占开头一段已注明（151 字修剪至 146）
- 剔除噪声：3 个 → exclude:true
  - 52hv63Jw9Eg：Rose Salvatore 捏捏乐搬运引流号（12-20 已剔，48h 窗口再入选）
  - r0U4C9iPy6I：brieffnews 捏捏乐（码 alc514614 与 12-07 已剔搬运号 paC8yOwgZP0 同网络），热评指认盗用他人视频未标原作者
  - 0sBzYNWs7ss：「When u order ur wife from Temu」荒诞喜剧短剧，与 Temu 购物无关
- 合并：reset 后重放，页面 61 个视频（新增/更新 8）
- push 后校验：今日 5 条 AI 全在页面且均有 aiSummary（80-150 字达标）；78 个噪声 videoId（75 历史 + 今日 3，剔除 ZUCqdsDctDM/3M5i0PFYat0 误收录）零回归；近期 11 个 AI 视频无降级；页面 ai 共 27 条
- 小坑：stash drop 后才发现 untracked 的 reports/2026-12-21-每日摘要.md 一并被删——用 git fsck 找回 unreachable stash commit（970ed7f）从 ^3 树恢复。教训：stash -u 恢复时应把 untracked 文件（stash^3）也 checkout 回来，不要只顾 tracked 路径
- 流程稳定

## 2026-12-22 20:35
- 状态：成功（[OK]，push 一次成功，最终 commit f856934；本地 behind:1 → stash -u → reset --hard origin/main → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，7 个带字幕（_-HOTBO5ulY 波黑语 weekly vlog TranscriptsDisabled 降级描述摘录），耗时约 1 分钟
- AI 总结：6 个，其中 1 个复用 + 5 个新写
  - 复用：K7CjZQyIBrk 阿语 Amjad&Bushra 家庭 vlog-宝宝抽签定名+Temu 浴室收纳（昨日 12-21 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary/title/热评译文复用，复用文本 155 字超规格修剪至 133）
  - 新写：9g1bbLsGClw 英语博主浏览 Alibaba「比 Temu 更疯狂的网站」-整屋/整车/越野车-已注明 Temu 仅作对比、TZv0yEbRUh8 法语 Temu 流量暴跌分析-2026 夏法国三个月跌六成/欧盟 2 亿欧罚单/6.7 万幽灵店、hb2TkN6m4wo 西语 Calvo Tóxico 妈妈与 Temu 送货员短剧-虚构已注明-字幕自动译成阿语、l4rXmbdWqc8 伊朗 TaninT 圣诞开箱-码 dzh5763-充气泵三胎没电-字幕自动译成英语、-V05DGzhac4 西语 Fufi 14 件健身器材-俯卧撑板好评/EMS 贴片套路-字幕自动译成阿语
- 仅翻译：1 个（_-HOTBO5ulY 波黑语 vlog 无字幕，只译标题热评，summary 未动）
- 剔除噪声：1 个 → exclude:true
  - 0sBzYNWs7ss：「When u order ur wife from Temu」荒诞喜剧短剧（12-21 已剔，48h 窗口再入选），与 Temu 购物无关
- 合并：reset 后重放，页面 62 个视频（新增/更新 8）
- push 后校验：今日 6 条 AI 全在页面且均有 aiSummary（80-150 字达标）；75 个噪声 videoId 零回归；近期 29 个 AI 视频无降级；页面 ai 共 34 条
- 小坑：本次字数断言连续拦截 3 次超长（155/153/158 字），逐次修剪才过——写复用与新总结时应先自查 len 再入脚本
- stash 恢复按新经验执行：tracked 与 stash^3 untracked 都 checkout 回 + reset unstage + drop，未丢文件
- 流程稳定

## 2026-12-23 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 727941e；本地 behind:1 → 先 pull --rebase 快进（树干净无冲突）→ update_youtube 重放 → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：6 个，其中 1 个复用 + 5 个新写
  - 复用：hb2TkN6m4wo Calvo Tóxico 妈妈与 Temu 送货员短剧（昨日 12-22 同 videoId，从远端 YOUTUBE_DATA 提取 aiSummary 复用，复用文本 153 字超规格修剪至 133；远端 title 未译本轮补齐中文标题+热评译文）
  - 新写：-MOeGZrcRy4 阿根廷 Sofi Agnone Temu 低价 haul-圣诞好物+折扣码-字幕自动译成阿语、okDGvFaHefQ 巴基斯坦家庭博主莫莫蒸饺 Short-木碗蒸锅系 Temu 零元购带货、OKCy9PfwLWk 巴西 Koda 实测 10 件网红商品-咖啡机惊喜/车载吸尘器鸡肋-热评骂 Temu 是骗局、zrPkQwnA0ng 英国 Roxxsaurus 圣诞礼物-冬季礼盒 18 镑超预期/Hello Kitty 睡衣印花裁切失望、xFA8fsQ8KUs Temu 圣诞翻车合集-50 美元树实为 5 美元树+45 美元运费
- 剔除噪声：2 个 → exclude:true
  - kwT5ytwiJTk：摩洛哥方言「新娘婚前被丈夫抛弃」家庭伦理剧，temu 仅 hashtag
  - MSd1pM2a3cw：西语吐槽「El Llados de Temu」健身网红视频，Temu=山寨俚语，与购物无关
- 合并：update_youtube.py 成功，页面 68 个视频（新增/更新 8）
- push 后校验：今日 6 条 AI 全在页面且均有 aiSummary（80-150 字达标）；78 个噪声 videoId（76 名单去重含今日 2）零回归；近期 15 个 AI 视频无降级；页面 ai 共 40 条
- 流程稳定，无新踩坑

## 2026-12-24 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit c633f93；本地 behind:0 无冲突未触发稳妥法）
- 抓取：[OK]，8 个视频，全部带字幕，耗时约 1 分钟
- AI 总结：7 个，其中 2 个复用 + 5 个新写
  - 复用：okDGvFaHefQ 巴基斯坦莫莫蒸饺 Short（昨日 12-23 同 videoId，复用 aiSummary/title）、-MOeGZrcRy4 阿根廷 Sofi Agnone 平价 haul（昨日同 videoId，复用 aiSummary/title，热评与昨日一致沿用译文）；注意 inbox 新抓的复用视频 summarySource 仍是 transcript，处理脚本里要一并改回 ai（本次靠断言拦截）
  - 新写：ocuF3x8Y19U Grind Hard Plumbing Co 带锯机开箱-零件多做工扎实但组装费劲+发现夹具设计缺陷、PgO7NnOpFEI Dymbz 实测最便宜游戏机-10 美元赛车机不能玩/40 美元 GB 造型机 2 万游戏流畅 7 分/35 美元世嘉造型机意外出色、dULgrFJQjYY 翻车合集 P8-门垫印成照片/千朵花是种子/18 恤只到 3 件/转盘免费实为强制消费、Hx6LzX9Xks0 巴基斯坦零英镑码教学-热评吐槽码不生效要先买满 120 镑、utqtMMl_QL8 Jace Cox 用 100 美元券包翻新废弃房车-壁纸台面遮光膜太阳能灯串+零下 40 度睡袋
- 剔除噪声：1 个 → exclude:true
  - GBtnh0FH-AQ：波兰语考古科普「7000 年前库亚维就有奶酪」，"lat temu"=波兰语「年前」，词形巧合
- 合并：update_youtube.py 成功，页面 67 个视频（新增/更新 8）
- push 后校验：今日 7 条 AI 全在页面且均有 aiSummary（80-150 字达标）；79 个噪声 videoId（78 历史 + 今日 1）零回归；近期 33 个 AI 视频无降级；页面 ai 共 46 条
- 流程稳定，无新踩坑

## 2026-12-25 20:30
- 状态：成功（[OK]，push 一次成功，最终 commit 53d82eb；本地 behind:1 → stash -u → pull --rebase 快进 → 重放 inbox → 只 add index.html，全程无冲突）
- 抓取：[OK]，8 个视频，**0 个拿到字幕**——YouTube 直连 RequestBlocked + Invidious 镜像失败，三条路全断，全部降级为描述摘录；重试一次仍 0 字幕（当天字幕通道整体不可用），耗时约 5 分钟
- AI 总结：1 个（ocuF3x8Y19U Grind Hard 带锯机，复用昨日 12-24 的 AI 总结，summarySource 改回 ai）；其余 5 个按无字幕分支只译标题+热评、summary 不动
- 仅翻译：5 个（M-Gm-Vxeedc Wild Scites 暴风雪充气帐篷、Mnq_p4Ns-UA 阿塞拜疆 Ayka 14 粉丝见面、C6WwrOCkNg4 蒙古语冬季外套订单码 kff8895、Q8SBhRsaKg4 Temu 顶配游戏装备、5IBHOJ1sP64 德语 Temu 盒子（热评吐槽「蓝莓」难吃））
- 剔除噪声：2 个 → exclude:true
  - mNGP61Z9S2s：西语 Alamina Futbol「C罗以为赢了世界杯但奖杯是 Temu 的」恶搞短剧，Temu=山寨玩梗
  - tkaomeSVZnQ：Roblox 游戏「temu rivals」视频，山寨玩梗与购物无关
- 注意：两次抓取选出的 8 条名单不同（48h 窗口滚动），以重试后的最终 inbox 为准
- 合并：update_youtube.py 成功，页面 72 个视频（新增/更新 8）
- push 后校验：今日 6 条保留全在页面且标题/热评译文完好；83 个噪声 videoId 零回归；近期 40 个 AI 视频无降级；页面 ai 共 46 条
- 新坑（stash 恢复变体）：`git checkout stash@{0} -- .` 会把 stash 树里的**所有 tracked 文件**（含 index.html）恢复成 stash 时旧版，覆盖已推送的新 index.html——本次发现后用 `git restore index.html` 修复；教训：stash 恢复不要用 `-- .` 全量恢复，应只 checkout memory/reports 等指定路径，index.html 一律保持 HEAD 版本
- 流程其余环节稳定
