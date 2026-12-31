#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日新闻汇总台 —— 不可回退基线检查 + 最小上下文包生成（只读，不修改任何文件）

把「用户已形成的使用习惯」和「上一轮刚修好的可见性缺陷」写成可执行断言，
任何后续重构（尤其是交给 Hy4/其他模型做会话侧改造）跑一遍就能发现回归。

用法：
    python3 scripts/check_baseline.py                 # 全绿则退出码 0
    python3 scripts/check_baseline.py --self-test     # 额外验证「故意改坏能被抓到」
    python3 scripts/check_baseline.py --map           # 输出不含数据的逻辑骨架地图（供模型会话固定上下文）
    python3 scripts/check_baseline.py --json          # 机器可读结果

设计约束：零第三方依赖；不写文件、不联网、不调用任何 LLM；
运行时不引入任何新的外部依赖，本脚本也不挂进 GitHub Actions（避免误报阻断数据刷新）。
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

MARKS = [
    ("SEED", "/* <<<SEED_DATA_START>>> */", "/* <<<SEED_DATA_END>>> */"),
    ("STEAM", "/* <<<STEAM_DATA_START>>> */", "/* <<<STEAM_DATA_END>>> */"),
    ("YOUTUBE", "/* <<<YOUTUBE_DATA_START>>> */", "/* <<<YOUTUBE_DATA_END>>> */"),
]
FILES = [
    "index.html",
    "scripts/update_news.py",
    "scripts/update_youtube.py",
    "scripts/dedupe_lib.py",
    "scripts/fetch_steam.py",
    ".github/workflows/refresh.yml",
    ".github/workflows/steam-game.yml",
]


def load_all():
    out = {}
    for rel in FILES:
        with open(os.path.join(ROOT, rel), "r", encoding="utf-8") as f:
            out[rel] = f.read()
    return out


def parse_data(html):
    """把三个内联数据块解析成 Python 对象，只用于校验，绝不回写。"""
    from page_io import read_block
    return {section.lower(): read_block(html, section + "_DATA")[0] for section, _, _ in MARKS}


from youtube_zh import chinese, fields, needs_translation


