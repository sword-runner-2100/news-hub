# Automation 9dfd1aaa 执行记录（每日 YouTube Temu 抓取 + AI 总结）

## 2026-12-26 09:12
- 抓取：8 候选，**字幕全部获取失败**（直连 RequestBlocked + Invidious 三条路均阻断，疑代理异常），全部降级描述摘录，inbox/youtube-2026-12-26.json。
- AI 处理：5 条翻译标题+热评（日语 2ch 故事 Temu 一万日元平板：内存 24GB→4GB、存储标 256GB 实用 128GB cudE_B-K4pM / 蒙古语 Tumee 冬季窗帘采购带新码 kff8895 C6WwrOCkNg4 / 英语 Zac V2 Temu 翻车合集，热评吐槽消费主义进垃圾场 O7ADZtznmcQ / 阿塞拜疆语 AYKA 14 与粉丝见面+Temu 衣服礼物 vlog Mnq_p4Ns-UA / 德语 EDIT-ranki TEMU 神秘盒试吃 5IBHOJ1sP64）；3 条剔除（mNGP61Z9S2s 西语"Cristiano Ronaldo cree que ganó el Mundial pero es de TEMU"足球喜剧梗词、内容与平台无关 / 6aN7dHi5iyk 波语"300 lat temu"=300 年前词形巧合波兰濒死语言科普 / tkaomeSVZnQ "temu rivals"=游戏 Rivals 山寨梗词 eli! 游戏实况）。
- push 流程：落后远端 1 个 Actions 提交（86140f1，昨晚 12-25 20:44 本地提交已在链上）→ stash -u 后 rebase fast-forward → stash pop index.html 冲突 → checkout HEAD 取基底 + drop stash → 重跑 update_youtube.py（69 在页）。
- 提交 eb66477 推送成功。核验：69 视频、42 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 5 条全在页、12-25 晚间 7 条 description 条目正常、历史噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-12-24 08:50
- 抓取成功：92 候选 → 8 视频全带字幕，inbox/youtube-2026-12-24.json。
- AI 处理：6 个 AI 总结+标题热评翻译（印地语 Muntaha khan momos 蒸饺做饭 vlog+Temu 蒸笼带货植入 okDGvFaHefQ / 西语 Sofi Agnone Temu 便宜好物开箱：姜饼人马克杯+衣物试穿热评纠正裙子穿反，阿语自动译文 -MOeGZrcRy4 / 西语 VICTOR CABALLERO 1 美元"PS5 Pro"实测：白盒机可运行玩吉他英雄无异常、外观略糙，热评拆穿惯常炒作，阿语自动译文 caV_x6JxCsE / 英语 Dymbz 实测 6 款最便宜游戏机：10 美元赛车机 0 分、40 美元 GB 机 2 万款游戏跑铁拳 3 意外出色，阿语自动译文 PgO7NnOpFEI / 波语 Gustaw 吐槽 Temu 猎奇商品+Holy 能量饮料广告 -rP1N95gqjg / 英语 Jace Cox Temu 翻新废弃露营房车：黑壁纸/窗帘/外置灯/仿花岗岩台面+山顶过夜实测睡袋帐篷，Temu 提供商品 utqtMMl_QL8）；2 个剔除（MSd1pM2a3cw "EL LLADOS DE TEMU"=网红克隆贬称梗词、内容嘲讽 Llados Fitness 炫富，同 Donato de Temu 先例 / GBtnh0FH-AQ 波语标题 "7000 lat temu"="7000 年前"词形巧合、捷克语考古奶酪科普，同 Rok temu 先例）。
- push 流程：本地落后远端 1 个 Actions 提交（e050ed9）→ stash -u 后 rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（64 在页，新增/更新 7 个）。
- **修复 3 条历史 AI 条目缺中文标题**：OKCy9PfwLWk（巴西 Koda 10 件网红商品）/ zrPkQwnA0ng（Roxxsaurus 圣诞礼物）/ hb2TkN6m4wo（西语短剧 Temu 快递员），均 12-23 处理、aiSummary 完好仅 title=原文，就地补译。
- 提交 c085514 推送成功（4482 行删除为 pretty→minified 正常）。最终核验：64 视频、43 个 ai 全带 aiSummary 与中文标题零异常、今日 6 条全在页、2 条剔除零混入、72 条历史噪声清单零混入。临时脚本均已删除；scripts/ 与 .env.local 未动。

## 2026-12-19 08:51
- 抓取成功：93 候选 → 8 视频全带字幕，inbox/youtube-2026-12-19.json。
- AI 处理：6 个 AI 总结+标题热评翻译（西语 Alfredo Larin 圣诞开箱：50 美元自动洗手液机好评、吐槽促销买到迷你"空调/卫生纸/Switch"玩具、扭屁股圣诞老人与 MJ/香蕉等变装服、中途念评论回怼，娱乐向 EIanThLGsWM / 西语 Islas Plus 实测玩具：Mi Alegría 塔可摊 869 比索 MDF 易散架判 3/5、碰碰车 600 比索判 5/10 不如 Hot Wheels、捏捏乐 70 比索，标题称 Temu 但字幕疑 TikTok Shop 已注明 ZjR9hYBjQPg / 韩语 SUNBA선바 Temu 赞助生日盲盒：错版手机壳/大头箍/成人围兜/黄瓜美甲/五趾鞋等同事挑选、抹茶麻薯意外好吃+高蛋白曲奇，码 KFG6839，字幕英语自动译文 7XHLlTjl_ec / 德语 Jonas Winkler 45 欧红色量具套装对比 Wera 151 欧角尺：包装好配色醒目、划线规刀钝螺丝外凸测厚不准，中途自家商店广告已注明 Ius9qyyn1pI / 印地语 Brown Girl 家庭 vlog：送别 Divya、Temu 帐篷包裹取件待回家开箱、迷你拖把想退货、目睹车祸、印度商店补货，Temu 占比小已注明 Qgvw2dDux7U / 英国 Itlu Sravani 0 英镑零元购带货：Aveeno 礼盒/坐垫/浴室柜/23 米太阳能灯串/遥控三脚架，码 KGM5382，联盟带货已注明 zLtjTi4bloY）；2 个剔除（kCElPDECgzI "Donato de Temu" Free Fire 梗词，连续第 2 天 / jJXwNSCw-Po 摩洛哥阿语 Iman 刑期故事 #temu 引流）。
- push 流程：落后远端 1 个 Actions 提交（8798d2c，基底 63→64）→ stash -u 后 rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（64 在页，新增/更新 8 个）。基底带回 1 条新 description 条目 9bkqBqfziSw（El Madrugón Temu/Shein 圣诞报道，正常保留）；EIanThLGsWM/ZjR9hYBjQPg 因已在远端基底 fetchedAt 沿用 12-18，字段完好非异常。
- 提交 3488556 推送成功（连带 2 个 memory 文件与 12-18 报告）。最终核验：64 视频、20 个 ai 全带 aiSummary 与中文标题、今日 6 条全在页、昨日 7 条 AI 无降级、80 条噪声清单零混入。临时脚本 /tmp/yt_ai_process_1219.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-18 08:43
- 抓取成功：96 候选 → 8 视频（8 全带字幕），inbox/youtube-2026-12-18.json。
- AI 处理：7 个 AI 总结+标题热评翻译（6 条与 12-17 同条直接复用昨日已处理结果：沙特 DEMBOZ 0 里亚尔带货 vPOTeZnOxBE / 格鲁吉亚"Temu 最贵商品" A1XrxBRJQuE / 俄语 Aleks Family hWudoo-2xns / 蒙古语 Bemi 圣诞 7rpEZpKxPgM / 蒙古语 CTS Live lams6KJn5bg / 意大利语 50 欧 Mac kyPjyzP4zqs；1 条新总结：埃及阿语家庭主妇与丈夫 Muhammad 开箱——小件灯粘胶不牢、重款材质好印刷粗糙差评、浴巾下错粉色款吐槽骗子、off-white 衣物尚可、按摩仪比本地 Olivia 便宜、声明非广告，热评调侃丈夫被"威胁"参与 TNYJGxbUMes）；1 个剔除（kCElPDECgzI "DONATO DE TEMU" Free Fire 主播外号梗词，同 12-15 BIwB0MTOGYY、12-16 BQD0_h292Sg 先例）。
- push 流程：首次 0/0 无分叉，pull --rebase 因未暂存改动拒绝→提交后 push 被拒（远端领先）→ pull --rebase 冲突 → abort → reset --hard 远端（Actions 12-17 18:19 UTC，6378055）→ 重跑 update_youtube.py（58 在页）→ 提交 a865fe5 推送成功。
- **教训：reset --hard 会连带丢弃已提交但未推送的其他文件**——本次丢失 520e891 里其他 automation 的 memory 修改、12-16/12-17 reports、以及 9dfd1aaa memory 的 12-17 记录（远端本就没有），已从废弃提交 520e891 逐个 checkout 恢复并补推 105b66f。昨日晚间 512c4f5 已在远端无需恢复。
- 最终核验：58 视频、13 个 ai 全带 aiSummary 与中文标题、今日 7 条全在页、历史噪声清单（15 条含 Donato 系列）零混入。临时脚本 /tmp/yt_ai_process_1218.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-17 08:47
- 抓取成功：8 视频全带字幕（7 带 transcript、1 BrkaZika 塞尔维亚喜剧短频 nSiybn6AD0I 降级描述——标题"BRKA ZIKA I TEMU"为正经 Temu 喜剧内容仅翻译标题），inbox/youtube-2026-12-17.json。
- AI 处理：7 个 AI 总结+标题热评翻译（日语 バズ梟 2ch 风格故事：Temu 23528 日元买到 Leitz Phone 2 徕卡展示机全新带镜头盖、二手估 5 万日元、结尾突转恐怖桥段 tuPGSuv4gog / 俄语 Aleks Family 在美家庭 vlog：西葫芦玛芬早餐+Temu 高跟鞋毛衣猫垫拆箱+胶水修猫啃坏把手+龙卷风预警 hWudoo-2xns / 格鲁吉亚语双人搞笑节目"Temu 最贵商品"：机械收藏表 400-650 拉里折后 150-300、金色是喷漆吐槽、沙袋训练品，ASR 质量差已注明 A1XrxBRJQuE / 蒙古语 Bemi 夫妻圣诞装饰：1.8 米圣诞树材料偏薄但便宜、遥控灯串、手机支架、沥水架，带货码 7rpEZpKxPgM / 蒙古语 CTS Live 八个月首次直播拆箱送礼物：玩具枪判垃圾、血压计、按摩披肩、打印机只能连电脑，ASR 质量差已注明 lams6KJn5bg / 沙特 DEMBOZ 0 里亚尔免费商品带货短频、热评吐槽被 Temu 骗过 vPOTeZnOxBE / 意大利语 50 欧 Temu Mac Mini 实测：正品 Late 2014 旧机内部几乎全新但卡顿键盘延迟严重 kyPjyzP4zqs）；0 个剔除（8 条均与 Temu 相关）。
- push 流程：远端领先 1 个 Actions 提交，stash -u 后 rebase fast-forward（e7fba48）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（56 在页）。
- **又抓到 Actions 带回历史噪声**：BQD0_h292Sg（"Donato de Temu" Free Fire 主播外号梗词，昨日 12-16 刚剔）被远端基底带回，exclude 补丁剔除后 55 在页，单独提交 f5f1da3 推送成功。
- 提交 d6a1863（主数据）+ f5f1da3 推送成功。最终核验：55 视频、15 个 ai 全带 aiSummary 与中文标题零异常、今日 7 ai+1 desc 全在页、昨日 3 ai+1 desc 无降级、历史噪声清单零混入。临时脚本 /tmp/yt_ai_process_1217.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-16 08:43
- 抓取成功：94 候选 → 8 视频（6 带字幕、2 降级描述），inbox/youtube-2026-12-16.json。
- AI 处理：3 个 AI 总结+标题热评翻译（阿塞拜疆语 AYKA 14 生日 vlog——与 12-15 同条正常重处理：因病+丈夫出差与哥哥逛集市提前庆祝、集市茶 1 马纳特/甜点 3.5 马纳特/迪拜巧克力、自带蛋糕进餐厅收附加费、Temu 哥哥牛仔裤合身偏大+怪帽子退货、挎包满意 Dr27BYnbMNc / 俄语 BANARU 新年前家居 vlog——与 12-15 同条：普劳恩圣诞集市+12·19 跨年活动预告、Temu 太阳能台阶灯/8 模式霓虹灯带/12 模式定时灯串/605 灯珠窗帘灯串用 100 个自粘挂钩免打孔，英语自动译文 ejOoVahFyE8 / 西语 Gloria Ruelas 圣诞零元购——与 12-15 同条：圣诞老人睡衣两套/充气圣诞老人与雪人/粉彩球/粉色厨师机/遥控蜡烛/花瓶/浴室地毯浴帘/楼梯灯串，阿语自动译文 psstQvsWtH8）；1 个无字幕仅翻译（巴西葡语 Lara Leal R$400 券包带货短频 kem8287 3M5i0PFYat0）；4 个剔除（BIwB0MTOGYY Donato de Temu 送礼 Free Fire 实况+印尼语 WJeAKVe5FOk 政治播客 temu=会面，均 12-15 已剔今日再抓回 / 8MxmjnUP0WA 7.8 小时 GTA6 直播 "TEMU LUCIA" 山寨梗词 / BQD0_h292Sg "Donato de Temu" 账号盘点 Free Fire 主播外号梗词）。
- push 流程：本地与远端无分叉（0/0），免 rebase 直接提交 9975aa8 推送成功（连带 2 个 memory 日志与 2 个 reports 文件）。
- **修复 1 条历史 AI 条目缺中文标题**：dKQW3p1Gtc0（12-06 "TEMU Shopping Fails Part 7"，aiSummary 完好仅 title=原文），就地补"TEMU 购物翻车合集（最新搞笑）第 7 期"，提交 b3e0eb4 推送成功（diff 3083 行删除为 pretty→minified 正常）。
- 最终核验：53 视频、10 个 ai 全带 aiSummary 与中文标题零异常、今日 4 条全在页、昨日 AI 无降级、34 条噪声清单零混入。临时脚本 /tmp/yt_ai_process_1216.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-15 18:53（中断 8 天后恢复）
- 抓取成功：98 候选 → 8 视频（6 带字幕、2 降级描述），inbox/youtube-2026-12-15.json。
- AI 处理：4 个 AI 总结+标题热评翻译（阿塞拜疆语 AYKA 14 生日 vlog：因病+丈夫出差临时与哥哥逛集市提前庆祝、集市茶 1 马纳特/甜点 3.5 马纳特、自带蛋糕进餐厅常收 20 马纳特附加费、Temu 给哥哥订的牛仔裤好/偏大和怪帽子退货、挎包满意 Dr27BYnbMNc / 西语 Astro Recargado 实测 Temu 零比索领平板+9.99 比索 iPhone 18 广告骗局：优惠码须输搜索框、赌场式转盘抽折扣与免邮、倒计时施压先买 10-20 美元才能激活赠送、判为精心设计骗局，并指出广告配音疑 AI 克隆声音+TikTok 网红收钱带货，阿语自动译文 e3Se45C7QhI / 俄语 BANARU 新年前家居 vlog：德国普劳恩圣诞集市+12 月 19 日跨年活动预告、Temu 太阳能台阶灯/8 模式霓虹灯带/12 模式定时灯串/605 灯珠窗帘式客厅灯串用 100 个透明自粘挂钩免打孔安装，英语自动译文 ejOoVahFyE8 / 西语 Gloria Ruelas 圣诞零元购短频：圣诞老人睡衣两套/充气圣诞老人与雪人/粉彩球/粉色厨师机/遥控蜡烛/花瓶/浴室地毯浴帘/楼梯灯串，联盟带货，阿语自动译文 psstQvsWtH8）；1 个无字幕仅翻译（巴西葡语 Lara Leal 73 秒 R$400 券包带货短频 kem8287 3M5i0PFYat0）；3 个剔除（BIwB0MTOGYY 西语 "Donato de Temu"=主播外号梗词纯 Free Fire 游戏内容、WJeAKVe5FOk 印尼语 "Temu JKW-PS"=佐科与普拉博沃会面 temu=印尼语"会面"纯政治播客、EOUtQw9Gx58 塞尔维亚语真人秀 "okrenula temu"=转换话题词形巧合）。
- push 流程：本地落后远端多个 Actions 提交（基底陈旧首跑仅 25 在页）→ stash -u 后 rebase fast-forward（b9af9b0→78a1aa0）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（58 在页）。
- 提交 8f27bf5 推送成功（连带 3 个 staged memory 文件）。最终核验：58 视频、10 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 5 条全在页、12-07 的 5 条 AI 无降级、68 条历史噪声清单零混入。临时脚本 /tmp/yt_ai_process_1215.py 与字幕临时文件已删除；scripts/ 与 .env.local 未动。