def run_checks(files):
    R = []

    def chk(name, ok, detail=""):
        R.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    html = files["index.html"]
    un = files["scripts/update_news.py"]
    uy = files["scripts/update_youtube.py"]
    dl = files["scripts/dedupe_lib.py"]
    wf = files[".github/workflows/refresh.yml"]

    # ---- A. 单文件结构契约 ----
    pos = [html.find(a) for _, a, _ in MARKS]
    ends = [html.find(b) for _, _, b in MARKS]
    chk("三个标记块完整且顺序正确",
        all(p >= 0 for p in pos + ends) and pos[0] < ends[0] < pos[1] < ends[1] < pos[2] < ends[2])
    chk("DATA_VERSION 在 SEED 块内且格式合法",
        bool(re.search(r'const DATA_VERSION = "\d{4}-\d{2}-\d{2}T\d{2}:\d{2}"', html[pos[0]:ends[0]])))
    chk("单文件零外部依赖（无外链 JS/CSS/字体）",
        "<script src" not in html and 'rel="stylesheet"' not in html and "@import" not in html)
    chk("页面无内联事件处理器", "onerror=" not in html and "onclick=" not in html)

    # ---- B. 数据契约 ----
    try:
        d = parse_data(html)
        chk("内联数据三块均可解析", True)
    except Exception as ex:
        chk("内联数据三块均可解析", False, ex)
        d = None

    if d:
        seed, games, vids = d["seed"], d["steam"]["games"], d["youtube"]["videos"]
        chk("新闻条目 schema 合法",
            all(isinstance(i, dict) and all(k in i for k in ("id", "title", "topic", "date"))
                and i["topic"] in ("ubisoft", "temu") for i in seed), "%d 条" % len(seed))
        dup = len(seed) - len({i["id"] for i in seed})
        chk("历史 id 碰撞已有复合键防护",
            html.count("!map.has(itemKey(i))") >= 2 and "function itemKey(i)" in html,
            "已知历史碰撞 %d 条（旧版截断 URL 所致，已不丢数据）" % dup)
        cn = sum(1 for i in seed if re.search(r"[\u4e00-\u9fff]", i.get("title", "")))
        chk("中文标题占比 >= 95%", cn / max(1, len(seed)) >= 0.95, "%d/%d" % (cn, len(seed)))
        chk("原文链接可点", all(not i.get("url") or i["url"].startswith(("http://", "https://")) for i in seed))
        game_ids = [str(g.get("appId")) for g in games]
        chk("Steam 游戏列表（至少 1 款且 AppID 唯一）",
            len(games) >= 1 and len(game_ids) == len(set(game_ids)))
        chk("Steam 近 7 天窗口", len(games) >= 1 and all(len(g.get("daily", [])) <= 7 for g in games))
        chk("Steam 历史序列覆盖近期采样",
            all(isinstance(g.get("history"), list) and g.get("daily")
                and g["history"][-len(g["daily"]):] == g["daily"]
                and all(len(r.get("date", "")) == 10 for r in g["history"]) for g in games))
        chk("YouTube videoId 唯一", len({v.get("videoId") for v in vids}) == len(vids), "%d 条" % len(vids))
        retired = ("feedback", "sampled", "sentiment", "themes", "commentSummary",
                   "summarySource", "summaryPoints", "aiSummary", "chapters", "briefPoints")
        chk("视频卡片已移除购物反馈与评级抽样字段",
            all(not any(k in v for k in retired) for v in vids)
            and all(not (re.search(r"购物反馈|评级抽样|满意度|ytRating|yt-feedback|yt-rating", html)) for _ in [0]),
            "不再保存 feedback/sampled/sentiment/themes/commentSummary 等旧字段")
        chk("视频简介、完整总结、主题讨论与倾向渲染齐备",
            all(x in html for x in ("summary.sections", "summary.timeline", "discussion", "tendency",
                                    "yt-topic", "yt-tendency", "yt-pager", "全部评论", "视频简介"))
            and "ytRating" not in html and "feedback?.take" not in html)
        chk("完整总结标注依据与覆盖且评论含倾向样本",
            all(isinstance(v.get("summary"), dict) and v["summary"].get("basisText")
                and v["summary"].get("coverage") and isinstance(v.get("tendency"), dict)
                and v["tendency"].get("label") in ("正向", "负向", "中性", "分歧", "证据不足")
                and v["tendency"].get("scope") for v in vids))
        yt_vals = [row[k] for row, k in fields(vids)]
        remained = [t for t in yt_vals if needs_translation(t)]
        chk("标题、简介与评论提炼包含中文",
            all(chinese(v.get("title")) and all(not v.get(f) or chinese(v[f]) for f in ("intro", "aiSummary", "summary"))
                for v in vids))
        chk("YouTube 简介 / 完整总结 / 讨论 / 倾向 / 评论全中文",
            not remained,
            "%d 个可译字段，外文残留 %d 个%s" %
            (len(yt_vals), len(remained), ("：" + str(remained[0])[:40]) if remained else ""))
        diff_title = sum(1 for v in vids if v.get("titleOriginal") != v.get("title"))
        chk("titleOriginal 保留原标题（不被译文覆盖）",
            all(v.get("titleOriginal") for v in vids) and diff_title >= 40,
            "%d/%d 条与译后标题不同" % (diff_title, len(vids)))
        chk("整理后的简介与评论受合并保护",
            all(k in uy for k in ("BRIEF_FIELDS", "RETIRED_FIELDS", "carry_summary(ov, nv)"))
            and all(v.get("briefSource") in ("transcript", "description", "metadata", "mixed", "curated", "none") for v in vids)
            and all(not v.get("briefAuto") for v in vids),
            "%d 条已整理，briefSource 齐备" % len(vids))

    # ---- C. 不可回退基线（上一轮「内容看不见」的根因修复）----
    p_state, p_items = html.find("let STATE = readJSON(K.state"), html.find("let ITEMS = loadItems()")
    chk("STATE 先于 ITEMS 初始化", 0 <= p_state < p_items, "loadItems 依赖这个隐式顺序")
    chk("loadItems 的 noReseed 例外", "STATE.noReseed !== String(DATA_VERSION)" in html)
    chk("官方帖蓝色徽章 officialBadge",
        "function officialBadge(i){" in html and 'LinkedIn: "LinkedIn 官方"' in html)
    chk("官方帖免标题去重",
        'official = (it.get("cat") == "官方")' in un and "if not official and sim.find" in un)
    for k in ("wb_newshub_items_v1", "wb_newshub_state_v1", "wb_newshub_view_v1"):
        chk("localStorage key 未改: " + k, k in html)
    chk("STATE 五字段齐备",
        all(x in html for x in ("STATE.read", "STATE.star", "STATE.ytRead", "STATE.ytFold", "noReseed")))

    # ---- D. 业务口径与使用习惯 ----
    m = re.search(r"const TOPICS = \{(.*?)\};", html, re.S)
    keys = re.findall(r"^\s*(\w+):\s*\{name:", m.group(1), re.M) if m else []
    chk("话题枚举恰好 ubisoft / temu", sorted(keys) == ["temu", "ubisoft"], keys)
    chk("话题配色类齐全", all(x in html for x in (".t-ubisoft", ".t-temu", ".b-ubisoft", ".b-temu")))
    chk("去重阈值 SIM_THRESH = 0.45", "SIM_THRESH = 0.45" in dl)
    crons = re.findall(r"^\s*- cron: '([^']+)'", wf, re.M)
    chk("定时 09:00 / 21:00（UTC 1,13）", sorted(crons) == ["0 1 * * *", "0 13 * * *"])
    chk("只在首次早间定时任务推送", all(condition in wf for condition in (
        "github.event_name == 'schedule'", "github.event.schedule == '0 1 * * *'",
        "github.run_attempt == '1'", "steps.news.outcome == 'success'",
        "steps.publish.outputs.changed == 'true'")))
    chk("独立刷新来源并校验发布页面", "concurrency:" in wf and
        wf.count("scripts/refresh_source.py") >= 5 and "scripts/validate_page.py --check-js" in wf)
    chk("默认分支提交后请求并检查 Pages 构建", all(part in wf for part in (
        "pages: write", "github.event.repository.default_branch", "/pages/builds",
        "gh api --method POST", "needs.refresh.outputs.revision", "endpoint/latest")))
    chk("新闻优先，其他两页按需显示", 'id="newsPanel"' in html and
        'id="ytPanel" hidden' in html and 'id="steamPanel" hidden' in html and
        'id="onlyUnread"' in html and 'id="compact"' in html)
    chk("历史新闻的阅读状态可拆分", "function stateKey(i)" in html and
        "STATE.read[stateKey(i)]" in html and "STATE.star[stateKey(i)]" in html)
    steps = re.findall(r"^\s*- name: (.+)$", wf, re.M)
    chk("工作流包含视频补译", "scripts/localize_cards.py" in wf, "%d 步" % len(steps))
    chk("四路抓取 + 微信推送齐备",
        all(x in wf for x in ("fetch_news.py", "fetch_linkedin.py", "fetch_steam.py",
                              "fetch_youtube.py", "push_wechat.py")))
    chk("视图三档 auto / desktop / mobile",
        all(("'" + v + "'") in html or ('"' + v + '"') in html for v in ("auto", "desktop", "mobile")))
    chk("导入导出与清空二次确认",
        all(x in html for x in ("export-json", "export-csv", 'case "import"', "confirm(")))
    chk("新闻按日期最新置顶", "return a.date < b.date ? 1 : -1" in html)
    chk("不恢复「今天要处理」模块", "今天要处理" not in html)

    # ---- E. 本轮优化形成的新基线 ----
    chk("update_news 空变化幂等", "没有检测到变化，页面未改动" in un)
    chk("update_youtube 空变化幂等", "没有检测到变化，页面未改动" in uy)
    chk("added.json 同日累加不覆盖", "carried + added_items" in un)
    chk("新 id 规则带完整 URL 哈希", "hashlib.sha1(key.encode" in un)
    chk("窄屏 .yt-body min-width:0", "flex:1;min-width:0}" in html)
    chk("筛选与搜索偏好持久化", "wb_newshub_prefs_v1" in html and "savePrefs()" in html)
    chk("手机断点单一来源", "window.WB_MOBILE_BP" in html)
    chk("添加游戏：入口、目录与本机增删", all(x in html for x in (
            'id="gameAddBtn"', "function addGameFromCatalog", "const STEAM_CATALOG = [",
            "function requestDeleteGame", "function restoreHiddenGames",
            "wb_newshub_local_games_v1", 'data-gdel=')))
    chk("添加游戏：站内只读取数", all(x in html for x in (
            "async function getSteamStats", "fetch(STEAM_LOOKUP+id", "function gameSeries",
            "wb_newshub_steam_v3", 'credentials:"omit"'))
        and all(x not in html for x in ("personal-access-tokens/new", "/dispatches", "saveGhToken", "api.github.com/repos/")))
    chk("Steam 时间范围（7 日、30 日、半年、一年、全部）",
        re.findall(r'<button\b[^>]*\bdata-srange="([^"]+)"', html) == ["7", "30", "180", "365", "all"])
    chk("Steam 卡片图标与数据源链接", "gavatar-img" in html and "steamSources" in html)
    # ---- F. 视频卡片内容与纠错回归 ----
    byid = {v.get("videoId"): v for v in vids}
    def title_of(vid):
        return (byid.get(vid) or {}).get("title", "")
    def cover_text(vid):
        return "".join(str(x[4]) for x in ((byid.get(vid) or {}).get("coverZh") or []))
    chk("截图案例纠错：标题与封面标注",
        "Napoleon Dynamite" in title_of("yy02wZrLtS0") and "拿破仑炸药" not in title_of("yy02wZrLtS0")
        and "3 小时前" not in title_of("dPvpngOxV6Y")
        and "弯下腰" in cover_text("ePNPhPNfXyQ")
        and not (byid.get("yy02wZrLtS0") or {}).get("coverZh")
        and not (byid.get("JoK-YVPUAG8") or {}).get("coverZh")
        and not (byid.get("BOrh4En6i0w") or {}).get("coverZh")
        and "开这辆车" in cover_text("CNWvedYUGXw")
        and "普鲁士人" in cover_text("6aN7dHi5iyk")
        and "1 万日元平板" in cover_text("cudE_B-K4pM"))
    chk("回归样例：作者评分与历史分享不误判倾向",
        ((byid.get("PgO7NnOpFEI") or {}).get("tendency") or {}).get("label") == "中性"
        and "作者给出的评分不计入" in ((byid.get("PgO7NnOpFEI") or {}).get("tendency") or {}).get("reason", "")
        and ((byid.get("6aN7dHi5iyk") or {}).get("tendency") or {}).get("label") == "中性"
        and ((byid.get("DRJKaAK0IqI") or {}).get("tendency") or {}).get("label") == "证据不足")
    total_comments = sum(len(v.get("comments") or []) for v in vids)
    s_vid = byid.get("S_-TGoT9wVM") or {}
    s_tl = " ".join(p.get("s", "") for p in ((s_vid.get("summary") or {}).get("timeline") or []))
    tz_tl = " ".join(p.get("s", "") for p in ((byid.get("TZv0yEbRUh8") or {}).get("summary") or {}).get("timeline") or [])
    yt_blob = json.dumps(vids, ensure_ascii=False)
    translated_blob = json.dumps([
        [v.get("intro", ""), v.get("title", ""),
         [s.get("text", "") for s in (v.get("summary") or {}).get("sections", [])],
         [p.get("s", "") for p in (v.get("summary") or {}).get("timeline", [])],
         [p for d in (v.get("discussion") or []) for p in (d.get("points") or [])],
         [c.get("text", "") for c in (v.get("comments") or [])]]
        for v in vids
    ], ensure_ascii=False)
    s_secs = " ".join(x.get("text", "") for x in ((s_vid.get("summary") or {}).get("sections") or []))
    tz_vid = byid.get("TZv0yEbRUh8") or {}
    tz_secs = " ".join(x.get("text", "") for x in ((tz_vid.get("summary") or {}).get("sections") or []))
    transcript_n = sum(1 for v in vids if (v.get("summary") or {}).get("basis") == "transcript")
    chk("章节与措辞复核：Office 授权、未获取字幕与评论归因",
        "Office 的真实身份（授权核验）" in s_tl and "办公室" not in s_tl
        and "降幅达 60%" in tz_tl and "口径为消费/购买" in tz_tl and "150 万" in tz_tl
        and "70 亿美元" in tz_secs and "100 件" in tz_secs and "40 件" in tz_secs
        and "无字幕" not in yt_blob and "未取得字幕" not in yt_blob and "全篇字幕" not in yt_blob
        and not re.search(r"\breaction\b", translated_blob, re.I) and "绝对影院" not in translated_blob
        and "据观众讨论" in ((byid.get("5IBHOJ1sP64") or {}).get("intro") or "")
        and "完整总结" not in yt_blob
        and all(not (byid.get(vid) or {}).get("summary", {}).get("sections") for vid in ("ePNPhPNfXyQ", "DRJKaAK0IqI", "KXlqzUaET8w", "JoK-YVPUAG8"))
        and all(x in html for x in ("视频简介", "评论总结", "全部评论", "总体倾向"))
        and "展开简介" not in html and "展开其余主题" not in html
        and transcript_n == 20 and (byid.get("xFA8fsQ8KUs") or {}).get("summary", {}).get("basis") == "transcript",
        "字幕依据 20 条与主分支一致；TZ 统计口径按消费/购买")
    chk("二组复核采纳：价格/温标/清单章节/仿版/来源矛盾",
        "35 英镑" in ((byid.get("0SL1ARoWqrY") or {}).get("intro") or "")
        and "约 20 英镑" not in json.dumps(byid.get("0SL1ARoWqrY"), ensure_ascii=False)
        and "15–45°F" in json.dumps(byid.get("utqtMMl_QL8"), ensure_ascii=False)
        and "零下" not in ((byid.get("utqtMMl_QL8") or {}).get("intro") or "")
        and "仿版黏土人" in json.dumps(byid.get("zrPkQwnA0ng"), ensure_ascii=False)
        and "音乐游戏" in ((byid.get("caV_x6JxCsE") or {}).get("intro") or "")
        and "吉他英雄" not in ((byid.get("caV_x6JxCsE") or {}).get("intro") or "")
        and "希音" in ((byid.get("5pWzeM0IdMQ") or {}).get("intro") or "")
        and "11 项" in ((byid.get("OKCy9PfwLWk") or {}).get("intro") or "")
        and len(((byid.get("OKCy9PfwLWk") or {}).get("summary") or {}).get("chapters") or []) == 6
        and len(((byid.get("-V05DGzhac4") or {}).get("summary") or {}).get("chapters") or []) == 15
        and "拖车式锯木机" in ((byid.get("ocuF3x8Y19U") or {}).get("intro") or "")
        and not re.search(r"kgc8622|kjd8722|khk5976|kgq9735|dzh5763|kgs2697|KET 六三九四", yt_blob, re.I))
    chk("分歧标签需有相反观点（笔记本不标分歧）",
        ((s_vid.get("tendency") or {}).get("label") == "中性")
        and ((byid.get("TZv0yEbRUh8") or {}).get("tendency") or {}).get("label") == "分歧"
        and ((byid.get("JoK-YVPUAG8") or {}).get("tendency") or {}).get("label") == "中性")
    cc = [((v.get("commentStats") or {}), v) for v in vids]
    chk("评论统计区分平台总数、展示数与纳入分析去重观众样本",
        all(st.get("analyzedComments") == st.get("displayed", 0) - st.get("creatorExcluded", 0) - st.get("uncertainExcluded", 0)
            and st.get("analyzedViewers", 0) <= st.get("analyzedComments", 0)
            and (v["videoId"] == "xFA8fsQ8KUs" or "纳入分析的观众样本" in (v.get("tendency") or {}).get("scope", ""))
            for st, v in cc)
        and ((byid.get("ePNPhPNfXyQ") or {}).get("commentStats") or {}).get("displayed") == 220
        and ((byid.get("ePNPhPNfXyQ") or {}).get("commentStats") or {}).get("analyzedComments", 0) < 220
        and ((byid.get("PgO7NnOpFEI") or {}).get("commentStats") or {}).get("creatorExcluded") == 1
        and ((byid.get("5IBHOJ1sP64") or {}).get("commentStats") or {}).get("creatorExcluded", 0) >= 1)
    chk("第三路评论复核：反讽归属、0SL 去重与争议归属",
        any(c.get("creator") for c in ((byid.get("PgO7NnOpFEI") or {}).get("comments") or []))
        and "创作者本人" in json.dumps(byid.get("PgO7NnOpFEI"), ensure_ascii=False)
        and "反讽" in json.dumps(byid.get("ePNPhPNfXyQ"), ensure_ascii=False)
        and "波拉布斯拉夫人" in json.dumps(byid.get("6aN7dHi5iyk"), ensure_ascii=False)
        and "不能把任一说法当定论" in json.dumps(byid.get("6aN7dHi5iyk"), ensure_ascii=False)
        and "家族口述史与个人记忆" in json.dumps(byid.get("6aN7dHi5iyk"), ensure_ascii=False)
        and "皮夹克与饰品评价" in json.dumps(byid.get("0SL1ARoWqrY"), ensure_ascii=False))
    chk("视频全量覆盖：导语/来源说明/倾向与有效评论样本",
        all(v.get("intro") and isinstance(v.get("summary"), dict)
            and v["summary"].get("basisText") and v["summary"].get("coverage") and v.get("tendency") for v in vids)
        and total_comments >= 8000
        and sum(1 for v in vids if v.get("comments")) == 67,
        "%d 个视频，%d 条有效评论（含回复 %d 条）" % (
            len(vids), total_comments,
            sum(1 for v in vids for c in (v.get("comments") or []) if c.get("isReply"))))
    return R