## 2026-11-26 08:37
- 抓取成功：98 候选 → 8 视频全带字幕，inbox/youtube-2026-11-26.json。
- AI 处理：8 个 AI 总结+标题热评翻译、0 个剔除（8 条均与 Temu 相关）（罗马尼亚 Ariana 重生娃娃开箱 9WGofllu36g——与 11-25 同条正常重处理 / 英语黑五 1 美元码 kfz8568 赞助推广短频、热评吐槽恰饭已注明 UGbEs3gCpBk / 俄语 YES-YES 新年开箱：3D 打印置物架/窗贴/灯串吸盘/多口充电器、英文自动译文字幕 w4atv2kC3OU / 德语 Sturmwaffel Döner 牛肉干 6 分判太贵 gTFhMXM1I0U / 希腊情侣 Pirikompilia 三件数码：音箱/激光测距仪 11 分/补光灯、码 kgt4656 带货 WnefsTLeYvs / 英语 Alma Ngur 餐厅布置 Temu+Shein 家居 vlog ecmfBwSb6Ew / 德语 Sturmwaffel Snickers Pods 到货即过期 2026-07 判退货 5 分 YCaqtjUBnv4 / 德语 Sturmwaffel 香肠雪茄无烟熏味 3 分 zFPud7t1U2M）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions bd466c4）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（82 在页）。
- 提交 039e873 推送成功（连带 2 个 staged memory 文件）。最终核验：82 视频、58 个 ai 全带 aiSummary 与中文标题、今日 8 条全在页、昨日 4 条 AI 无降级、22 条重点噪声清单零混入。临时脚本 /tmp/yt_ai_process_1126.py 已删除；scripts/ 与 .env.local 未动。

## 2026-11-25 08:50
- 抓取成功：94 候选 → 8 视频全带字幕（其中 ttaOJC2jDUg 实际 transcript 为空、summarySource=description），inbox/youtube-2026-11-25.json。
- AI 处理：4 个 AI 总结+标题热评翻译（僧伽罗语博主 Temu 家居美妆小件：卷发棒嫌造型假但留着、法式发夹牢靠、香水分装瓶、硅胶模具想回购，ASR 质量差已注明 n4XjqzwOah8 / 德语 RUBIX 15 欧 Temu 鼠标垫对比自家 RZ：Temu 包装廉价发错图案 2mm 打滑翘边、RZ 4mm 做工好黑五 30 欧，实为自家品牌推广已注明 AHD_KzbIR0g / 阿语居埃及阿尔及利亚博主厨房收纳+儿童房动物主题开箱、末尾引导先输码再下单联盟带货 98ugBpkEXqg / 罗马尼亚少女 Ariana 开箱 Temu 重生娃娃：出生证明/毯子/体温计/裙子，另给 Barbie 买迷你鞋+神秘盒 9WGofllu36g）；1 个无字幕仅翻译（Rose Salvatore 捏捏乐 0 元码 ALT617287 带货 ttaOJC2jDUg）；3 个剔除（K4aN4Q3kIzw 西语 RTVE 政论 "Braveheart de Temu"=政客贬称梗词、同 Temu Steph Curry/山寨白宫先例，字幕是阿语自动转写政治辩论 / k_skc2rNiTM 波语 VR 玩 "GTA VI z TEMU" 山寨游戏实况、同 11-24 YTtgpTVWuDo 先例 / DpgsNS3WxqE "TEMU Kylian Mbappe" 足球游戏球员贬称梗词、同 Temu Steph Curry 先例）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 2ec644f）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（74 在页，新增/更新 6 个）。
- 提交 58b2b49 推送成功（连带 3 个 staged memory 文件）。最终核验：74 视频、54 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 5 条全在页、11-24 前日 AI 无降级、噪声零混入。核验清单教训：本次误把 ZUCqdsDctDM（11-17 保留的波黑家居 vlog）和 x8iYmHLbeOs（11-24 刚修复中文标题的日语 AI 视频）当噪声误报一轮，均已复核为正经条目——摘录清单时只抄明确"剔除"的 ID。临时脚本 /tmp/yt_ai_process_1125.py 已删除；scripts/ 与 .env.local 未动。

## 2026-11-24 08:44
- **抓取失败，未 push**：两次运行 fetch_youtube.py 均在搜索阶段失败——`[SKIP] 搜索失败（order=viewCount/date）：<urlopen error timed out>` + `[FAIL] YouTube 搜索没有返回任何结果`，各耗时 6m41s。
- 根因：本机到 Google 系域名（googleapis.com / youtube.com）全部阻断（DNS 正常解析 172.217.x.x 但 TCP 不通，curl 超时），且当前无任何代理在运行（系统代理 HTTPEnable=0、常见本地代理端口 7890/1087/8118/10809/6152 全部连接拒绝、无 clash/mihomo 类进程）。GitHub/国内站点可达正常。昨日 08:51 能跑通说明平时有代理/VPN，今晨未开启。
- 未产生 inbox 文件，未做 AI 处理，未合并，未提交。scripts/ 与 .env.local 未动。恢复方法：用户开代理后手动重跑或等下次定时触发。云端 GitHub Actions 9:00/21:00 照常跑，页面数据不会缺，只是缺本地 AI 字幕总结。

## 2026-11-17 08:51
- 抓取成功：93 候选 → 8 视频（7 带字幕、1 波黑家居 vlog ZUCqdsDctDM 降级描述——连续第 2 天同条），inbox/youtube-2026-11-17.json。
- AI 处理：5 个 AI 总结+标题热评翻译（德语 Mohi Toys Amazon vs Temu 捏捏乐同款对比：Temu 更便宜个别款气味刺鼻，逐轮打分多数轮 Temu 占优 zOFMV3nqHoI / 西语 Gael_barber 用 Temu 搭理发店：咖啡机好评+按摩枪+面膜等，Temu 刚登陆阿根廷联盟带货、阿语自动转写已注明 tc20gttQwMM / 西语买光 Temu 山寨手机对比原版：3500 比索 vs 15 万比索、外观还原高拍照差距悬殊 o6XxmL4LW1I / 西语 86 秒优惠码 kkr6388 带货短剧如实注明 c9JSKx9dBV0 / 捷语 Vítek 最便宜遥控车实测：206 克朗飞行车没遥控器只会乱转、机器狗缺陷轮自转关不掉 9_TlEZicWZw）；1 个无字幕仅翻译（ZUCqdsDctDM）；2 个剔除（jE2w4jxhAXw 西语短剧 "Casimiro el kai bil de temu"="Temu 兵"山寨外号梗词纯喜剧、8dHbH48Aqwo 波语 "Rok temu"="一年前"玉米收成实测词形巧合）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 58986ab）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（66 在页）。
- 提交 780e7e6 推送成功。核验：66 视频、32 个 ai 全带 aiSummary 与中文标题、昨日 4 条 AI 无降级、今日 6 条全在页、剔除 2 条已出页、重点噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-11-16 08:50
- 抓取成功：98 候选 → 8 视频（4 带字幕、4 降级描述：波黑家居 vlog ZUCqdsDctDM / brieffnews 捏捏乐码带货 ALR741870 A4urcAcU1k0 / Noah Jansen 捏捏乐码带货 ALC607836 V-szpc34p8Y / Rose Salvatore 捏捏乐码带货 ALC607836 q8KqcBNfJqs），inbox/youtube-2026-11-16.json。
- AI 处理：4 个 AI 总结+标题热评翻译（西语 Ale Wang 二度试吃 Temu 食品：番茄味 Lonely God 米脆+小新焦糖饼干好吃、柠檬鸭爪带冻又辣判差，搭档 Kinno 因挨评缺席、纠正上期生产日期乌龙，阿语自动译文 mwqof57ztNA / 英语 Rip 'n Stik 296 美元充气狩猎小屋挑战夜宿猎鸭，用弩误射穿帐篷现补，阿语自动译文娱乐向 Z2Dg6fIMOvE / 格鲁吉亚 NanoNeko 600 拉里捏捏乐对决 Temu vs TopToys 各 300：Temu 批次踩雷居多——死鸡配色硬石头胶水味，可颂珠珠款惊喜，未拆留抽奖 fT5wjAMTOqY / 英语 Shadiversity Temu 弓弩实测品质意外好、同源代工省中间商，300 美元券包促销属商业合作已注明 iP02UvjdpI4）；4 个无字幕仅翻译；0 个剔除（8 条均与 Temu 相关，捏捏乐码带货 3 条按往例保留）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 1095378）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（71 在页）。
- **再次抓到 Actions 带回历史噪声**：9fDZN1D_c3U（"Temu Steph Curry" 山寨梗词，连续第 4 天）被远端基底带回，exclude 补丁剔除后 70 在页。
- 提交 6e3f258 推送成功（连带 3 个 staged memory 文件）。最终核验：70 视频、27 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 8 条全在页、昨日 AI 无降级、58 条重点噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-11-14 08:36
- 抓取成功：96 候选 → 8 视频（7 带字幕、1 塞尔维亚语新用户礼物带货短频降级描述，连续第 2 天同条 zYEiHL-CkiA），inbox/youtube-2026-11-14.json。
- AI 处理：5 个 AI 总结+标题热评翻译（泰语营销策略师分析 Temu 泰国失败原因——连续第 2 天同条正常重处理 fmhus50RlSg / 日语 60 秒短频试吃 Temu 生鲜刺身，比预想甜、口感扎实、腥味轻、略有人工感，ASR 质量差已注明 pWenXZ58fJU / 英语 TechSource 500 美元 Temu 游戏外设装机，品质惊喜好于预期、含黑五券包推广已注明 9YhU6-z8ZdA / 英语 Greg Doucette 点评 Jesse James West Temu 补剂实测——Cutler 等不会在 Temu 卖货见同名必假货、口服 L-肉碱需注射、GLP 要走正规药房 AVjjUAlzew4 / 阿语优惠码 kff9652 工具带货：显微镜/点焊机/电烙铁/电动螺丝刀/工具箱等，热评拆穿需凑 30 美元单 CfPL4OpYRmU）；1 个无字幕仅翻译（塞尔维亚语新用户礼物带货短频 zYEiHL-CkiA，连续第 2 天）；2 个剔除（9fDZN1D_c3U "Temu Steph Curry"=NBA 球员 Brandon Podziemski 山寨外号梗词、纯篮球内容 / p2H6zax07YQ 西语 Roblox "BACKROOMS pero de TEMU" FAILROOMS 游戏实况，同昨日 B7DG4r95oCk 性质）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 2256722，基底 72→73 净增 1）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（73 在页）。基底无降级、无噪声带回，一次通过。
- 提交 de39dae 推送成功（连带 3 个 memory 文件）。最终核验：73 视频、22 个 ai 全带 aiSummary 与中文标题（昨日 18→今日 22，部分旧条目按 10 天窗口出页属正常）、今日 6 条全在页、昨日 AI 在页无降级、重点历史噪声清单零混入。注意：基底新条目里 SUDq7QIX594（N1 BiH 波黑选举报道，标题含 "temu" 疑词形巧合）为 Actions 此前带入的历史存量，今日清单未含、未列入已知噪声清单，可择机复核。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-11-13 08:35
- 抓取成功：99 候选 → 8 视频（7 带字幕、1 塞尔维亚语新用户礼物带货短频降级描述），inbox/youtube-2026-11-13.json。
- AI 处理：5 个 AI 总结+标题热评翻译（泰语营销策略师分析 Temu 泰国失败原因：低价+促销+游戏化三招但缺需求生态、九成份额在 Shopee/Lazada/TikTok，热评吐槽促销像骗局订自行车只到 6 寸模型 fmhus50RlSg / 英语猎奇 Temu 商品吐槽合集（阿语自动译文）娱乐向，与昨日同条正常重处理 7Zf7gkUeKRQ / 西语 Alecchi+Kino 试吃约 20 款 Temu 食品（葡语自动转写），鸡肉味零食 10 分、10 美元牛肉切片量少判不值，热评欢呼 Ale Wang 复活，与昨日同条 gGfevbujppg / 英语 Carly Elizabeth 开箱试穿（阿语自动译文）：Hugo Boss 内裤 3 条 13.82 镑、粉底 11.76 镑对比 60 镑同款外观一致、价保找回 7.68 镑，联盟带货 9agAv51oIu8 / 波兰 ArsMedia 战术夹克答疑：外层吸水不渗漏、3 件仅 1 件拉链坏、附优惠码带货 pqnbzA6ZWK4）；1 个无字幕仅翻译（塞尔维亚语新用户礼物带货短频 zYEiHL-CkiA）；2 个剔除（B7DG4r95oCk 西语 Roblox FAILROOMS 山寨梗词，昨日已剔再次抓回 / Cvt6X4z3YaU 法语 2027 总统大选讽刺"casting Temu"=山寨梗词，内容与平台无关）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions e0449fa）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（72 在页）。基底无降级、无噪声带回，一次通过。
- 提交 4545b5b 推送成功（连带 3 个 memory 与 4 个 reports 文件）。最终核验：72 视频、18 个 ai 全带 aiSummary 与中文标题、今日 6 条全在页、昨日 6 条完好（5 ai + j7Fahr218Zo 本就是 description）、55 条重点噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-11-12 08:46
- 抓取成功：8 视频（7 带字幕、1 塞尔维亚语带货短频降级描述），inbox/youtube-2026-11-12.json。
- AI 处理：5 个 AI 总结+标题热评翻译（荷兰语 Peter 虚构搞笑动画"Temu 超级英雄"——买超能力货不对板/满分超能力是扔拖鞋的超级妈妈，纯虚构已注明 7k6-LXT8k8A / 乌克兰语 Неїжко 实测妻子订的 20 件厨房用品+专用垃圾桶扔废品，吐槽广告弹窗与凑单套路 C4XD8wtei_8 / 西语区 Alecchi+ react Temu 食品试吃（葡语字幕自动转写），罐头 spam 争议+保质期仅一周惊讶，热评欢呼 Ale Wang 复活回归直播 gGfevbujppg / 英语猎奇 Temu 商品吐槽合集（阿语自动译文），娱乐向已注明 7Zf7gkUeKRQ / 俄语夫妇服装鞋试穿：开衫袖口偏紧、鞋劝别较真、睡衣走线潦草，按码表选码基本合身 88rzfIfnljU）；1 个无字幕仅翻译（塞尔维亚语新用户礼物带货短频 j7Fahr218Zo）；2 个剔除（B7DG4r95oCk 西语 Roblox FAILROOMS 游戏实况"BACKROOMS pero de TEMU"=山寨梗词 / KZeFLkAoQMY Roblox Steal a Brainrot 短视频"MILLONARIO DE TEMU"=山寨梗词，同 Dannita de Temu 先例）。
- push 流程：远端领先 1 个 Actions 提交（5a41521），stash -u 后 rebase fast-forward；stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（81 在页）。
- **又抓到 Actions 带回历史噪声**：e-_Q7ojxX_c（印尼语 "temu kangen" 女鬼喜剧短剧，昨日刚剔）再次被远端基底带回，追加 exclude 补丁剔除，最终 80 在页。IzsGMxNIdac（10-14 Chris Slix）出页属 10 天保留窗口自然过期，非丢失。
- 提交 f3396b0 推送成功。最终核验：80 视频、14 个 ai 全带 aiSummary 与中文标题、今日 6 条全在页、58 条重点噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。另注意到 stash@{1}（10-21 遗留旧 stash）仍在，可择机清理。

## 2026-11-11 10:39（中断 13 天后恢复）
- **注意：本次与上次运行间隔 13 天**（上次 2026-10-28，期间 automation 未运行），页面 AI 总结从 47 掉到 7（今日新加 4 后 11），历史 AI 总结随 10 天保留窗口自然过期、云端 Actions 只能产 description 摘要，属正常损耗，未做历史恢复（任务范围仅今日）。
- 抓取成功：97 候选 → 8 视频（6 带字幕、2 降级描述），inbox/youtube-2026-11-11.json。
- AI 处理：4 个 AI 总结+标题热评翻译（英语 Chris Slix "I HAVE TO SELL MY ENTIRE TEMU CAR COLLECTION"——十年豪车收藏（含 Temu 配件改装保时捷 GT2 RS）请专家估值、权衡卖车换更大改装资金，与 10-14 IzsGMxNIdac 同系列 ZGV6HPWKwfU / 格鲁吉亚语 QIMERA 与 Nini 开箱 Temu 包裹：吊小人桌游/迷你玩具/帽子/巧克力，附 300 拉里新人券码，一件车造型物品质量差不推荐 NKJxCikxZrI / Anna Marisax Temu 时装试穿：露背裙 10 分、长裙自带支撑，几乎全好评+-fashion321 八折码联盟带货，阿语自动译文字幕 CwSlZ4LM2NQ / 西语 ThePersonTube 骑行装备开箱：T 形内六角扳手组/1 万流明前灯/Coospo 支架/山地车把/SPD 转换片，评价正面带货，阿语自动译文字幕 DQKp8GScGs0）；2 个无字幕仅翻译（波黑 BosnianHomeVlog 家居服饰 haul，热评全粉丝寒暄 jyoaICEL5LI / 日语 coupo_ndeal 捏捏乐 ASMR 短频 alc607836 码带货，热评科普"橡胶感/水感"术语 DnbPnXAGHW0）；2 个剔除（e-_Q7ojxX_c 印尼语 "temu kangen"=重逢，pontianak 女鬼喜剧短剧，同 EbP-k9kfqBE 先例 / ZZ8ZS4BKcDI 泰语 "TDS จาก Temu"=Google Play 山寨 Tower Defense Simulator 游戏测评，Temu 为"山寨"梗词，热评 "Tds temu? LMAO" 佐证）。
- push 流程：本地落后检查——origin/main 与 main 无分叉（另有今早其他 automation 的 2 个本地提交 5c0ff29/27fb603 已在链上），无 rebase 需要，直接提交 4645499 推送成功（连带 memory 与 10-27/10-28 报告文件）。
- 最终核验：78 视频、11 个 summarySource=ai 全带 aiSummary 与中文标题、今日 6 条全在页、9+ 条重点历史噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-28 08:30
- 抓取成功：95 候选 → 8 视频全带字幕，inbox/youtube-2026-10-28.json。
- AI 处理：6 个 AI 总结+标题热评翻译（德语 Sturmwaffel 实测 Temu 上 Burger King 鸡肉堡味品客 6.33 欧神还原但判不值，热评科普气相色谱调香原理 MtUF02kX79Q / 日语前职业选手 Temu 激安外设打 Fortnite 8 万日元换装，结论不太推荐——与昨日同条 Oaqe01dSlqs / 西语 Beluu y Nahuu 万圣节开箱+优惠码 AGJ3273 联盟带货 oh_6qfjDuYc / 日语博主 Temu 篮球鞋打 1on1，上脚像小学生室内鞋判不推荐买，热评吐槽山寨韦德之道 12 buNXPby9_rE / 德语 Sturmwaffel 印度 Oreo 惊奇蛋哆啦A梦玩具口味 1 分判不值 QnPhPH813EA / 高尔夫 Gary Martin Temu 朱雀 800 换 AutoFlex 高端杆身后弹道改善、杆头出色值得升级 7JuRbg0FT6k）；0 个无字幕；2 个剔除（lNAjcB2Sr6g 西语 Roblox 游戏视频 "chambeadores de Temu"="Temu 打工人"外号梗词 / y-HbGgi5ujw 波语 "Dzięki temu"="因此"指示代词词形巧合租房合同故事，同 "12 lat temu" 先例）。
- push 流程：**第 25 天 rebase 冲突，abort 重试仍冲突**（远端 Actions 2747ba1）→ 沿用重建方案：backup/main-20261028 → reset --hard 远端 → stash 干净恢复 → 重跑 update_youtube.py（74 在页，远端基底多 4 条）。
- **第 25 次抓到 Actions 降级**：远端基底把昨日 5 条 AI 视频 lUDQWdsTBOk / Wui4aQYB1Xk / npMP1xCV9wE / 7fZFxLFRYR8 / _pVbrnsfGI0 降回 description，已从 inbox/youtube-2026-10-27.json 取回整条恢复，ai 回到 47。
- 提交 383f8e8 推送成功。最终核验：74 视频、47 个 summarySource=ai 全带 aiSummary 与中文标题、今日 6 条全在页、昨日 8 条完好（7 ai + oVmUPx6P5wo 本就是 description）、历史噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。
- 教训提醒：rebase 冲突重试失败后再跑 `git rebase --abort` 会因已 abort 而报 no rebase in progress，`&&` 链会断——先确认 rebase 状态再继续重建步骤。

## 2026-10-27 08:30
- 抓取成功：100 候选 → 8 视频（7 带字幕、1 塞尔维亚语数码实测降级描述），inbox/youtube-2026-10-27.json。
- AI 处理：7 个 AI 总结+标题热评翻译（英语健身博主 Jesse James West Temu 兴奋剂补剂实测——与昨日同条，正常重处理 lUDQWdsTBOk / 英语 Serena Neel 一星差评产品第二轮——与昨日同条 Wui4aQYB1Xk / 西语 RoMax 粉丝投票花 5000 比索买迷惑商品——与昨日同条 npMP1xCV9wE / 阿塞拜疆语 AYKA 14 提前订 2027 新年装饰——与昨日同条 7fZFxLFRYR8 / 哈萨克语 Aruna&Elzhas 免费薅东西开箱+优惠码 khe8795 带货，字幕 ASR 转写质量差已注明 _pVbrnsfGI0 / 英语 Badbishlily 万圣节最怪变装服试穿，蒙娜丽莎画像服意外出彩 FC3IsMlT9Ok / 日语前职业选手用 Temu 激安外设打 Fortnite，8 万日元装备换超便宜套装，结论不太推荐 Oaqe01dSlqs）；1 个无字幕仅翻译（塞尔维亚语 Bajtbox 20 件 Temu 数码实测 oVmUPx6P5wo）；0 个剔除（8 条均与 Temu 相关）。
- push 流程：**第 24 天连续第二次 rebase 顺利 fast-forward**（远端 Actions d841b73）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（74 在页，远端基底多 2 条）。
- 昨日 6 条 AI 视频零降级（lUDQWdsTBOk/Wui4aQYB1Xk/7fZFxLFRYR8/TvHokJqgyYY/PhZda1WfFzg/npMP1xCV9wE 全完好）。
- 提交 849628d 推送成功（连带 10-26 memory 与报告文件）。最终核验：74 视频、48 个 summarySource=ai 全带 aiSummary 与中文标题、今日 8 条全在页、51 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-26 08:30
- 抓取成功：97 候选 → 8 视频（7 带字幕、1 塞尔维亚语降级描述），inbox/youtube-2026-10-26.json。
- AI 处理：6 个 AI 总结+标题热评翻译（英语健身博主 Jesse James West 7 天实测 Temu 山寨兴奋剂补剂：练前粉有黑色颗粒疑发霉、Jay Cutler 亲回假货判 F 级、尼古丁贴片实测后下架、5-hour energy 拿 A 级，周末药检验证 lUDQWdsTBOk / 英语 Serena Neel 丈夫送 30 多件一星差评产品实测几乎全军覆没（头盔护不住蛋/防水袋渗水/充气鸭三次漏气/无人机全中文按键撞人），字幕阿语自动译文 Wui4aQYB1Xk / 阿塞拜疆语 AYKA 14 提前订 2027 新年装饰（圣诞树），解释博主须提前订让观众来得及买，对比本地树 300-500 马纳特 7fZFxLFRYR8 / 墨西哥 Gloria Ruelas 不到 1 美元不粘锅具套装（可拆手柄+带盖入冰箱），联盟带货 TvHokJqgyYY——连续第 3 天同条 / 英语 Temu 翻车合集第二弹（艾莎横幅印成玛格丽特、亡母纪念摆件印成陌生男、数数教具全乱）PhZda1WfFzg / 西语 RoMax 让粉丝投票花 5000 比索买 Temu 迷惑商品（我的世界墙灯/Fortnite 箱子地毯疑 AI 效果图），娱乐向 npMP1xCV9wE）；1 个无字幕仅翻译（塞尔维亚语 Brkic Nadja 超大 Temu 美妆开箱 pDJVBGzi19E）；1 个剔除（HkuFvdRQL8Y 印尼语探亲 vlog "TEMU KANGEN"=重逢词形巧合，同 EbP-k9kfqBE 先例）。
- push 流程：**第 23 天首次 pull --rebase 顺利 fast-forward**（远端 Actions 6d5c4bf）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（72 在页，远端基底多 1 条）。
- **第 23 次抓到 Actions 降级**：昨日晚间 20:35 刷新产生的 3 条 AI 视频 JtFPBKVUkcE / xzkmoXz_sME / Y1dHBnijPBM 被远端基底降回非 ai，已从 inbox/youtube-2026-10-25.json 取回整条恢复，ai 回到 47。
- 提交 17242da 推送成功（连带 memory 与 10-25 报告文件）。最终核验：72 视频、47 个 summarySource=ai 全带 aiSummary 与中文标题、今日 7 条全在页、43 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-25 08:30
- 抓取成功：96 候选 → 8 视频（7 带字幕、1 捏捏乐短频降级描述，连续第 3 天同条 sP9jVTMWAUg 优惠码 khr2933），inbox/youtube-2026-10-25.json。
- AI 处理：3 个 AI 总结+标题热评翻译（匈牙利语 Gyetván Csaba 物流纪实：波音 747 货机从中国降落布达佩斯，全程拍卸货/拆托盘/货代分拣/海关查验/罚没品销毁，热评吐槽最后 10 公里丢件+烧鞋浪费 riM4iHIvjHo / 美国夫妻频道 Meetin' the Eatons 17 美元 Temu 单腿便携椅实测，组装顺利可调高度但一坐就断，热评让他们继续当"Temu 测试员" 59VS29m8GqM / 墨西哥 Gloria Ruelas 不到 1 美元不粘锅具套装（可拆手柄省空间+带盖入冰箱），视频末尾植入优惠码属联盟带货，热评提醒材质存疑 TvHokJqgyYY）；1 个无字幕仅翻译（sP9jVTMWAUg）；4 个剔除（np2hXcqW1iU + JkvCzvi0WnI 同频道 3LITE YT Free Fire 直播 "CUÑADO YT de TEMU" 主播外号梗词×2，连续第 4 天 / _9KGhrv7PjM 波语 TVP3 新闻 "12 lat temu"="12 年前" 词形巧合燃气爆炸报道 / uqSZmqSTCRI 西语农场喜剧短剧 "comprar terrenos en Temu" 玩笑梗词）。
- push 流程：提交 f20755d 后 rebase 双次冲突（远端 Actions 67769a4）→ abort → backup/main-20261025 → reset --hard 远端 → stash pop 干净恢复 3 个 automation memory → 重跑 update_youtube.py。
- **第 22 次抓到 Actions 降级**：远端基底把昨日 AI 视频 4QA_tdL6zyw（哥伦比亚 El Muñe 露营装备）与 h07kcjuS9tU（阿根廷 Brillager 万圣节三造型）降回 description，已从 inbox/youtube-2026-10-24.json 取回整条恢复；用今日文件重跑修正 updatedAt；ai 回到 45。
- 提交 a302cad 推送成功（连带 memory 与 10-24 报告文件）。最终核验：69 视频、45 个 summarySource=ai 全带 aiSummary 与中文标题、今日 4 条全在页、45 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-24 08:30
- 抓取成功：96 候选 → 8 视频（7 带字幕、1 捏捏乐短频降级描述），inbox/youtube-2026-10-24.json。
- AI 处理：5 个 AI 总结+标题热评翻译（西语亲子号 Mamá y mia 返校季带货优惠码 kjb6985：双面彩笔/带灯放大镜/记事本/硅胶手工桌垫 iVRwS29seKA——连续第 2 天同条 / 阿塞拜疆语 mirsabdiary 150 马纳特家居包裹开箱，热评嫌贵 Q8ghWQtRjS8——连续第 2 天同条 / 哥伦比亚 El Muñe 露营装备实测吐槽：铝膜隔热垫薄如纸判不行、声明无合作 4QA_tdL6zyw / 阿根廷 Brillager 万圣节三造型 cos（芭比/病娇模拟器爱野/初音未来），20 万比索优惠码联盟带货 h07kcjuS9tU / 德语 Sturmwaffel 肝肠味棉花糖居然有咸香 5 分、咖喱香肠味 3 分、单件 5 欧判太贵 jmj-U-lAPqw）；1 个无字幕仅翻译（英语捏捏乐短频带码 khr2933 sP9jVTMWAUg）；2 个剔除（u8ENGfm3LzA Free Fire 直播 "CUÑADO YT de TEMU" 主播外号梗词，连续第 3 天同条 / rX9C6UoH9lw 印尼语 "Titik temu"=相遇点 AI 恋爱短剧，词形巧合）。
- push 流程：远端有 Actions 夜间提交 38a4b7c，stash 后 pull --rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（66 在页）。
- **第 21 次抓到 Actions 降级**：昨日 AI 视频 RUceq57Cf-M（西语 Ale Wang 食品试吃）、mBSg_NUA8Dg（哥伦比亚 Semana 报道）被远端基底降回 description，已从 inbox/youtube-2026-10-23.json 取回整条追加进今日 JSON 重跑合并恢复，ai 回到 44。
- 提交 149f8c1 推送成功（连带另一 automation 的 memory 文件）。最终核验：66 视频、44 个 summarySource=ai 全带 aiSummary 与中文标题、今日 6 条全在页、历史 42 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-23 08:30
- 抓取成功：96 候选 → 8 视频（7 带字幕、1 塞尔维亚语降级描述），inbox/youtube-2026-10-23.json。
- AI 处理：6 个 AI 总结+标题热评翻译（西语 Ale Wang 与好友试吃约 20 款 Temu 食品：鸡肉味零食 10 分、10 美元切片肉干量少似鞋底给 8 分 RUceq57Cf-M / 俄语 Natalya_Erbol "0 坚戈免单"包裹开箱带货，热评拆穿不凑单拿不到免费 NciFEvqQOIw——与昨日同条 / 德语 Sturmwaffel 猎奇食品实测近半过期（Takis 7 月到期），肝肠味棉花糖 5 分判不建议买 eVl0ebCfhu4——与昨日同条 / 西语亲子号 Mamá y mia 返校季带货优惠码 kjb6985 iVRwS29seKA / 哥伦比亚 Semana 报道 Shein/Temu/AliExpress 冲击当地：或失 2000 岗位、Temu 月发 220 万包裹、桑坦德 16 家关停 mBSg_NUA8Dg / 阿塞拜疆语 150 马纳特包裹开箱，博主自评部分与图片不符、热评嫌贵 Q8ghWQtRjS8）；1 个无字幕仅翻译（塞尔维亚语 Lord Zeks "XXXL Haul Unboxing"，热评提到 Temu 加长款，保留 rztck187yso）；1 个剔除（u8ENGfm3LzA Free Fire 直播 "CUÑADO YT de TEMU" 主播外号梗词，同昨日 CW-c3A57niI 性质）。
- push 流程：stash 后 pull --rebase fast-forward（远端 Actions b46138e，基底 60→67）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（67 在页）。
- **第 18 次抓到 Actions 问题（噪声 3 + 降级 2）**：远端基底带回昨日 3 条已剔噪声（3b_kymZp-Oc / CW-c3A57niI / _Nrgw1WFijU），且昨日 AI 视频 Qt33Qy5_-rM、Xfx8D6CyMms 被降回 description，已从 inbox/youtube-2026-10-22.json 取回整条恢复。补丁后 64 在页、ai=45。
- **核验教训：不要把"无字幕 description 条目"误判为降级**——bZQbYZzC_FE 昨日就是 description（无字幕仅翻译），页面条目中文标题/译文完好，本次恢复脚本断言失败中止、未写坏文件，属虚惊。
- 提交 50ecb1a 推送成功（连带 memory 与 reports 文件）。最终核验：64 视频、45 个 summarySource=ai 全带 aiSummary 与中文标题、今日 7 条全在页、昨日 5 条完好、42 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-22 08:30
- 抓取成功：94 候选 → 8 视频（7 带字幕、1 无字幕降级描述），inbox/youtube-2026-10-22.json。
- AI 处理：4 个 AI 总结+标题热评翻译（英语 Ginge+ 实测 Temu 零食多数难吃 Qt33Qy5_-rM——与昨日同条 / 德语 Sturmwaffel Temu 食品实测开场即发现近半商品过期（Takis 7 月到期）判不建议买 eVl0ebCfhu4 / 哈萨克斯坦俄语博主 0 坚戈免单 Temu 包裹开箱带货 NciFEvqQOIw / 西语 elmexitachi 万圣节 0 美元码 kfg8776 带货短剧 Xfx8D6CyMms，如实注明是宣传短剧）；1 个无字幕仅翻译（malaika Rathore 捏捏乐 0 美元开箱 bZQbYZzC_FE，热评指出是搬运 Joyful Tingles 的视频）；3 个剔除（3b_kymZp-Oc 摩洛哥阿语蛋糕教程 #temu 引流，与昨日同条 / CW-c3A57niI Free Fire 直播 "CUÑADO YT de TEMU" 主播外号梗词，同昨日 qRtUlsCEmdU 性质 / _Nrgw1WFijU "Temu Michael Jackson" 山寨梗词 freestyle 短视频，同 Temu Obama 先例）。
- push 流程：stash 后 pull --rebase fast-forward（远端 Actions 9e09a73）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（66 在页）。
- **第 17+1 次抓到 Actions 带回历史噪声**：bCdGuZ1Yg1U + g2357DlxMqg（Link Lauren "Temu Royals" 山寨王室梗词，昨日刚剔）再次被远端基底带回，用 exclude 补丁 JSON 走 update_youtube.py 剔除，64 在页。
- 提交 1d7d665 推送成功。最终核验：64 视频、47 个 summarySource=ai 全带 aiSummary 与中文标题、今日 5 条全在页、昨日 3 条 AI 无降级、42 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-21 08:30
- 抓取成功：96 候选 → 8 视频，inbox/youtube-2026-10-21.json。
- AI 处理：3 个 AI 总结+标题热评翻译（英语 Ginge+ 实测 Temu 零食多数难吃 Qt33Qy5_-rM，孟加拉语自动译文 / 英语 Sydney 捏捏乐 0 美元码带货 kop8458 IsIprdcFgno 与昨日同条 / 英语 You Betcha 51 刀 Temu CarPlay 装 99 款雪佛兰好评 VtWet3AW5qw 与昨日同条）；0 个无字幕；5 个剔除（3b_kymZp-Oc 阿语蛋糕教程 #temu 引流 / TObkaHTwP3c 波语 "temu"="之前"词形巧合德国美食排名 / qRtUlsCEmdU Free Fire 直播 "CUÑADO YT de TEMU" 主播外号梗词 / bCdGuZ1Yg1U + g2357DlxMqg Link Lauren "Temu Royals" 山寨王室贬称梗词×2）。
- push 流程：rebase 冲突 → abort 重试仍冲突 → 重建方案（backup/main-20261021 → reset --hard 远端 211a525 → 重跑 update_youtube.py 68 在页）。**新教训：reset --hard 在 rebase 进行中执行会留下残留 .git/rebase-merge 目录 + HEAD 游离 + 本地 main 停旧位，push 连报 non-fast-forward（远端没动）。修复 = rm -rf .git/rebase-merge + git branch -f main HEAD + checkout main。今后重建前必须先 abort 干净再 reset。**
- stash pop 时旧 index.html 冲突 → checkout HEAD 保留已推送版本 → drop stash，memory 正常恢复。
- 提交 b3f8db3 推送成功。核验：68 视频、52 个 ai 全带 aiSummary、今日 3 条全在页、昨日 8 条无降级（本轮 Actions 未降级）、38 条重点噪声零混入。临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261021 保留。