def break_yt_title(h):
    """故意把 YOUTUBE 块里第一个标题改成英文，验证「全中文」检查能抓到。"""
    a = "/* <<<YOUTUBE_DATA_START>>> */"
    i = h.find(a)
    head, tail = h[:i], h[i:]
    return head + re.sub(r'("title"\s*:\s*)"[^"]*"',
                         r'\1"Untranslated English Video Title Here"', tail, count=1)


SELF_TESTS = [
    ("破坏 SEED 标记块", lambda h: h.replace("/* <<<SEED_DATA_END>>> */", "/* BROKEN */", 1), "标记块"),
    ("删掉 noReseed 例外", lambda h: h.replace("STATE.noReseed !== String(DATA_VERSION)", "false", 1), "noReseed"),
    ("删掉官方徽章",
     lambda h: h.replace("function officialBadge(i){", "function removedBadge(i){", 1), "officialBadge"),
    ("移除复合键防护",
     lambda h: h.replace("!map.has(itemKey(i))", "!map.has(i.id)"), "复合键"),
    ("调换 STATE / ITEMS 初始化顺序",
     lambda h: h.replace("let STATE = readJSON(K.state, {read:{}, star:{}});\nlet ITEMS = loadItems();",
                         "let ITEMS = loadItems();\nlet STATE = readJSON(K.state, {read:{}, star:{}});", 1),
     "STATE 先于"),
    ("把 YouTube 标题改回外文", break_yt_title, "全中文"),
    ("把购物反馈字段加回视频", lambda h: h.replace('{"videoId":"', '{"feedback":{"pos":1},"videoId":"', 1), "购物反馈"),
    ("删掉主题讨论渲染", lambda h: h.replace("yt-topic", "yt-removed"), "渲染齐备"),
    ("删掉添加游戏入口", lambda h: h.replace('id="gameAddBtn"', 'id="x"', 1), "添加游戏："),
    ("删掉站内取数函数", lambda h: h.replace("async function getSteamStats(", "async function removedDispatch(", 1), "站内只读取数"),
    ("删掉半年按钮", lambda h: h.replace('data-srange="180"', 'data-srange="x"', 1), "Steam 时间范围"),
    ("删掉一年按钮", lambda h: h.replace('data-srange="365"', 'data-srange="x"', 1), "Steam 时间范围"),
    ("删掉全部按钮", lambda h: h.replace('data-srange="all"', 'data-srange="x"', 1), "Steam 时间范围"),
]