## 2026-10-20 08:30
- 抓取成功：93 候选 → 8 视频全带字幕，inbox/youtube-2026-10-20.json。
- AI 处理：8 个 AI 总结+标题热评翻译（乌克兰语 Andro-news 科技周报：手机销量 14 年新低+乌议会对 Ali/Temu 包裹征 20% 增值税等，Temu 为议题之一非测评已注明 nmncbhNoHiU / 阿塞拜疆语 Tacir 600 马纳特 Temu 服装包裹试穿 nFGFeGgRf9k / 英语 Badbishlily 24 小时只吃 Temu 食品挑战 7tKv7QQRa_Q / 西语 VICTOR CABALLERO 1 美元翻新 PS5+Xbox 开箱、反复声明"别在 Temu 买东西"防骗 qgL0DgCvWqo / 德语 Gnu Glotzt reaction Temu 调查片：纯中介+AI 假网红营销+婴儿玩具有毒 bNgK43Js1Pk / 西语 Rango Temu 声呐+水下摄像头渔具实测、联盟带货 FSlzfv8-kDI / 英语 Sydney 捏捏乐 0 美元码带货 kop8458、热评揭"免费"实需满 20 刀 IsIprdcFgno / 英语 You Betcha 51 刀 Temu CarPlay 装 99 款雪佛兰好评 VtWet3AW5qw）；0 个无字幕；0 个剔除（8 条均与 Temu 相关）。多数字幕是阿语自动译文已注明。
- push 流程：**第 20 天首次 rebase 顺利**——stash 后 pull --rebase fast-forward（远端 Actions 1ad0e80）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（67 在页）。
- **第 17 次抓到 Actions 降级**：昨日 AI 视频 se55EyGL1RI（西语零元购带货短剧"送货员"）被远端基底降回 description，已从 inbox/youtube-2026-10-19.json 取回整条恢复，ai 回到 55。历史噪声零混入。
- 提交 3081f03 推送成功。最终核验：67 视频、55 个 summarySource=ai 全带 aiSummary、标记零不一致、今日 8 条全在页、33 条重点噪声零混入。
- 临时脚本（写回+恢复+核验，均含条目数/videoId 断言）已删除；scripts/ 与 .env.local 未动。

## 2026-10-19 08:30
- 抓取成功：8 视频（7 带字幕、1 塞尔维亚语降级描述），inbox/youtube-2026-10-19.json。
- AI 处理：7 个 AI 总结+标题热评翻译（英语 Dude Life 三兄弟 Temu/Amazon/TikTok Shop 充气 A 字屋过夜对比 PxDA-WzNPjc——与昨日同条复用 / 英语 Beluga 充电器恶搞短剧 GJVYoxHhOHE——与昨日同条，字幕近空但非空按 AI 处理并注明非真实测评 / 阿塞拜疆语 AYKA 14 秋装两包裹 Le69FvqUNFk——与昨日同条复用 / 英语 REPerformance 修复 Chris Slix Temu 超跑（换电池+修悬挂+查漏液，如实注明主体为汽车维修）tBk7uvx6VqM / 旁遮普语 Pulwasha 厨房用品开箱+KU7399 优惠码联盟带货 L63K-21a3Ek / 保加利亚语给猫订 300 欧万圣节包裹 CSPopgWyknI / 西语哥伦比亚纺织业评论：Arturo Calle 因 Temu/Shein 裁员 2000+、de minimis 包裹 4300 万→1.3 亿件 FhtCyY65WFQ）；0 个无字幕仅翻译（唯一 description 条目被剔除）；1 个剔除（aPE37YReGvI 塞尔维亚语 "KUPIO SAM BMW 530 SA TEMU-a"="从 Temu 买宝马"劣质改装梗，评论区全谈改装车与平台无关，同 09-27 DbZrtKbb1ro 先例）。
- push 流程：commit 后 rebase 冲突（第 19+1 天连冲突），abort 重试仍冲突 → 沿用重建方案：backup/main-20261019 → reset --hard 到远端 11b8f37（Actions 10-18 16:28 UTC）→ 重跑 update_youtube.py（61 在页）→ 补丁 + 提交 b2616f7 推送成功。注意：重建方案会丢掉上个本地 commit 里的 memory/reports 文件（保留在备份分支，本次 2026-10-18.md 与昨日报告已从备份找回并随本次提交附带？——实际未随附，仅 index.html 入提交，memory 文件留在备份分支）。
- **第 16 次抓到 Actions 问题（降级 1 条 + 噪声 1 条）**：昨日 AI 视频 2DMp5MkQZUg（罗马尼亚语 Ariana Mtz 婴儿用品开箱）被远端基底降回 description，从 inbox/youtube-2026-10-18.json 取回整条恢复；噪声 qatMNHO5_Lg（摩洛哥阿语宗教说教）再次被带回，已移除。核验清单教训：6qsJn4A73YA 是格鲁吉亚语无字幕正经视频，勿再列入噪声清单（本次误报一次）。
- 提交 b2616f7 推送成功（diff 3942 行删除为 pretty→minified，正常）。最终核验：60 视频、49 个 summarySource=ai 全带 aiSummary、今日 7 条全在页、32 条重点噪声零混入。
- 临时脚本（写回+补丁+核验，均含条目数/videoId 断言；补丁脚本首跑因"剔除后应为 60"误写成 61 断言失败，文件未写坏，修正后通过）已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261019 保留。

## 2026-10-17 08:30
- 抓取成功：99 候选 → 8 视频（7 带字幕、1 格鲁吉亚语降级描述），inbox/youtube-2026-10-17.json。
- AI 处理：5 个 AI 总结+标题热评翻译（伊拉克阿语带货博主 Temu 开箱，与昨日同条复用总结 oPVB9BER2QY——连续第 2 天 / 西语 Islas Plus Temu 烧烤特辑：便携炭烤架+Shark Tank"啤酒发射器"+烤架清洁刷最惊艳会回购 4LnAHQxtELA / 阿塞拜疆语 AYKA 14 给婆婆的 400 马纳特包裹：猫沙发+Kasi 手表比本地便宜近 70 ticrQ47fAdM / 俄语 BANARU 开箱带锁信箱+925 银耳环+院子施工 JOWnxKalOWM / 摩洛哥阿语 Just Nini 带货 #ad 优惠码 ali753212：胶带救的耳夹+形似十字架的夹子引发热评争议 v5gcbaoRVQw）；1 个无字幕仅翻译（格鲁吉亚语互赠 TEMU 露营装备 6qsJn4A73YA——连续第 2 天同条）；2 个剔除（OD6RldzjTHw "Temu Zach D Films Is Cursed" 山寨梗词，同 09-26 XEOORQGckI4 先例 / pNqMpubE2rQ 4.6 小时西语 Free Fire 直播 "CUÑADO YT de TEMU"=主播外号梗词）。
- push 流程：stash 后 pull --rebase fast-forward（远端 Actions 07322e0）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py。
- **第 14 次抓到 Actions 丢数据**：Actions 10-16 17:19 UTC（07322e0）把 dV0UAd6kHy4（More Aj TikTok Shop vs Temu）和 GgoSemqgyns（More WillNE Temu 奢侈品）两条 AI 视频整条丢掉，已分别从 inbox/youtube-2026-10-15.json、10-14.json 取回恢复，ai 回到 47。
- **发现昨晚 20:35 有第二轮本地刷新**（提交 e59be4d，非本 automation，记录在另一 automation 9b208658/52bed6be 的 memory）：它将 o3oHsJZFnb8（WSJ 奇瑞 Jaecoo"Temu 版揽胜"汽车报道）改判为噪声剔除——最近一次明确决策，本次尊重未恢复。
- **核验清单纠错**：6mlYu40r9_0（10-11 Sturmwaffel 玉米热狗机）是正经 AI 视频非噪声，之前清单误标过，今后勿再列入。
- 提交 9e910d6 推送成功（连带 3 个已暂存 memory 文件，与往日一致）。最终核验：58 视频、47 个 summarySource=ai 全带 aiSummary、标记零不一致、今日 6+恢复 2 全在页、29 条重点噪声零混入。
- 临时脚本（写回+恢复，均含条目数/videoId 断言）已删除；scripts/ 与 .env.local 未动。

## 2026-10-16 08:30
- 抓取成功：96 候选 → 8 视频全带字幕，inbox/youtube-2026-10-16.json。
- AI 处理：5 个 AI 总结+标题热评翻译（伊拉克阿语博主 Temu 应用开箱：保鲜袋/手摇动能小夜灯/儿童玩具+优惠码 KNP953 带货 oPVB9BER2QY / 德语 Klengan 调查视频：Temu 无自营无仓库纯中介、46 万包裹/日无人抽检、伪造网红与砍价裂变营销 A6FWUflgpdE——连续第 2 天同条 / 阿语 Sara's Makeup 服饰开箱：镂空裙偏透偏大、100% 聚酯纤维+SE10 优惠码植入 57S_cfkCTT0——连续第 2 天同条 / 英语 WSJ 报道：奇瑞 Jaecoo 7 被戏称"Temu 版揽胜"成英国畅销车，Temu 为戏称、视频主体是汽车行业报道已如实注明 o3oHsJZFnb8 / 德语 Sturmwaffel 实测烤肉味棉花糖 5.35 欧判甜腻怪味不建议 Ria26WZBfc4）；0 个无字幕；3 个剔除（X8wW0TwuZ_c 摩洛哥语宗教说教"屋顶晾晒衣物" #temu 纯引流、WFoRLY_EngU 僧伽罗语斯里兰卡时政播客 "Temu Version"=山寨梗词、PaLl9CRUcc0 美国时政剪辑 "Temu Obama"=政客外号梗词）。
- push 流程：第 19 天首次 rebase 顺利——stash 后 pull --rebase fast-forward（远端 Actions 提交 1302fa1）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（57 在页）。
- **第 13 次抓到 Actions 降级**：昨日 AI 视频 dV0UAd6kHy4（More Aj TikTok Shop vs Temu 对决）被远端基底降回 description，已从 inbox/youtube-2026-10-15.json 取回整条恢复，ai 回到 45。历史噪声零混入（本次 22 条重点噪声清单全不在页）。
- 提交 817d54e 推送成功（连带 memory 与 reports 文件）。最终核验：57 视频、45 个 summarySource=ai 全带 aiSummary、今日 5 条全在页、昨日 8 条无降级。
- 临时脚本（写回+恢复，均含 videoId 断言）已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261016 保留。

## 2026-10-15 08:30
- 抓取成功：95 候选 → 8 视频全带字幕，inbox/youtube-2026-10-15.json。
- AI 处理：8 个 AI 总结+标题热评翻译（英语 More Aj TikTok Shop vs Temu 商品对决（35 英镑思乐冰机/榨汁机 A 级、Temu 汉堡架 D 级）dV0UAd6kHy4 / 英语 JOE CLIPPER Joe Bart 直播剪辑观众投票买猎奇 Temu 商品 faF5S0e5NGQ / 英语 Joe Bart 4.5 小时直播回放（26:08-1:46 Temu 挑选环节）xsIyvLk_ZAE——连续第 2 天 / 德语 Klengan 调查视频：欧盟因婴儿玩具含毒罚 2 亿欧、防晒霜 SPF<1、46 万包裹/日无人抽检 A6FWUflgpdE / 阿语 Sara's Makeup Temu 服饰开箱几乎全军覆没+SE10 优惠码植入 57S_cfkCTT0 / 英语 The Ginger Fisherman Temu 5 节旅行竿钓上 8 磅 15 盎司巴赫鱼+khj2796 优惠码 eZuRQsuBkWw / 阿塞拜疆语 Tacir 家庭 vlog 接发美甲+Temu 衣物麦克风开箱 xX4tPEUwbNU / 德语 Sturmwaffel 棉花糖"鸡块"三种口感纯糖判灾难级 fPCfzDSPoXc）；0 个无字幕；0 个剔除（8 条均与 Temu 相关）。
- push 流程：先 stash 后 pull --rebase 顺利 fast-forward（远端 Actions f0828b0），stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（69 在页）。
- **第 12 次抓到 Actions 问题**：远端基底带回 2 条昨日已剔噪声（lik2iCqzVjs 阿语摩洛哥婚姻故事 / yVq9ppQeGD8 "Zack D Films From Temu" 山寨梗词），且昨日 AI 视频 GgoSemqgyns（More WillNE Temu 奢侈品实测）被降回 description 丢 aiSummary。已打补丁：剔除 2 噪声 + 从 inbox/youtube-2026-10-14.json 取回整条恢复，67 在页。
- 提交 97f6550 推送成功（连带 4 个已暂存的 memory 文件，与往日一致）。最终核验：67 视频、52 个 summarySource=ai 全带 aiSummary、今日 8 条全在页、17 条重点噪声零混入。
- 临时脚本（写回+补丁，均含条目数/videoId 断言）已删除；scripts/ 与 .env.local 未动。

## 2026-10-13 08:30
- 抓取成功：94 候选 → 8 视频全带字幕，inbox/youtube-2026-10-13.json。
- AI 处理：7 个 AI 总结+标题热评翻译（日语おーがすと SHEIN vs Temu 穿搭对决 bGeMBdiUXqw——连续第 2 天 / 德语 Mohi Toys Amazon vs Temu 玩具对比本集 Temu 全胜 CPFa2_oa-Ls / 英语 Ina Yu Temu 买最便宜国行 PS5 自己破解锁区+加装 1TB 固态 opOBQR49Z2U / 德语 Sturmwaffel Temu 新食品实测判灾难级（波兰 Milka 棉花糖疑走私货）cZUi-c2duVI——连续第 2 天 / 英语 More WillNE 团队实测 Temu 奢侈品（梵克雅宝风格手链/金扑克/6 英尺狮子像）GgoSemqgyns / 德语 Sturmwaffel 弹射式开瓶器 1.52 欧实测差评 hgXygJ4E6kY——连续第 3 天 / 阿尔巴尼亚语 Noraafitt 万圣节带货优惠码 kev5423 x_AT0ctikNI——连续第 2 天）；0 个无字幕；1 个剔除（A7yGA-VTRbI 3.7 小时日语闲聊直播，仅标题顺带提一句"TAKAHIRO 穿 Temu 衣服"，正文与 Temu 无关）。
- push 流程：index.html 未暂存导致 pull --rebase 拒绝 → 先 stash 后 rebase fast-forward（远端有 Actions 10-12 21:42 UTC 提交 588d519）→ stash pop 时 index.html 冲突 → 按预案 checkout HEAD 取远端干净基底 + reset → 重跑 update_youtube.py（70 在页）→ 提交 20c9eb1 推送成功 → 丢弃失效 stash。
- 核验：70 视频、53 个 ai 全带 aiSummary、今日 7 条全在页（5 条 fetchedAt 保留昨日首抓日期属正常）、昨日修复 3 条（jiOqAB7HltM/h_7MbIGnayk/q7oRfSaL6f4）完好、8 条重点噪声零混入。
- 临时脚本已删除（写回脚本含条目数/videoId 集合/ai 数量断言）；scripts/ 与 .env.local 未动。

## 2026-10-12 08:30
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-10-12.json。
- AI 处理：7 个 AI 总结+标题热评翻译（日语おーがすと SHEIN vs Temu 穿搭对决 bGeMBdiUXqw / 德语 Sturmwaffel 垃圾袋提手 zOyxpgVVerk / 德语 Sturmwaffel Temu 新食品实测 cZUi-c2duVI / 德语 Sturmwaffel 多功能咖啡杯套 A2CWtlDUQ7A（连续第 2 天） / 德语 Sturmwaffel 弹射式开瓶器 hgXygJ4E6kY / 英语 Denki 数码开箱（含 450 美元可骑行行李箱）hi361S3cHOI / 阿语 Noraafitt 万圣节带货 x_AT0ctikNI）；0 个无字幕；1 个剔除（P8K2lvuabxM 波语 "7 MINUT TEMU"="7 分钟前"王室八卦，词形巧合）。
- rebase 第 17 天首次无冲突：本地仅落后远端一个 Actions 提交（cf99286）无分叉，先 stash .workbuddy memory 再 pull --rebase 即 fast-forward（stash 是因为 memory.md 为 tracked 修改，会阻止 rebase）。
- 合并 68 视频在页。核验：50 个 ai 全带 aiSummary、今日 7 条在页、昨日 7 条无降级、历史噪声零混入。注意 TnvXELThO4w 是 10-09 正经 AI 视频，不是噪声（本次核验清单误标过）。
- 提交 9337fc5 推送成功。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-11 08:30
- 抓取成功：97 候选 → 8 视频全带字幕，inbox/youtube-2026-10-11.json。
- AI 处理：7 个 AI 总结+标题热评翻译（德语 Sturmwaffel 切面包板 3/5 分 DJUcmfE4qrs——连续第 2 天同条 / 阿塞拜疆语 AYKA 14 回应恶评 vlog+123 马纳特擦窗机器人 ZSAZCjdq5l0——连续第 2 天同条 / 英语主播 Mega Temu 服装试穿直播剪辑 jI1aBtRSpSQ，内容成人化已如实注明 / 德语 Sturmwaffel 玉米热狗机 37.60 欧判 5/10 6mlYu40r9_0 / 日语都市传说"Temu 卖被诅咒的盗版《我的世界》"xO7oa1XJ_MQ，娱乐演绎已如实注明 / 英语 NerdECrafter Temu 假万圣节捏捏乐对比 JKmDb-0iras，假货质感意外不错、字幕为阿语自动译文 / 德语 Sturmwaffel 1.29 欧咖啡杯套判 1/5 A2CWtlDUQ7A）；0 个无字幕；1 个剔除（S6eD8KhE89w "TEMU MK" 街球 1v1，连续第 2 天同条）。
- rebase 第 16 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261011 → reset --hard 到远端 d858014（Actions 10-10 17:45 UTC）→ 重跑 update_youtube.py（67 在页）。
- **第 10 次抓到 Actions 带回历史噪声**：Ii9LrghHMSM（印尼语时政直播）再次被远端基底带回，剔除补丁后 66 在页。**第 10 次抓到 Actions 降级**：_xmQWD8CD98（Temu 翻车合集第 1 部分）被降回 description，已从备份分支取回整条恢复，ai 回到 47。
- 提交 3ccc7fe 推送成功。最终核验：66 视频、47 个 summarySource=ai 全带 aiSummary、今日 7 条全在页、备份 diff 零降级、16 条重点噪声零混入。
- 临时脚本已删除（写回脚本含条目数与 videoId 集合 assert）；scripts/ 与 .env.local 未动。备份分支 backup/main-20261011 保留。

## 2026-10-09 08:30
- 抓取成功：97 候选 → 8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-09.json。
- AI 处理：5 个 AI 总结+标题热评翻译（罗马尼亚语 Bogdan IBMFamily 10 列伊小商品实测 kkHltZqxFbU——连续第 3 天同条，正常重处理 / 德语 Sturmwaffel 厨房小工具吐槽 EE5YZq0-ZAE，芒果切果器 8.28 欧被判不值 / 阿塞拜疆语 AYKA 14 Temu 七层木质鞋架 VFLkGOCO-RA——连续第 3 天同条 / 英语 Katie Roams Temu 迷彩帐篷野外过夜 TnvXELThO4w——弄丢炉头转接头只吃麦丽素哭了 25 分钟，字幕为阿语自动译文 / 日语 USB 优盘 20 支批量购 vv6dyLyTUiA，带 #PR 植入、优盘无容量虚标，如实注明）；1 个无字幕仅翻译（克罗地亚语 ZOV PRIREODE 秋季鞋裙开箱 TJTY_W5mtUQ）；2 个剔除（LROBGBZXj5s "TEMU SOLO LEVELING"=Solo Leveling 山寨动漫吐槽、Temu 为山寨梗词 / Ii9LrghHMSM 印尼语时政直播，temu=印尼语"会面"指 Prabowo 与 Jokowi 会面）。
- rebase 第 14 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261009 → reset --hard 到远端 fc05186（Actions 10-08 19:15 UTC）→ 重跑 update_youtube.py（65 视频在页）。远端基底本就含昨日 AI 数据，无降级需修复，历史噪声零混入。
- 提交 d432a04 推送成功。最终核验：65 视频、47 个 summarySource=ai 全带 aiSummary、今日 6 条全部在页且来源正确、9 条重点历史噪声零混入。
- 临时脚本已删除（写回脚本含 assert 条目数与 videoId 集合不变）；scripts/ 与 .env.local 未动。备份分支 backup/main-20261009 保留。

## 2026-10-08 08:30
- 抓取成功：94 候选 → 8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-08.json。
- AI 处理：6 个 AI 总结+标题热评翻译（罗马尼亚语 Bogdan IBMFamily 10 列伊小商品实测 kkHltZqxFbU / 阿塞拜疆语 AYKA 14 Temu 手机壳包裹 X43Erz10Do8——连续第 2 天同条，正常重处理 / 阿塞拜疆语 AYKA 14 Temu 七层木质鞋架 VFLkGOCO-RA / 德语 Sturmwaffel 厨房小工具吐槽 EE5YZq0-ZAE / 英语 Katie Roams Temu 迷彩帐篷野外过夜 TnvXELThO4w——冷凝水严重判不推荐，字幕为阿语自动译文 / 阿尔巴尼亚语 Temu 假牙饰挑战 Jxly_HLNsag）；1 个无字幕仅翻译（英语 Dope As Yola "Testing 420 Products"，年龄限制降级，420=大麻周边专区 -W7c4JkSA7k）；1 个剔除（naWuGbACsss 西语 Roblox "Dannita de Temu" 山寨梗词短剧，同 10-06 的 XpjArY648PI 类）。
- **本次翻车与自救（重要教训）**：首版临时 AI 脚本漏写 `new_videos.append(v)`（非 exclude 分支只改不存），inbox JSON 被写成只剩 1 条 exclude，且首跑 update_youtube.py 报「61 在页/新增 0」被误读为正常。识别方法：merge 输出「新增/更新 0」+页面缺今日 videoId+grep videoId 计数对不上=上游 JSON 残缺导致循环静默跳过。自救：重跑 fetch（同 8 条）→ 修正脚本重放 → 合并 68 在页。**今后写回类临时脚本必须 assert 条目数不变。**
- rebase 第 13 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261008 → reset --hard 到远端 be15d0f（Actions 10-07 19:19 UTC）→ 重跑 update_youtube.py（68 视频在页）。
- 提交 3eb0b18 推送成功。最终核验：68 视频、52 个 summarySource=ai 全带 aiSummary、今日 7 条全部在页且来源正确、19 条历史噪声零混入、昨日 8 条逐条 diff 无降级（X43Erz10Do8 今日重处理刷新文本属预期）。6 条 fetchedAt≤09-27 的旧视频按 10 天保留窗口自然过期出页。
- 临时脚本与临时文件已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261008 保留。

## 2026-10-07 08:30
- 抓取成功：96 候选 → 8 视频（6 带字幕、2 降级描述），inbox/youtube-2026-10-07.json。
- AI 处理：4 个 AI 总结+标题热评翻译（阿塞拜疆语 AYKA 14 居家 vlog——Temu 手机壳 3-5 马纳特实测 X43Erz10Do8 / 英语情感故事"31 美元 Temu 求婚戒指"JpBa6dABzAI——评论区指出疑似 AI 生成剧情，如实注明 / 乌克兰语 ELENA_KISS 上学好物开箱 d5Awt1IdSnw——连续第 2 天同条，英语自动译文 / 俄语 OSIA 居家 vlog 罗马单身派对+新家具+Temu 足球袜 J4UTyNY4U3o）；2 个无字幕仅翻译（英语 ASMR Lisandra 捏捏乐打分 1pRaG1rIUbw / 塞尔维亚语 Milica&Barbara Temu 购物分享 R2ImfKqrJx4）；2 个剔除（J7N6du3HdJQ 摩洛哥宗教说教 #temu 纯引流 / UJ3lrHn0BqQ 波语 "2,5 roku temu" 词形巧合的金属探测器寻宝视频）。
- rebase 第 12 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261007 → reset --hard 到远端 22899d0（Actions 10-06 18:53 UTC）→ 重跑 update_youtube.py（68 视频在页）。
- **第 7 次抓到 Actions 带回历史噪声**：XpjArY648PI（西语 Roblox 假冒诈骗短剧）被远端基底带回，再次以 exclude 条目剔除，最终 67 视频在页。昨日 7 条 AI 视频本次完好无降级。
- 提交 7c4a0da 推送成功。最终核验：67 视频、51 个 summarySource=ai 全带 aiSummary、标记零不一致、噪声零混入。
- 临时脚本与临时文件已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261007 保留。

## 2026-10-06 08:30
- 抓取成功：94 候选 → 8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-06.json。
- AI 处理：4 个 AI 总结+标题热评翻译（德语 Torben Platzer 实测 Temu AI 小玩意——1033 欧 9 件含 3D 打印机/机器狗，结论"蹭 AI 的含金量极低"，字幕为英语 NszDvQEHQ5w / 英语家庭 Temu 购物翻车搞笑短视频 1-6617ujgcs（阿语自动译文，如实注明娱乐短剧）/ 乌克兰语 ELENA_KISS"上学好物"开箱 d5Awt1IdSnw（英语自动译文，博主提及因战乱无法回国过万圣节）/ 波语 Muffinaart 实测贵价商品 S545-gfOBIs——Temu 波兰本地仓三天到货）；1 个无字幕仅翻译（克罗地亚语 ArtDaNova 秋季开箱 ftHT4Qeh5vg，描述带 100 欧优惠券码 kfp3647 属联盟带货）；3 个剔除（XpjArY648PI 西语"我频道的 Temu 版本"=山寨梗词实为 Roblox 假冒诈骗短剧 / 7h6KFkysZyw 阿语摩洛哥荒诞伦理故事 #temu 引流 / 95zxcL-_3GU 波语 "POMOGŁEM TEMU FACETOWI" 中 temu 为指示代词词形巧合）。
- rebase 第 11 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261006 → reset --hard 到远端 2f44b34（Actions 10-05 21:05 UTC）→ 重跑 update_youtube.py（65 视频在页，远端基底比本地多 1 条）→ 单次提交 adda339 推送成功。
- 最终核验通过：65 视频、52 个 summarySource=ai 全带 aiSummary、昨日/前日 12 条 AI 视频全部完好无降级、17 条历史噪声零混入。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261006 保留。

## 2026-10-04 08:30
- 抓取成功：8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-04.json。
- AI 处理：7 个 AI 总结+标题热评翻译（印地转写英语"amir from temu"配送员搞笑短剧 VIp4XYMw0nE，与昨日同条正常重处理 / 法语 Tibo 俯卧撑板差评 2/10 k7KHVevAz-w / 英语 1星vs5星商品对比 Wk_0qmhes7I（transcript 为阿语自动译文）/ 乌克兰语 20 件厨房用品 goFKBEVnMXE（昨日同条）/ 英语 $1000 充气帐篷生存挑战 0Kntn7OYT8Y（阿语自动译文）/ 法语 Tibo 俯卧撑支架好评 7/10 1JrjDnZWCg8 / 西语优惠码带货开箱 qGKVHlXHpBY，如实注明为联盟带货非中立测评）；1 个无字幕仅翻译（日语生ジェラート吃播 5YbePSTahbM）；0 个剔除（今日 8 条均为 Temu 相关）。
- rebase 第 9 天连冲突，abort 重试（即首次尝试）仍冲突。沿用重建方案：backup/main-20261004 → reset --hard 到远端 f495f1a → 重跑 update_youtube.py（61 视频在页）→ 单次提交 3ab5c8e 推送成功。
- **第 5 次抓到 Actions 降级**：昨日 AI 视频 vfDOv2zCL-s（Temu 改装福特嘉年华收官集）被云端 Actions 17:11 UTC 那轮降回 description。已从 backup/main-20261003 取回整条恢复；同时昨日已剔除的噪声 5onNmbtq5Uo（阿语突尼斯少女故事 #temu 引流）又被云端抓回，已再次移除。
- **脚本教训**：json.JSONDecoder().raw_decode(html[i:]) 返回的 end 是子串内偏移，取 JSON 必须用 html[i:i+end] 而非 html[i:end]（后者在 end<i 时得到空串导致 JSONDecodeError）。首版修复脚本因此报错，未写坏文件，改正后通过。
- 最终核验通过：60 视频、47 个 summarySource=ai 全带 aiSummary、标记零不一致、噪声零混入。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261004 保留。