def self_test(files):
    base = run_checks(files)
    base_fails = {r["name"] for r in base if not r["ok"]}
    results = []
    for label, mutate, keyword in SELF_TESTS:
        bad = dict(files)
        bad["index.html"] = mutate(files["index.html"])
        changed = bad["index.html"] != files["index.html"]
        after = run_checks(bad)
        new_fails = [r["name"] for r in after if not r["ok"] and r["name"] not in base_fails]
        hit = [n for n in new_fails if keyword in n]
        results.append({"case": label, "ok": bool(changed and hit),
                        "detail": ("抓到: " + ", ".join(hit)) if hit else "未抓到预期回归"})
    return results


def context_map(files):
    """P0-1：给模型会话用的最小上下文包 —— 只输出骨架，绝不输出 86% 的内联数据。"""
    html = files["index.html"]
    lines = html.splitlines()
    out = ["# news-hub 最小上下文包（自动生成，不含任何内联数据）", "",
           "> 用途：后续让模型改代码时把本文件当固定上下文，避免把 86% 的数据块塞进会话。", ""]
    out.append("## 规模")
    out.append("- index.html：%d 行 / %d 字节，单文件、CSS/JS 全内联、零外部依赖" %
               (len(lines), len(html.encode("utf-8"))))
    out.append("")
    out.append("## 只读数据区（严禁误写）")
    out.append("| 标记块 | 起始行 | 结束行 | 字节 |")
    out.append("|---|---:|---:|---:|")
    for name, a, b in MARKS:
        s = next((i + 1 for i, l in enumerate(lines) if a in l), -1)
        e = next((i + 1 for i, l in enumerate(lines) if b in l), -1)
        i, j = html.find(a), html.find(b)
        out.append("| %s | %d | %d | %d |" % (name, s, e, j - i))
    try:
        d = parse_data(html)
        out.append("")
        out.append("- SEED_DATA：%d 条新闻（育碧 %d / Temu %d）" %
                   (len(d["seed"]), sum(1 for i in d["seed"] if i["topic"] == "ubisoft"),
                    sum(1 for i in d["seed"] if i["topic"] == "temu")))
        out.append("- STEAM_DATA：%d 款游戏 × 7 天" % len(d["steam"]["games"]))
        out.append("- YOUTUBE_DATA：%d 条视频，其中 %d 条有评论讨论、%d 条有分点" %
                   (len(d["youtube"]["videos"]),
                    sum(1 for v in d["youtube"]["videos"] if v.get("discussion")),
                    sum(1 for v in d["youtube"]["videos"] if v.get("briefPoints"))))
    except Exception:
        pass
    out.append("")
    out.append("## 逻辑段函数索引（可改写区，行号随数据增长会漂移，以函数名为准）")
    out.append("")
    start = next((i for i, l in enumerate(lines) if "const TOPICS = {" in l), 0)
    for i in range(start, len(lines)):
        m = re.match(r"^function\s+(\w+)\s*\(", lines[i])
        if m:
            out.append("- L%d `%s()`" % (i + 1, m.group(1)))
    out.append("")
    out.append("## localStorage 契约（不可改名 / 不可丢字段）")
    out.append("")
    out.append("| key | 内容 |")
    out.append("|---|---|")
    out.append("| `wb_newshub_items_v1` | `{version, items[]}`，items 为新闻数组 |")
    out.append("| `wb_newshub_state_v1` | `{read, star, ytRead, ytFold, noReseed}`，旧快照必须可打开 |")
    out.append("| `wb_newshub_view_v1` | `auto / desktop / mobile` 三档 |")
    out.append("| `wb_newshub_prefs_v1` | `{filter, query, compact}`，刷新后恢复筛选与搜索词 |")
    out.append("")
    out.append("| wb_newshub_theme_v1 | light / dark，未设置时跟随系统初始偏好 |")
    out.append("## 运行时编排（GitHub Actions，不是模型）")
    out.append("")
    steps = re.findall(r"^\s*- name: (.+)$", files[".github/workflows/refresh.yml"], re.M)
    for i, s in enumerate(steps, 1):
        out.append("%d. %s" % (i, s))
    out.append("")
    out.append("## 红线（模型不得提议改动）")
    out.append("")
    for x in ["固定网址与 GitHub Pages 部署、单文件零 CDN、离线可开",
              "每天 09:00 / 21:00 云端自动更新，不依赖电脑开机",
              "三个标记块与 DATA_VERSION 语义、update 脚本幂等",
              "话题枚举 ubisoft/temu、AppID 2507950/2073620、Steam 7 天窗口",
              "已读/星标/筛选/搜索/视图三档/导入导出/清空二次确认",
              "新闻按日期最新置顶、中文标题、原文链接可点",
              "官方帖徽章 + 官方帖免去重 + loadItems 补新 / noReseed + 复合键防 id 碰撞",
              "摘要只取真实来源、禁止 AI 编造；原文链接必须可点",
              "运行时不引入付费 LLM / 新密钥 / 新常驻外部依赖（Hy4 只在会话侧与离线环节）"]:
        out.append("- " + x)
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", help="验证故意改坏能被抓到")
    ap.add_argument("--map", action="store_true", help="输出不含数据的最小上下文包")
    ap.add_argument("--json", action="store_true", help="机器可读结果")
    args = ap.parse_args()

    files = load_all()
    if args.map:
        print(context_map(files))
        return 0

    results = run_checks(files)
    failed = [r for r in results if not r["ok"]]
    st = self_test(files) if args.self_test else None

    if args.json:
        print(json.dumps({"checks": results, "self_test": st,
                          "passed": len(results) - len(failed), "failed": len(failed)},
                         ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(("  [OK]   " if r["ok"] else "  [FAIL] ") + r["name"] +
                  (("  — " + r["detail"]) if r["detail"] else ""))
        print("\n基线检查：%d 项通过 / %d 项失败（共 %d 项）" %
              (len(results) - len(failed), len(failed), len(results)))
        if st is not None:
            print("\n自检（故意改坏 → 能否抓到）：")
            for c in st:
                print(("  [OK]   " if c["ok"] else "  [FAIL] ") + c["case"] + " — " + c["detail"])
            bad_st = [c for c in st if not c["ok"]]
            if bad_st:
                failed.extend([{"name": "自检:" + c["case"]} for c in bad_st])

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