## 2026-10-03 08:30
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-10-03.json。
- AI 处理：7 个 AI 总结+标题热评翻译（英语 "amir from temu" 印度外卖员搞笑短剧 VIp4XYMw0nE——Temu 为梗设但整体围绕 Temu 配送员，保留并如实注明是娱乐短剧 / 阿塞拜疆语 400 马纳特包裹 3ZmoMQUUQRs / 英语 $200 压缩沙发三天回访 GW7ktkQAt3o / 英语 Temu 改装福特嘉年华收官集 vfDOv2zCL-s / 波兰语数码小件实测+关税讲解 pVibmRyTXc4 / 英语 Badbishlily 最怪商品开箱 3mROJj4VBUA / 乌克兰语 20 件厨房用品"厨房还是垃圾桶" goFKBEVnMXE）；1 个剔除（5onNmbtq5Uo 阿语突尼斯少女案件故事，#temu 纯引流标签）。
- rebase 第 8 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261003 → reset --hard 到远端 5924db0 → 重跑 update_youtube.py → 单次提交 c31840b 推送成功。
- **又抓到 Actions 降级**：昨日 AI 视频 i0JtDOaeoLI（Temu 思域赛道实测）被 Actions 凌晨刷新降回 transcript——云端 Actions 在本地 fix（96dbc96）之后又跑了一轮。已从备份分支取回整条补回；同时 neJAWdLViAk（COD 皮肤梗）又被云端抓回，已再次移除。fix 提交 6ca75ac 推送成功。
- **核验脚本教训**：minified 单行 YOUTUBE_DATA 后面紧跟 `;/* <<<YOUTUBE_DATA_END>>> */`，正则 `\{.*?\});\s*\n` 会在 JSON 真实结尾匹配不上（`}` 后是 `;` 再是 `/` 不是换行），越过 JSON 一直吞到页面后面第一个 `});\n`，导致 json.loads "Extra data" 假报错。核验应改用 json.JSONDecoder().raw_decode（从 "const YOUTUBE_DATA = " 之后解析，raw_decode 返回真实结束位置）。文件本身无损，diff 里 5002 行删除只是 pretty→minified。
- 最终核验通过：72 视频、46 个 summarySource=ai 全带 aiSummary、标记零不一致、三个历史噪声（5onNmbtq5Uo/EbP/neJAWdLViAk）均不在页。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261003 保留。

## 2026-10-02 08:30
- 抓取成功：8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-02.json。
- AI 处理：6 个 AI 总结+标题热评翻译（英语 Temu 思域赛道实测 i0JtDOaeoLI——transcript 是孟加拉语自动译文但内容完整 / 韩语主播 Temu 广告开箱 2bAfrvVoh0I / 阿语 Temu 和面机整蛊妈妈 uSLG7dhAmJA（连续第 3 天被抓回，正常重处理）/ 阿塞拜疆语 400 马纳特包裹 3ZmoMQUUQRs / 波兰语爆款实测 4RApBIZcMvc / 西语摩托尾箱包对比 Amazon D9GyGgtcMRI）；1 个无字幕仅翻译（日语巧克力 ASMR woH8ikyrdvo，连续第 3 天）；1 个剔除（neJAWdLViAk COD Mobile"Temu Ghost"皮肤视频，Temu 纯梗词，同昨日"TEMU GTA 6"性质）。
- rebase 第 7 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261002 → reset --hard 到远端 f303109 → 重跑 update_youtube.py → 单次提交 92075b8 推送成功。
- 核验通过：71 视频、36 个 summarySource=ai 全带 aiSummary、标记零不一致（今日新增 6 个；历史重点 VUZEfG0ebbE / 127AeMh2DFY / PdLEnJlxLEA 完整，EbP 与 neJAWdLViAk 均不在页）。
- 核验脚本注意：YOUTUBE_DATA 是 `const YOUTUBE_DATA = {...}` 对象（含 videos 字段），不是裸数组，正则要按对象解析。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261002 保留。

## 2026-10-01 08:30
- 抓取成功：8 视频（6 带字幕、2 降级描述），inbox/youtube-2026-10-01.json。
- AI 处理：5 个 AI 总结+标题热评翻译（罗马尼亚语摩托护具实测重抓 127AeMh2DFY / 西语 Temu 网红空调开箱 PdLEnJlxLEA / 韩语主播 Temu 广告开箱 2bAfrvVoh0I / 阿语 Temu 和面机整蛊妈妈 uSLG7dhAmJA / 波兰语 Temu 爆款实测 4RApBIZcMvc）；2 个无字幕仅翻译（Tibo 法语健身器材快评 QbPSlaOOdN8 / 日语巧克力 ASMR woH8ikyrdvo）；1 个剔除（EbP-k9kfqBE 印尼语 "temu kangen"=重逢闲聊，昨日已剔，今日又被抓回）。
- rebase 第 6 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261001 → reset --hard 到远端 668d0b9 → 重跑 update_youtube.py → 单次提交 fd85f71 推送成功。
- **第 3 次抓到 Actions 降级**：远端基底把 VUZEfG0ebbE（Temu 食材做菜）从 ai 降回 description、中文标题和 aiSummary 全丢。已从备份分支取回整条补回，fix 提交 58d25ef 推送成功。
- 核验通过：69 视频、32 个 summarySource=ai 全带 aiSummary、标记零不一致、EbP 已不在页。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261001 保留。
- 注意：rebase 前必须先 commit（工作区有未暂存 index.html 会直接拒绝 rebase），本次又验证了一遍。

## 2026-09-30 08:30
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-09-30.json。
- AI 处理：5 个 AI 总结+标题热评翻译（孟加拉语 $1800 越野摩托开箱 XZYcGyG0W5c / 英语 Tibo 倒挂靴+弓形按摩棒 rMzBiMlb72A / 罗马尼亚语摩托护具实测 127AeMh2DFY / 西语捏捏乐带货 2TDl3AbBhoQ / 捷克语一星差评商品实测 5t__8fYvw5I）；3 个剔除（CQmcyB9p31c 西语 "El Payaso de Temu"=山寨梗词实为麦当劳小丑故事、EbP-k9kfqBE 印尼语 "temu kangen"=重逢闲聊、wU1-6bneE1k 摩洛哥出租车故事 #temu 引流）。
- rebase 第 5 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20260930 → reset --hard 到远端 6036bb6 → 重跑 update_youtube.py → 单次提交 b2a986a 推送成功。
- **再次抓到 Actions 降级**：远端基底丢失昨日 AI 视频 4rVBHMnsHgQ（德国 0 欧捏捏乐），已从备份分支取回补回，fix 提交 94b94df 推送成功。本次补回时顺带把 YOUTUBE_DATA 压缩为单行 minified（内容不变，页面少 3800 行）。
- 核验通过：59 视频、27 个 summarySource=ai 全带 aiSummary、标记零不一致（今日新增 5 个，历史 22 个完整）。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20260930 保留。

## 2026-09-29 08:30
- 抓取成功：99 候选 → 8 视频全带字幕，inbox/youtube-2026-09-29.json。
- AI 处理：7 个 AI 总结+标题热评翻译（法语 Tibo 健身小件快评 0fPjzG-fsyQ / 英语 1星vs5星实测 CGQ1uHMl96Q / 英语 Temu 充气帐篷风暴实测 g5tRqPQ0Or0 / 德语 0 元捏捏乐带货 4rVBHMnsHgQ / 孟加拉语 $1800 越野摩托开箱 XZYcGyG0W5c / 法语 Tibo 呼啦圈+杠铃护角 BiToIuubmes / 英语 Tibo 倒挂靴+弓形按摩棒 rMzBiMlb72A）；1 个剔除（CQmcyB9p31c 西语 "El Payaso de Temu"——"Temu 小丑"=廉价山寨梗词，实为麦克唐纳小丑恐怖故事）。
- rebase 第 4 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20260929 → reset --hard 到远端 5ee8e0a → 重跑 update_youtube.py → 单次提交 e2ac3a1 推送成功。
- 核验通过：56 视频、24 个 summarySource=ai 全带 aiSummary、标记零不一致（今日新增 7 个，历史 17 个无丢失）。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20260929 保留。

## 2026-09-28 08:30
- 抓取成功：94 候选 → 8 视频全带字幕，inbox/youtube-2026-09-28.json。
- AI 处理：7 个 AI 总结+标题热评翻译（法语 Tibo 健身小件快评 0fPjzG-fsyQ / 英语 1星vs5星实测 CGQ1uHMl96Q / 英语 $200 压缩沙发 BqKAb8H9Syc / 英语 Temu 充气帐篷风暴实测 g5tRqPQ0Or0 / 法语 Tibo 呼啦圈+护角 BiToIuubmes / 僧伽罗语时隔一年开箱 rEEGeojYdjU / 阿塞拜疆语开箱 TC5vk83ehS4）；1 个剔除（Vz22V6HLy6o 印尼语古装剧解说，temu=印尼语"找到"，非平台）。
- rebase 第 3 天连冲突（本地 fe45e79 vs 远端 9708139），abort 重试仍冲突。沿用重建方案：backup/main-20260928 → reset --hard 到远端 → 重跑 update_youtube.py（51 视频在页）→ 单次提交 1032403 推送成功。
- 核验通过：解析 YOUTUBE_DATA，51 视频、21 个 summarySource=ai 全带 aiSummary、标记零不一致（今日新增 7 个）。
- 临时脚本已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20260928 保留。

## 2026-09-27 08:30
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-09-27.json。
- AI 处理：5 个 AI 总结+标题热评翻译（英语猎奇数码测评 yQIiuhYTD6c / 僧伽罗语手机壳开箱 rEEGeojYdjU / 孟加拉语捏捏乐带货 AbqubLeXVuo / 西语 Temu 假 iPhone 翻车 Rm1Kl9-v8Pc / 意语 100 欧爆款开箱 Q0v1sM3WmjM）；3 个剔除（DbZrtKbb1ro "Temu Supercar"=劣质车调侃昵称实为超跑维修、zJoks4O0G1I 波语 GTA6 典藏版与 09-26 同条、RwN8VbmEE88 阿语伦理故事 #temu 引流）。
- **rebase 又冲突**（本地 21e44d7 vs 远端 Actions 566565b），abort 重试一次仍冲突。直接沿用重建方案：backup/main-20260927 → reset --hard 到远端 → 重跑 update_youtube.py（41 视频在页）→ 单次提交 cfccbb9 推送成功。
- **核验发现 2 个历史 AI 视频被 Actions 降级**：E9iiFEykA3M（£1000 开箱）、yzBXRezNa7w（泳池神器）aiSummary 和中文标题完好但 summarySource 变回 transcript——再次证实 Actions 保护逻辑不可靠。已在本次提交中把标记修回 ai。今后每次重建基底后都要解析 YOUTUBE_DATA 逐条核对 summarySource 与 aiSummary 一致性（不能只数 aiSummary 数量）。
- 最终：页面 41 视频、14 个 aiSummary（source 标记全部一致）。临时脚本均已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20260927 保留。

## 2026-09-26 08:30
- 抓取成功：8 视频（7 带字幕），inbox/youtube-2026-09-26.json。
- AI 处理：3 个 AI 总结+标题热评翻译（俄语 BANARU 装修开箱+搭菜畦 sx3CGofrc4A / 希伯来语泳池用品测评 ywE8595N0F8 / 西语 Temu 拟人讽刺短剧 vr3GDuL1dj4）；1 个无字幕仅翻译（英语 ASMR 捏捏乐 sh_F8m6Oj6E）；4 个剔除（XEOORQGckI4 "Temu Zack D. Films"=山寨梗词、UxI_qslTiEY 阿语励志故事纯 #temu 引流、zJoks4O0G1I 波语 GTA6 典藏版 "z TEMU"=劣质代名词、CdW4Jn3KJg4 波语 "temu chłopcu"=指示代词巧合）。
- **push 又遇 rebase 死结**（同昨日）：本地提交与远端 Actions 在 index.html 冲突，abort 重试一次无效。直接沿用昨日验证过的重建方案：备份分支 backup/main-20260926 → reset --hard 到远端 673d50b → 重跑 update_youtube.py（inbox 被 gitignore，数据无损）→ 单次提交 889db7d 推送成功。注意：git add/commit 要放在 pull --rebase 之前（工作区有未暂存的 index.html 会导致 rebase 直接拒绝）。
- **发现并修复云端 Actions 的保护漏洞**：远端基底上昨日 AI 视频 lu5f9dJJnhs（捏捏乐带货 kou4989）被 Actions 夜间刷新降级回 description、aiSummary 丢失——说明 Actions 保护逻辑并非完全可靠。已从昨日 inbox 文件取回 AI 文本补回页面，提交 86e6e25 推送成功。今后重建基底后应核对上一日 AI 视频是否完整。
- 最终：页面 33 视频、11 个 aiSummary（逐视频核验通过）。临时脚本均已删除；scripts/ 与 .env.local 未动。

## 2026-09-25 08:30
- 抓取成功：96 候选 → 8 视频全带字幕，inbox/youtube-2026-09-25.json。
- AI 处理：6 个 AI 总结+标题热评翻译（捏捏乐带货 kou4989 / 西语假金条翻车 / 阿塞拜疆秋季服装开箱 / 泰卢固语 0 元购推广 / 俄语 Temu 开箱+施工 / 希伯来语泳池用品测评）；2 个剔除（U59LwDHDB-E 律师反应视频、5hKSjl39voM "TEMU GTA 6"——Temu 仅作梗词，内容与平台无关）。
- **解决历史 rebase 死结**：昨日遗留 3 个未推送本地提交（7f5c0cc/96a049b/4ab6ec1）与远端 Actions 在 index.html 确定性冲突，盲目 abort 重试无解。改用重建方案：建备份分支 backup/main-20260925 + 备份 inbox 到 /tmp → reset --hard 到远端 502d81b → 依次重跑 update_youtube.py（09-24 文件、09-25 文件、80rkfUrOVMc 剔除补丁）→ 一次提交 74c89ef 推送成功。inbox 未被 git 跟踪（.gitignore），reset 不影响数据源。
- 经验：update_youtube.py 处理 exclude 条目是直接从页面删除视频（不是写 exclude 标记）；云端 Actions 的保护逻辑只保留页面里已有的 aiSummary，所以拿远端做基底重跑 inbox 合并可无损恢复 AI 总结。
- 最终：页面 27 视频、10 处 aiSummary（4 历史+6 今日）。备份分支 backup/main-20260925 保留，确认无虞后可删。

## 2026-09-24 08:30
- 抓取成功：95 候选 → 8 视频，inbox/youtube-2026-09-24.json（6 个带字幕）。
- AI 处理：6 个 AI 总结（写入 aiSummary、summarySource=ai、标题+热评翻译）；2 个剔除（7cfI_KyhOBg 阿语家庭伦理故事 #temu 引流、80rkfUrOVMc 波语 "temu"=之前的词形巧合）。
- 合并成功：update_youtube.py 报 21 视频在页。
- **push 失败**：git pull --rebase 与远端 900a152（Actions "chore: 刷新数据 2026-09-23 17:50 UTC"）在 index.html 冲突，abort 重试一次仍冲突，按预案放弃 push。本地提交 7f5c0cc 未推送，留在 main 上，下次运行 rebase 前需先解决。
- 备注：临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-10-05 08:30
- 抓取成功：97 候选 → 8 视频（7 带字幕、1 降级描述），inbox/youtube-2026-10-05.json。详情拉取时代理 503 一次但重试后正常。
- AI 处理：7 个 AI 总结+标题热评翻译（英语 Gary Martin 实测 Temu 三支 60 度挖起杆——PXG 仿款最好 Titleist 仿款最弱 s9PO608eDpQ，字幕为阿语自动译文 / 俄语 ZARA+COS 等购物分享（Temu 仅红色泳衣一件单品，如实注明）eaaoWadQibk / 英语 JazzTech USB 检测仪汇总评测 z7clh1L4V3w（阿语自动译文）/ 阿语捏捏乐开箱 RI3VOj98nPU（brieffnews 联盟带货账号、标题带优惠码 ALR741870，如实注明）/ 英语 Clare Walch 十月大采购含沙发评测 R9naMlDSQ0Q / 英语 Temu 宣传小剧+防钓鱼科普 V-MZjGINhD8（如实注明是宣传短剧）/ 英语 Dean Harding £127 Yamahero P790 仿款铁杆开箱 _MzdoBZ7Xqw）；1 个无字幕仅翻译（乌尔都语低质 haul 短视频 gyhP6YoDGrk，标题是求订阅引流但内容确为 Temu 服装开箱，保留）；0 个剔除（今日 8 条均与 Temu 相关）。
- rebase 第 10 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261005 → reset --hard 到远端 96d04fe → 重跑 update_youtube.py → 单次提交 13a0d8b 推送成功。
- **第 6 次抓到 Actions 降级，且一次降了 5 条**：昨日 AI 视频 Wk_0qmhes7I / 0Kntn7OYT8Y / qGKVHlXHpBY / TI-Np0150no 被云端 Actions 17:25 UTC 那轮降回 description（TI-Np0150no 首轮核验清单漏查、二次全量比对才发现——核验必须拿昨日 inbox 全部条目逐条 diff，不能只查抽查清单）。已从 inbox/youtube-2026-10-04.json 取回整条恢复；同时历史噪声 UxI_qslTiEY（阿语励志故事引流）和 DbZrtKbb1ro（超跑维修）被远端基底带回，已再次剔除。fix 提交 1f42f24 推送成功。
- 最终核验通过：68 视频、54 个 summarySource=ai 全带 aiSummary、标记零不一致、昨日 8 条逐字段 diff 全一致、12 条历史噪声零混入。
- 临时脚本与临时文件已删除；scripts/ 与 .env.local 未动。备份分支 backup/main-20261005 保留。

## 2026-10-10 08:30
- 抓取成功：98 候选 → 8 视频全带字幕，inbox/youtube-2026-10-10.json。
- AI 处理：6 个 AI 总结+标题热评翻译（德语 Sturmwaffel 切面包板 3/5 分、刀卡塑料槽 13.81 欧 DJUcmfE4qrs / 日语 USB 优盘 20 支批量购 #PR 植入 vv6dyLyTUiA——连续第 2 天同条 / 法语 Tibo InShape Temu 走步机约 150 欧 9/10 高分 cRxxajisgL4 / 阿塞拜疆语 AYKA 14 回应恶评 vlog，标题称 Temu 买机器人但购物占比小 ZSAZCjdq5l0 / 德语 Sturmwaffel 芒果取肉器 8.28 欧判多余 GUFuzSDn9TQ / 英语游戏收藏博主 Temu 买 Switch 港版疑翻新机，字幕为孟加拉语自动译文 FoWeKBwtNzE）；0 个无字幕；2 个剔除（Ii9LrghHMSM 印尼语时政直播 temu=会面，连续第 2 天 / S6eD8KhE89w "TEMU MK" 街球 1v1，Temu 为山寨梗词）。
- rebase 第 15 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261010 → reset --hard 到远端 d7f4bed（Actions 10-09 18:46 UTC）→ 重跑 update_youtube.py（68 在页，远端基底多 1 条）。
- **第 8 次抓到 Actions 带回历史噪声**：LROBGBZXj5s（"TEMU SOLO LEVELING" 山寨梗词，昨日刚剔）被远端基底带回，已打剔除补丁移除，最终 67 视频在页。
- 提交 2df238a 推送成功。最终核验：67 视频、49 个 summarySource=ai 全带 aiSummary、今日 6 条全在页、昨日 5 条 AI 视频无降级、10 条重点噪声零混入。
- 临时脚本已删除（写回脚本含条目数与 videoId 集合 assert）；scripts/ 与 .env.local 未动。备份分支 backup/main-20261010 保留。

## 2026-10-14 08:30
- 抓取成功：97 候选 → 8 视频全带字幕，inbox/youtube-2026-10-14.json。
- AI 处理：6 个 AI 总结+标题热评翻译（英语 More WillNE 团队实测 Temu 奢侈品（梵克雅宝风格手链做工精致/金扑克噱头/6 英尺狮子像）GgoSemqgyns——连续第 3 天同条 / 德语 Mohi Toys Amazon vs Temu 玩具对比本集 Temu 全胜 CPFa2_oa-Ls——连续第 3 天 / 英语 Chris Slix 自述 Temu 买宾利车身套件翻车、尾部尺寸不对交 Chrome&Carbon 返工，累计花 10 万英镑 IzsGMxNIdac / 英语 Joe Bart 4.5 小时直播回放（26:08-1:46 为 Temu 推荐页挑选环节）xsIyvLk_ZAE / 捷克语 Vítek 零基础实测 Temu 最便宜渔具 3000 克朗钓上第一条鱼 _5STtQUHvC8 / 英语 Joe Bart 剪辑：观众投票买猎奇商品 faF5S0e5NGQ）；0 个无字幕；2 个剔除（lik2iCqzVjs 阿语摩洛哥婚姻伦理故事 #temu 纯引流 / yVq9ppQeGD8 "Zack D Films From Temu" 山寨梗词，同 09-26 XEOORQGckI4 先例）。
- rebase 第 18 天连冲突，abort 重试仍冲突。沿用重建方案：backup/main-20261014 → reset --hard 到远端 c025451（Actions 10-13 19:52 UTC）→ 重跑 update_youtube.py（69 在页）。
- **第 11 次抓到 Actions 带回历史噪声**：A7yGA-VTRbI（3.7 小时日语闲聊直播）再次被远端基底带回，剔除补丁后 68 在页。
- 提交 731fab4 推送成功。最终核验：68 视频、50 个 summarySource=ai 全带 aiSummary、今日 6 条全在页、20 条重点噪声零混入（A7yGA-VTRbI 已剔）。核对清单笔误提醒：昨日 Mohi Toys 正确 ID 是 CPFa2_oa-Ls、Noraafitt 视频是 x_AT0ctikNI（kev5423 是优惠码不是 videoId）。
- 临时脚本与临时补丁已删除（写回脚本含条目数/顺序/统计 assert）；scripts/ 与 .env.local 未动。备份分支 backup/main-20261014 保留。

## 2026-11-15 08:35
- 抓取成功：99 候选 → 8 视频全带字幕，inbox/youtube-2026-11-15.json。
- AI 处理：6 个 AI 总结+标题热评翻译（西语 Sophia Marchan 新用户零元购捏捏乐开箱：面包款有面包香整体惊喜，联盟带货、阿语自动转写字幕已注明 431qmc2CHOQ / 英语 TechSource 500 美元 Temu 电竞桌面装机，逐类挑最便宜不牺牲质量、品质好于预期、黑五券跨单叠加推广已注明 9YhU6-z8ZdA——连续第 2 天同条 / 法语 HugoDécrypte 每日新闻：头条 Shein/Temu 法国访问量下滑+欧盟监管环保社会争议，后续含 11·14 动员、乌入北约、美停飞、微软故障，Temu 为议题之一非测评已注明 o_Tu9RWe1As / 英语 Greg Doucette 点评 Jesse James West Temu 补剂实测，Cutler 等不会在 Temu 卖货见同名必假货、口服 L-肉碱需注射、GLP 走正规药房 AVjjUAlzew4——连续第 2 天 / 日语 60 秒短频试吃 Temu 生鲜：比预想甜肉质扎实腥味轻略有人工感，ASR 质量差已注明 pWenXZ58fJU——连续第 3 天 / 阿语优惠码 kff9652 工具带货：显微镜/点焊机/电烙铁/机械臂/电动螺丝刀/机械键盘/工具箱，热评拆穿需凑最低消费 CfPL4OpYRmU——连续第 2 天）；0 个无字幕；2 个剔除（9fDZN1D_c3U "Temu Steph Curry"=NBA 球员 Podziemski 山寨外号梗词纯篮球内容，连续第 3 天 / YdU5oGKMiSQ 哥伦比亚"山寨白宫"政治报道，Temu 为贬称梗词与平台无关）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 79e2a45）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（69 在页）。
- **昨日疑似噪声今日确认并剔除**：SUDq7QIX594（N1 BiH 波黑选举舞弊报道）被远端基底带回，核验标题"波黑temu选举舞弊"中 temu 为波语指示代词 "na tim izborima"（那些选举）机器翻译残留，与平台无关，exclude 补丁剔除后 68 在页。
- 提交 1640c66 推送成功（连带 3 个 staged memory 文件）。最终核验：68 视频、24 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 6 条全在页、昨日 AI 无降级、62 条重点噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。

## 2026-11-19 13:00
- 抓取成功（本日网络正常，仅 order=viewCount 搜索一次超时降级）：50 候选 → 8 视频全带字幕，inbox/youtube-2026-11-19.json。
- AI 处理：7 个 AI 总结+标题热评翻译（英语 Toasty Bros 290 美元 Temu"游戏本"实测：实为旧商务本配老 Quadro 级独显，跑堡垒之夜/求生之路跌破 30 帧、延迟大，结论名不副实 7JLhupTGtjY / 孟加拉语 78 秒捏捏乐 0 元码 KES8939 引流，热评拆穿盗用内容推虚假码已注明 leOWfexAdvQ / 阿语 CraftyGirl Temu 赞助圣诞采购开箱：300 美元黑五券包+药盒/毛衣/树状装饰，做工夸像 Hobby Lobby J9TnLfcd5zM / 英语 0 元购商品健身房议价挑战目标 100 美元翻倍达成约 200 美元，码 koe2545 FMJphFBYQFU / 西语 Wara Temu 免费赠品开箱：项链/瑞克莫蒂壳/转接器/刮舌器/PS 手柄套，引导新用户领码 FXQSYF4eP0Q / 西语圣诞充气雪人实测：标题带 Temu 但字幕实为 Mercado Libre 875 比索下单，蹭标签已注明 pYe4TCuG1OM / 阿语转写哥伦比亚 Temu 最便宜鞋 2.5 万比索 vs 亚马逊 6 万：Temu 款薄软无橡胶底像"变装拖鞋"、胶水味重拼写错误 New Fashion，亚马逊款有足弓支撑适合运动 kEjDn9ldrfc）；0 个无字幕；1 个剔除（kxDNpIdvtWE Levy Rincón 哥伦比亚全国大罢工政治评论，"tigre de Temu"为总统贬称梗词，内容是食品增值税抗议与 Temu 平台无关）。
- push 流程遇坑同 11-15：工作区 memory 文件未暂存挡住 rebase → stash push → pull fast-forward（远端 Actions 4feef5b，+261 行）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（77 在页，新增/更新 7 个）。
- 提交 a872cad 推送成功（连带 3 个 staged automation memory 文件）。临时脚本 /tmp/yt_ai_process_1119.py 已删除；scripts/ 与 .env.local 未动。

## 2026-11-24 08:44
- 抓取成功：97 候选 → 8 视频全带字幕，inbox/youtube-2026-11-24.json。
- AI 处理：6 个 AI 总结+标题热评翻译（德语 Sturmwaffel Temu 新食品实测：草莓味葵花籽香精味重、发现过期商品指出在德国违法、牧场蘸酱接近正宗美式 x9Qqj6sHNvc / 英语 Sam Pilgrim 14 件平价山地车配件：7 镑拖车绳好评、8.5 镑迷你打气筒应急用、100 镑券码联盟带货，阿语自动译文 Lhcp6qitvS0 / 英语 Justina 派对裙期待 vs 现实：24 欧金绣黑裙贴合但开衩偏高、整体偏正面，热评赞其以普通人身材对比 AI 模特，阿语自动译文 BwoPoOQzi-E / 西语 60 秒 BTS 粉丝 Temu 投影仪天花板投影带货短频 5Uslxk4TiDQ / 希腊语 Kakos Xamos 开箱：先吐槽税费 3→5 欧客服踢皮球一个月，后实测电动切菜刀/假胡子/真空泵/防风伞/篮球网兜+任天堂授权周边 hLBtHwHz_CE / 乌克兰语 #ad 冬裙试穿带货码 alc641826 解锁 4000₴ 券包，热评不买账，如实注明推广 S1N0-fn4xHM）；0 个无字幕；2 个剔除（n1vZqhMTxsI 西语 Roblox "BACKROOMS pero de TEMU (FAILROOMS)" 游戏实况山寨梗词，同 11-12 已剔 B7DG4r95oCk 性质 / YTtgpTVWuDo 蒙古语 GTA 风格游戏视频 "GTA VI ordered from Temu" 劣质山寨梗词，同 "TEMU GTA 6" 先例，ASR 乱码）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 20c7fa9）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（74 在页，新增/更新 7 个）。
- **修复 5 条历史 AI 条目缺中文标题**：bmSgnntcD3I（11-22 Ady Ursu 显示器带货）/ pnJqz-qaCb4（日语双 11 劣质品盘点）/ x8iYmHLbeOs（日语一番赏抓娃娃+Temu 展示柜）/ Gjl99XLVVDI（AYKA 14 新年礼物 vlog）/ ZeAU4A0HQ94（巴西葡语年末开箱）均带 aiSummary 但 title=原文（疑 Actions 基底带回旧版本），已按摘要补中文标题。
- 提交 d18ef1b 推送成功（连带 3 个 staged memory 文件）。最终核验：74 视频、54 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 6 条全在页、11-22 前日 AI 无降级、今日剔除 2 条与历史噪声清单（9fDZN1D_c3U/SUDq7QIX594/e-_Q7ojxX_c/YdU5oGKMiSQ/jE2w4jxhAXw/8dHbH48Aqwo/kxDNpIdvtWE/YurzaX1BCNo）零混入。临时脚本 /tmp/yt_ai_process_1124.py 已删除；scripts/ 与 .env.local 未动。

## 2026-11-22 08:39
- 抓取成功：99 候选 → 8 视频全带字幕，inbox/youtube-2026-11-22.json。
- AI 处理：7 个 AI 总结+标题热评翻译（英语 James Charles 用 Temu 最畅销化妆品画全脸——Temu 赞助+码 James300、NYX 妆前乳/气垫粉底好评、15 美元刷具套装超值但附带海绵差，阿语自动译文 axwpX_OTfzE / 英语 Grind Hard Plumbing Co 碎木机续测：最便宜机 6h22m 皮带脱轨报废、两倍价中国机钢材/液压/齿全面更好、4-5 千美元 vs 名牌 3.8 万判物有所值 j_4qcYAOD4g / 英语 FaZe Rug 只用 Temu 食材做海鲜煮：真有雪蟹腿+Kirkland 虾+海蜇头、一周到货、德文·布克评委桥段，孟加拉语自动译文 hK1Su-IKAL4 / 马拉雅拉姆语圣诞礼物带货码 kge6462 纯推广已注明 Za-4PrX-8Ag / 日语 1.2 万日元"日本制造 NEC"笔记本实为 2015 年 13 年前旧机：4GB 内存电池不充、被人提前配置、HDD 换 SSD 掩饰卡顿、Win11 疑固件 OEM 密钥激活违规，英语自动译文 wa6S8xI_ONE / 罗马尼亚语 Ady Ursu 电竞显示器 500 列伊券带货广告已注明 bmSgnntcD3I / 僧伽罗语 4 万卢比生日囤货：鞋 37/38、黑 T 恤面料好比本地便宜、末尾试穿 cn984jlvDBw）；0 个无字幕；1 个剔除（YurzaX1BCNo 西语 Juan Soto Ivars 时政评论"进步派恋爱界的 Temu"，Temu 为山寨比喻梗词与平台无关）。
- push 流程：stash -u 后 rebase fast-forward（远端 Actions 9c7a5c2，基底 67→67 平）→ stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（67 在页）。
- 提交 1c1c320 推送成功（连带 2 个 memory 文件）。最终核验：67 视频、50 个 ai 全带 aiSummary 与中文标题、标记零不一致、今日 7 条全在页、11-18/19/20/21 历史 AI 无降级、历史噪声（9fDZN1D_c3U/SUDq7QIX594/e-_Q7ojxX_c/YdU5oGKMiSQ/jE2w4jxhAXw/8dHbH48Aqwo/kxDNpIdvtWE）零混入。核验脚本教训：本次误把 11-19 的 15 个正经 AI 视频 ID 当"噪声清单"核对、误报一轮，核对前应先从 automation memory 精确摘录真剔除清单。临时脚本 /tmp/yt_ai_process_1122.py 与字幕分块文件已删除；scripts/ 与 .env.local 未动。

## 2026-12-07 21:04（中断 9 天后恢复；期间 12-01 晚抓取失败未产出）
- 抓取成功：8 视频（5 带字幕、2 降级描述），inbox/youtube-2026-12-07.json。
- AI 处理：5 个 AI 总结+标题热评翻译（英语 Ha Sisters 买齐 Temu 全部盲盒：软胶袋/Hello Kitty/Care Bears/Pop Mart 风格系列，追隐藏款 King 款为肉桂卷挂件差点开战 1jthzHh_8yc / 英语 Josh Mayer 1900 美元买齐充气高尔夫模拟器整套（8K 投影/RGB 灯/充电宝/充气沙发/迷你冰箱）24 小时内搭好可移动房间，阿语自动译文 _qaUZuRjCds / 美国 Nageen 感恩节厨房：波西米亚汤碗/复古厨具架/南瓜抱枕套+烤鸡配芝士焗通心粉招待客人，ASR 把 Temu 误转 Deemo/Teams ORlxKRM2VhM / Throttle Bros 两队各 1500 美元自费 Temu vs 亚马逊越野电动车三项挑战输队推车上陡坡，阿语自动译文 biSGwMKnmeY / 旁遮普语 Pulwasha 0 英镑厨房好物（锅/木碗/篮/擦泥器/菜板/盐罐）+粗面粉辣煎饼，码 kfb3982 带货 z5kkehE2sc4）；2 个无字幕仅翻译（克罗地亚语 ZOV PRIRODE 靴子/粉外套/牛仔裙开箱 IQP5CPXACp0 / 日语捏捏乐码 alc514614 短频，热评集体揭是未授权搬运 paC8yOwgZP0）；1 个剔除（1UFYagUiJiw "Temu Charlie Kirk Young Bob" 英国时政视频，Temu 为政客贬称梗词，同 Temu Obama 先例）。
- 脚本教训：exclude 指令条目本身要保留在输出 JSON 里供 update_youtube.py 识别（首版断言"输出=7"误判 exclude 条目不计入，实为 7 视频+1 exclude=8 条，断言在写盘前触发未写坏文件）。
- push 流程：本地基底陈旧（首次合并仅 18 在页）→ stash → pull --rebase fast-forward（远端 Actions c5f1b90，12-07 09:40 UTC）→ checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（65 在页）。ai 数 11 属 10 天窗口自然过期（11-27 前条目已出页），非降级。
- **修复 4 条历史 AI 条目缺中文标题**：570tt6KU0ZI / 8-AN3lWwiSQ / 5q-g_q61V1M / pFGqkx3sCbA（11-27/28 条目，Actions 基底带回旧版本），就地重写块补中文标题。
- 提交 d3fbcd8 推送成功（连带 5 个 memory 日志与 7 个 reports 文件）。最终核验：65 视频、11 个 ai 全带 aiSummary 与中文标题零异常、今日 7 条全在页、已剔噪声不在页、历史噪声清单零混入。临时脚本 /tmp/yt_ai_process_1207.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-20 08:52
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-12-20.json。
- AI 处理：6 个 AI 总结+标题热评翻译（2 条与 12-19 同条直接复用昨日结果：西语 Alfredo Larin 圣诞开箱 EIanThLGsWM / 德语 Jonas Winkler 量具实测 Ius9qyyn1pI；4 条新总结：黎巴嫩阿语 baytZeinab 零美元券包带货 KEQ8354——卫浴套装/花瓶/咖啡杯保温杯/靠背枕/多功能烤面包机/烘焙纸/旅行提包/车载吸尘器，热评拆穿"须先买够金额才送两件"+抵制评论 gHBN3-yCM0c / 希腊语夫妻打赌测评"AI 假广告"爆款：美人鱼裙货不对板、电动玩偶"体验最好"、毛绒熊"不像熊像鸡"，博主承认挂带货码，集赞 2000 自费测 VR 预告 Br8qFfOrUg8 / 阿语 Sahar Al haj 两件清洁电器深度大扫除——蒸汽机 10 秒即热多刷头去灶台油污/沙发/瓷砖缝、扫拖机器人 App 远程操控，推广性质已注明，热评吐槽广告太多 wOWIKI0RfTE / 阿语夫妻 Ghaith&Cherana 结婚 11 周年约会夜互选穿搭 #AD 码 key2236，热评夸咬字可爱 v4kUpQoceF8）；2 个剔除（j5jk8KMLRN8 polsatnews 波兰时政新闻 "parę lat temu"=几年前词形巧合 / Ehkboqi3Xx8 美式喜剧做菜 "Temu version of Justin Wilson" 山寨梗词，无平台内容）。
- push 流程：远端 Actions 领先 1 提交（72da9df）→ stash -u 后 rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（61 在页，新增/更新 7 个）。
- 提交 4975d98 推送成功（连带 2 个 memory 文件与 12-19 报告）。最终核验：61 视频、24 个 ai 全带 aiSummary 与中文标题、今日 6 条全在页、昨日 AI 无降级、历史噪声清单零混入、今日 2 条剔除出页。临时脚本 /tmp/yt_ai_process_1220.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-21 08:50
- 抓取成功：93 候选 → 8 视频（7 带字幕、1 brieffnews 捏捏乐短频 r0U4C9iPy6I 降级描述），inbox/youtube-2026-12-21.json。
- AI 处理：6 个 AI 总结+标题热评翻译（2 条与 12-20 同条直接复用昨日结果：黎巴嫩阿语 baytZeinab 零美元券包带货 KEQ8354 gHBN3-yCM0c / 阿语 Sahar Al haj 清洁电器大扫除 wOWIKI0RfTE；4 条新总结：英语 Daily Dose Of Internet 趣闻合集——开场实测 Temu 安全剪刀头发剪不动、其余 15 分钟与 Temu 无关已如实注明 _FPPs7FnjPY / 俄语 ФУНТ"妻子又订了什么"圣诞包裹：绝地武士小夜灯好评、圣诞树裙丈夫试穿被调侃、灯串×2、仓鼠喜马拉雅盐石、字幕英语自动译文 n_sE9yZ_GbE / 英语 Rose Salvatore 捏捏乐短频——字幕自述 5 款圣诞捏捏乐全来自品牌 Needzo 非 Temu、标题挂码 ALC607836 引流、热评指认盗用未标原作者已注明 52hv63Jw9Eg / 阿语 Amjad&Bushra 家庭 vlog——浴室改造 Temu 用品：金脚木质椅凳/长条置物架/纸巾收纳格/可收缩洗衣篮/12 条擦手巾/高收纳柜，穿插 100 欧新人券码推广，后半段全家抽签给宝宝选名、Temu 集中前半段已注明 K7CjZQyIBrk）；1 个无字幕仅翻译（brieffnews r0U4C9iPy6I，热评质疑搬运）；1 个剔除（Ehkboqi3Xx8 "Temu version of Justin Wilson" 山寨梗词，连续第 2 天）。
- push 流程：远端 Actions 领先 1 提交（272079d）→ stash -u 后 rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（63 在页，新增/更新 8 个）。
- 提交 cccbcd8 推送成功（连带 2 个 memory 修改、12-20 日志与报告）。最终核验：63 视频、28 个 ai 全带 aiSummary 与中文标题、今日 7 条全在页、12-20 的 8 条 AI 无降级、历史噪声清单（82 条）零混入。临时脚本 /tmp/yt_ai_process_1221.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-22 08:48
- 抓取成功：8 视频全带字幕，inbox/youtube-2026-12-22.json。
- AI 处理：7 个 AI 总结+标题热评翻译（阿拉伯语 Amjad&Bushra 家庭 vlog：全家抽签给宝宝取名+Temu 浴室收纳开箱（实木置物架/卷纸收纳筐/折叠洗衣篮）+100 欧券包带货 K7CjZQyIBrk / 英语 peejayltd 搞笑浏览 Temu 竞对 Alibaba：整车整屋到 45000 美元电动恐龙，娱乐向 9g1bbLsGClw / 法语财经复盘 Temu 衰落：黄峥拼团起家、每 100 美元单亏 27-30 美元、供应商罚款抗议、欧盟罚款 2 亿欧+免税漏洞关闭后法国订单腰斩，热评多为为 Temu 辩护 TZv0yEbRUh8 / brieffnews 捏捏乐 ASMR 带货短频 alc514614，字幕自动译文称 Shein 与标题 Temu 不符已注明 5pWzeM0IdMQ / 波斯语夫妻 vlog：丈夫瞒妻 Temu 大采购浴袍开箱+优惠码 dzd5763 带货 l4rXmbdWqc8 / 西语 Fufi 240 欧实测 Temu 健身产品：俯卧撑板判新手友好留下、无绳跳绳判"耻辱垃圾桶"，阿语自动译文 -V05DGzhac4 / 英语 Aimee Michelle 年终大包裹 ordered vs got：599 镑皮夹克到手 20 镑、热水袋价签 49 镑实付 16.27 镑，孟加拉语自动译文 0SL1ARoWqrY）；1 个剔除（0sBzYNWs7ss "When u order ur wife from Temu" 梗词喜剧短频，字幕仅 164 字符游戏杂音无实际内容）。
- **写回脚本翻车与自救（重犯 10-08 教训变体）**：首版临时脚本漏写 `doc['videos'] = out`——原地修改的 7 条 AI 生效、exclude 替换丢失，update_youtube 把 0sBzYNWs7ss 当新视频加回页（fetchedAt=今日、新增/更新 8 个）。识别：核验发现已剔 ID 在页。自救：单独补丁脚本把 inbox 该条替换回 {"exclude":true}（含 8 条目与 exclude 计数断言）→ 重跑合并（59 在页）。教训：写回类脚本除条目数断言外，必须断言 exclude 条目确实存在且原条目字段已移除，并 dump 前显式回赋容器。
- push 流程：提交 1dbc730 后 rebase 冲突（推送间隙远端新增 Actions 14070e8）→ abort → backup/main-20261222 → reset --hard 远端 → 重跑 update_youtube.py（60 在页，远端基底多 1 条）→ 从备份分支恢复 2 个 memory 文件+12-21 报告 → 提交 6255f2c 推送成功。
- 最终核验：60 视频、33 个 ai 全带 aiSummary 与中文标题、今日 7 条全在页、昨日 5 条本地 AI（_FPPs7FnjPY/n_sE9yZ_GbE/gHBN3-yCM0c/wOWIKI0RfTE/v4kUpQoceF8）无降级、70+ 条噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动；备份分支 backup/main-20261222 保留。

## 2026-12-23 10:24（间隔 4 天后恢复运行）
- 抓取成功：97 候选 → 8 视频全带字幕，inbox/youtube-2026-12-23.json。
- AI 处理：6 个 AI 总结+标题热评翻译（西语家庭喜剧短剧：儿子举报妈妈疑与"Temu 快递员"WhatsApp 调情、家庭会议审判翻查电脑，纯虚构娱乐已注明 hb2TkN6m4wo / 印地语家庭小视频做蔬菜 momo 蒸饺：Temu 木碗+蒸锅底不糊质量好、中途引导用码免费领商品联盟带货 okDGvFaHefQ / 西语 Sofi 圣诞前大包裹：姜饼人马克杯最爱、运动短裤厚款腿紧建议买大一码、T 恤偏薄担心耐洗度，码带货 -MOeGZrcRy4 / 西语 1 美元闪购实付约 200 美元：PS5 金刚狼特别版+手柄确认为官方正品非贴纸、约七成新翻新机运行流畅、对比新品 1.8 万比索判超值 caV_x6JxCsE / 葡语实测多件商品：掌上浓缩机此次成功无油脂但判满意、158 雷亚尔迷你投影仪只能有线投屏画质差判别期待、17 雷亚尔车载吸尘器做工扎实吸力中等，码 kgs2697 带货 OKCy9PfwLWk / 英语 Roxi 圣诞礼物：18 镑冬季四件套超预期、3 镑草莓香水浓偏人工、11 镑迷你 Yankee Candle 嫌小贵、6.6 镑马克杯与 13.66 镑《更衣人偶》Marin 黏土人复刻满意 zrPkQwnA0ng）；2 个剔除（kwT5ytwiJTk 摩洛哥阿语"丈夫婚前夜逃婚"故事 #temu 引流、MSd1pM2a3cw "El Llados de Temu"=厄瓜多尔房产网红贬称梗词纯 reaction，同 Temu Steph Curry 先例）。
- push 流程：远端领先 1 个 Actions 提交（8fbe6a3，本地 0 领先纯落后）→ stash -u 后 rebase fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（67 在页）。
- 基底核验：67 视频、39 个 ai 全带 aiSummary 与中文标题零异常、12-19 五条 AI 无降级、52 条重点噪声清单零混入。
- 提交 e002f11 推送成功（连带 3 个 memory 文件与 12-22/12-23 报告）。临时脚本 /tmp/yt_ai_process_1223.py 已删除；scripts/ 与 .env.local 未动。

## 2026-12-25 08:49
- 抓取"成功"但字幕全军覆没：8 视频全部 summarySource=description（直连 RequestBlocked + Invidious 镜像均失败），inbox/youtube-2026-12-25.json。按规则 b 仅翻译标题+热评，summary 不动。
- AI 处理：0 个 AI 总结；6 个翻译（英语 Grind Hard Plumbing Co 锯木机 ocuF3x8Y19U / 英语 Wild Scites 暴风雪充气帐篷露营 M-Gm-Vxeedc / 阿塞拜疆语 AYKA 14 粉丝见面+衣服礼物 vlog Mnq_p4Ns-UA / 英语 SamsonGG Temu 顶配游戏装备 Q8SBhRsaKg4 / 西语 TattoXtreme 最便宜 4K 摄像头+电脑防坑实测 3JOPFM1Y6FM / 日语 みつまる工房 布料缝纫线开箱踩雷 qC-H1Cku5oY）；2 个剔除（mNGP61Z9S2s 西语足球整活 "es de TEMU"=山寨梗词，同 Temu Steph Curry 先例 / tkaomeSVZnQ "temu rivals"=Roblox 游戏 Rivals 山寨梗词，同 GTA VI z TEMU 先例）。
- push 流程：未暂存改动拒绝 rebase → stash -u 后 fast-forward → stash pop 时 index.html 冲突 → checkout HEAD 取远端基底 + drop stash → 重跑 update_youtube.py（71 在页，基底 63→远端 Actions 带回 1 条新 description 条目）。**又抓到 Actions 带回历史噪声：GBtnh0FH-AQ（波语 "7000 lat temu" 词形巧合考古奶酪视频，昨日 12-24 刚剔）再次被远端基底带回，补丁剔除后 70 在页。**
- 最终核验：70 视频、46 个 ai 全带 aiSummary 与中文标题零异常、今日 6 条全在页（全 description 翻译型）、昨日 6 条 AI 无降级、历史噪声清单零混入。临时脚本已删除；scripts/ 与 .env.local 未动。
- 提交 f5e7bbe 推送成功（5223f04..f5e7bbe，连带 3 个 staged memory 文件）。
