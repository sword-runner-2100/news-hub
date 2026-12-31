#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""视频简介与评论的离线整理规则。

只做清洗、截取和过滤：不调用任何模型或付费服务，不编造视频里没有的情节。
生成后的结果可由人工校对覆盖，update_youtube 会按 videoId 保护整理过的字段。
"""
import hashlib
import re

URL_RE = re.compile(r"https?://\S+|www\.\S+|\b[\w-]+\.(?:com|net|org|jp|br|ly|me|tv)/?\S*", re.I)
EMAIL_RE = re.compile(r"\S+@\S+\.\S+")
TAG_RE = re.compile(r"(?:^|\s)[#＃]\S+")
CHAPTER_RE = re.compile(r"^\s*(?:(?:\d{1,2}:)?\d{1,2}:\d{2})\s*[-–—~|]?\s*")

# 含有这些词的句子通常不是视频内容本身（推广、引流、免责声明、联系方式）。
NOISE_RE = re.compile(
    r"优惠码|折扣码|优惠券|券包|搜索代码|搜索框|输入.{0,6}码|邀请码|新人优惠|新用户|"
    r"下载.{0,6}(?:应用|app|temu)|限时领取|限时专享|活动条款|仅限|"
    r"推广|赞助|sponsor|promo\b|coupon|discount code|"
    r"订阅|关注|转发|点赞|频道|会员|打赏|追踪|"
    r"subscribe|follow me|instagram|tiktok|twitter|telegram|facebook|"
    r"商务|合作|业务咨询|联系方式|联系邮箱|邮箱|business inquiries|contact|"
    r"版权|免责声明|合理使用|copyright|disclaimer|"
    r"相关视频|更多视频|往期|playlist|评论区|留言告诉我|comment below|"
    r" affiliate|amazon|亚马逊链接|介绍产品的",
    re.I,
)

# 机翻常见的无效开头或残留。
JUNK_LINE_RE = re.compile(
    r"^(?:\[\s*(?:music|applause|laughter|音乐|掌声)\s*\]|[♪♫]+|[#＃]{2,})$",
    re.I,
)
REPLACEMENT_RE = re.compile(r"[\ufffd\u25a1]|&(?:amp|lt|gt|quot|#\d+);|#x[0-9a-f]+;", re.I)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？!?；;])\s*|(?<=[.])\s+(?=[A-Z0-9“”\"'])")
EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D]+", flags=0)


def _has_content(text):
    """至少要有一定量的文字，纯表情、纯符号、乱码都不算。"""
    if not text or REPLACEMENT_RE.search(text):
        return False
    letters = re.findall(r"[A-Za-z\u00c0-\u024f\u0400-\u04ff\u0900-\u097f\u0600-\u06ff"
                         r"\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]", text)
    return len(letters) >= 4


def sentences(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    if not text:
        return []
    return [s.strip() for s in SENTENCE_SPLIT_RE.split(text) if s and s.strip()]


def clean_description(desc, *, limit=4):
    """把视频简介清成可展示的句子列表：去掉链接、标签、章节、推广、联系方式与重复。"""
    out = []
    seen = set()
    for raw in (desc or "").splitlines():
        line = raw.strip()
        if not line or JUNK_LINE_RE.match(line) or CHAPTER_RE.match(line):
            continue
        if line.startswith(("▼", "■", "●", "▽", "▸", "•")):
            continue
        if URL_RE.search(line) or EMAIL_RE.search(line):
            # 整行是推广/链接行；夹在正文句中的链接也去掉链接后继续判断。
            line = URL_RE.sub(" ", line)
            line = EMAIL_RE.sub(" ", line).strip()
            if not line or len(line) < 8:
                continue
        line = TAG_RE.sub(" ", line)
        line = EMOJI_RE.sub(" ", line)
        line = re.sub(r"\s+", " ", line).strip()
        if not line or not _has_content(line):
            continue
        for s in sentences(line):
            if NOISE_RE.search(s) or URL_RE.search(s) or not _has_content(s):
                continue
            key = re.sub(r"[\W_]+", "", s).lower()
            if not key or key in seen:
                continue
            seen.add(key)
            out.append(s)
            if len(out) >= limit:
                return out
    return out


def brief_from_description(desc, *, max_points=4):
    """有效简介 → 导语 + 分点。没有有效信息时返回空，不留占位文案。"""
    parts = clean_description(desc, limit=1 + max_points)
    if not parts:
        return "", []
    lead = parts[0]
    points = []
    for s in parts[1:]:
        if s == lead or s in lead:
            continue
        points.append({"s": s[:160].rstrip() + ("…" if len(s) > 160 else "")})
    return lead[:240].rstrip() + ("…" if len(lead) > 240 else ""), points[:max_points]


def brief_from_transcript(points, *, max_points=5):
    """字幕摘句 → 导语 + 分点。points 为 [{t, s}, ...]。"""
    rows = [re.sub(r"\s+", " ", str(p.get("s") or "")).strip() for p in (points or [])]
    rows = [s for s in rows if s and _has_content(s)]
    if not rows:
        return "", []
    lead = rows[0]
    bullets = [{"s": s[:180].rstrip() + ("…" if len(s) > 180 else "")} for s in rows[1:1 + max_points]]
    return lead, bullets


# 无效热评：推广码、链接、纯寒暄、纯表情、过短或重复堆字。
_PROMO_COMMENT_RE = re.compile(
    r"优惠码|折扣码|邀请码|搜索代码|点击链接|链接|领券|券包|下载.{0,4}(?:app|应用)|"
    r"输入.{0,6}码|coupon|promo|discount code|telegram|whatsapp|\+?\d[\d\s-]{7,}",
    re.I,
)
_GREETING_RE = re.compile(
    r"^(?:感谢分享|感谢|谢谢|thanks|thank you|你好|您好|嗨|hi|hello|hey|圣诞快乐|新年快乐|生日快乐|"
    r"merry christmas|happy new year|nice|great video|cool|first|[\s,，、!！。.~～❤️🎄🙏😊😍🤣😂])+$",
    re.I,
)
_REPEAT_RE = re.compile(r"(.)\1{5,}")


def valid_comment(text):
    text = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(text) < 6 or not _has_content(text):
        return False
    if URL_RE.search(text) or EMAIL_RE.search(text) or _PROMO_COMMENT_RE.search(text):
        return False
    if _GREETING_RE.match(text) or _REPEAT_RE.search(text):
        return False
    return True


def rank_comments(comments, *, limit=5):
    """按点赞取有信息量的评论。"""
    rows = []
    seen = set()
    for c in comments or ():
        if not isinstance(c, dict):
            continue
        text = re.sub(r"\s+", " ", str(c.get("text") or "")).strip()
        if not valid_comment(text):
            continue
        key = re.sub(r"[\W_]+", "", text).lower()
        if not key or key in seen:
            continue
        seen.add(key)
        likes = c.get("likes")
        row = {"text": text, "likes": int(likes) if isinstance(likes, (int, float)) else 0}
        if c.get("isReply"):
            row["isReply"] = True
        if isinstance(c.get("orig"), str) and c["orig"].strip():
            row["orig"] = c["orig"].strip()
        if c.get("uncertain"):
            row["uncertain"] = True
        if c.get("creator"):
            row["creator"] = True
        if isinstance(c.get("authorKey"), str) and c["authorKey"]:
            row["authorKey"] = c["authorKey"]
        rows.append(row)
    rows.sort(key=lambda r: -r["likes"])
    return rows[:limit]


# ---------------------------------------------------------------------------
# 评论讨论草稿（自动抓取用）：从有信息量的评论中截取最短完整分句，
# 保留数字、价格、对比与建议，去重后形成不超过 3 条的简明讨论。
# 人工或外部整理的 discussion 由 update_youtube 保护，不会被草稿覆盖。
# ---------------------------------------------------------------------------
_CLAUSE_RE = re.compile(r"[^。！？!?；;\n]+[。！？!?；;]?")
_HINT_RE = re.compile(
    r"\d|[$¥€£₽]|(?:but|however|though|although|price|cost|tax|fee|size|cm|inch|"
    r"shipping|refund|recommend|should|avoid|better|worse|"
    r"但|不过|然而|可是|价格|税|运费|尺码|退款|建议|推荐|别|不值得|划算)",
    re.I,
)


def _norm_key(text):
    return re.sub(r"[\W_]+", "", text).lower()


def _bigrams(text):
    key = _norm_key(text)
    return {key[i:i + 2] for i in range(max(0, len(key) - 1))}


def _similar(a, b):
    A, B = _bigrams(a), _bigrams(b)
    if not A or not B:
        return False
    return len(A & B) / len(A | B) >= 0.62


def condense_comment(text, *, max_len=96):
    """把一条评论压成一段不超过 max_len 的短句；只截取，不补写。"""
    text = URL_RE.sub(" ", str(text or ""))
    text = EMAIL_RE.sub(" ", text)
    text = EMOJI_RE.sub(" ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    # 去掉常见的 “@user” 前缀与纯寒暄开头。
    text = re.sub(r"^(?:@\S+\s*)+", "", text).strip()
    clauses = [c.strip() for c in _CLAUSE_RE.findall(text) if c and c.strip()]
    clauses = [c for c in clauses if _has_content(c)]
    if not clauses:
        return ""
    # 在不超过上限的窗口里，优先保留带数字/对比/建议的分句。
    best, best_score = "", -1
    for start in range(len(clauses)):
        buf = ""
        for end in range(start, len(clauses)):
            cand = (buf + " " + clauses[end]).strip() if buf else clauses[end]
            if len(cand) > max_len:
                break
            buf = cand
            score = len(cand) * 0.02 + (2 if _HINT_RE.search(cand) else 0)
            if score > best_score:
                best, best_score = cand, score
        if buf:
            break
    if not best:
        best = clauses[0][:max_len].rstrip()
    best = best.strip(" ,，;；:：-—")
    if best and len(best) + 4 < len(text) and best[-1] not in "。！？!?.":
        best += "…"
    return best[:max_len]


_TOPIC_RULES = (
    ("价格与税费", re.compile(r"价格|多少钱|便宜|贵|税|关税|运费|性价比|美元|欧元|日元|英镑|折合|划算|成本|利润|贵一倍|两倍")),
    ("质量与尺寸", re.compile(r"质量|做工|材质|耐用|坏|碎|漏|劣质|垃圾|尺码|尺寸|大小|厘米|偏大|偏小|实物|图片|货不对板")),
    ("物流与售后", re.compile(r"发货|物流|快递|到货|配送|退款|退货|客服|太慢|送达")),
    ("真实性与安全", re.compile(r"假|仿|正版|授权|病毒|隐私|安全|后门|骗局|山寨|抄袭|AI|数据")),
    ("使用与性能", re.compile(r"游戏|主机|运行|流畅|卡顿|屏幕|性能|手柄|电池|充电|续航|难用|好用")),
    ("历史与文化", re.compile(r"历史|语言|普鲁士|条顿|博物馆|祖先|家族|传统|战争|地名|后裔|流放|文化")),
    ("玩梗与互动", re.compile(r"笑|梗|哈哈|名场面|演技|剧情|催更|喜欢|爱了|圣诞|新年|生日快乐|感谢|频道|博主|主持|视频")),
    ("外观与穿搭", re.compile(r"好看|漂亮|可爱|穿搭|衣服|裙子|外套|裤子|鞋子|颜色|款式|毛衣|睡衣")),
)
_QUESTION_RE = re.compile(r"[?？]|(?:吗|呢|怎么|为什么|是否|能不能|如何|哪|谁|多少|几时|几)\s*$|(?:请问|求问|有人知道)")
_POS_RE = re.compile(r"不错|好评|喜欢|爱了|棒|精彩|满意|推荐|值得|划算|便宜|惊喜|超出预期|实用|好用|好看|漂亮|可爱|优秀|流畅|扎实|感谢|支持|完美|厉害|治愈|真值|不差|很好|好玩|有趣|深刻印象|过瘾")
_COMPARE_RE = re.compile(r"比.{0,14}(?:便宜|贵|慢|快|好|差|多|少|大|小)|(?:贵|便宜)(?:一倍|两倍|很多)|卖(?:到|到|两倍)")
_JUDGE_RE = re.compile(r"推荐|值得|不值|别买|垃圾|骗局|太贵|离谱|划算|不划算|满意|失望|喜欢|太差|很好")
_NEG_RE = re.compile(r"垃圾|骗局|失望|太差|很差|糟糕|浪费|不值|别买|不推荐|踩坑|坑人|后悔|退货|退款|难吃|恶心|太慢|坏了|碎了|漏水|不能|不行|失败|愚蠢|荒谬|假货|劣质|虚标|后门|可怕|离谱|不划算|贵了|太贵|没用|不好用|不满意|受潮|故障")


def _topic_of(text):
    for name, pat in _TOPIC_RULES:
        if pat.search(text):
            return name
    return "其他讨论"


def build_discussion(comments, *, limit=3):
    """有效评论 → 按讨论主题归类的要点 [{topic, points:[{s}]}]。

    只做截取和归类，不编造立场；没有有效评论时返回空列表。
    人工整理的 discussion 由 update_youtube 保护，不会自动覆盖。
    """
    rows = rank_comments(comments, limit=24)
    groups = {}
    picked_all = []
    for row in rows:
        if row.get("uncertain") or row.get("creator"):
            continue
        short = condense_comment(row.get("text"))
        if len(short) < 8 or not _has_content(short):
            continue
        if any(_similar(short, old) for old in picked_all):
            continue
        picked_all.append(short)
        groups.setdefault(_topic_of(short), []).append({"s": short})
    topics = sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    out = []
    for name, points in topics[:limit]:
        out.append({"topic": name, "points": points[:3]})
    if not out and picked_all:
        out.append({"topic": "评论讨论", "points": [{"s": x} for x in picked_all[:3]]})
    return out


def author_key(channel_id):
    """把频道/作者 ID 转成短哈希，仅用于去重计数，不保存原始 ID。"""
    return "a" + hashlib.sha1((channel_id or "").encode("utf-8")).hexdigest()[:10] if channel_id else ""


def comment_stats(comments, *, total=0, fetched=None, reactions=0):
    """统计平台评论总数、本页展示数与真正纳入分析的观众样本。"""
    rows = [c for c in (comments or []) if isinstance(c, dict)]
    displayed = len(rows)
    top_level = sum(1 for c in rows if not c.get("isReply"))
    replies = displayed - top_level
    creator = sum(1 for c in rows if c.get("creator"))
    uncertain = sum(1 for c in rows if c.get("uncertain") and not c.get("creator"))
    analyzed = [c for c in rows if not c.get("creator") and not c.get("uncertain")]
    viewers = len({c.get("authorKey") or ("t" + hashlib.sha1(str(c.get("text") or "").encode("utf-8")).hexdigest()[:10])
                   for c in analyzed})
    return {"total": int(total or 0), "fetched": int(fetched if fetched is not None else displayed),
            "displayed": displayed, "topLevel": top_level, "replies": replies,
            "analyzedComments": len(analyzed), "analyzedViewers": viewers,
            "creatorExcluded": creator, "uncertainExcluded": uncertain, "reactions": int(reactions or 0)}


def scope_text(st, *, legacy=False):
    if legacy:
        return ("平台当前返回 404，无法核对评论总数；沿用旧记录展示 %d 条热评（作者身份无法核验，按旧记录纳入倾向分析）。"
                % st["displayed"])
    if st["displayed"]:
        text = ("平台显示评论总数 %d 条；本页展示已采集评论 %d 条（顶层 %d 条、回复 %d 条）；"
                "纳入分析的观众样本 %d 条评论、%d 位去重观众（已剔除创作者本人评论 %d 条、译文存疑 %d 条）。"
                % (st["total"], st["displayed"], st["topLevel"], st["replies"], st["analyzedComments"],
                   st["analyzedViewers"], st["creatorExcluded"], st["uncertainExcluded"]))
        if st.get("reactions"):
            text += "另有 %d 条仅表情或无可译文本未展示。" % st["reactions"]
        return text
    if st["total"]:
        return ("平台显示评论总数 %d 条；本页展示有效文字评论 0 条（采集到 %d 条仅表情/符号反应）；"
                "纳入分析的观众样本 0 条、0 位；无法判断立场。" % (st["total"], st.get("reactions", 0)))
    return "未能采集到该视频的评论；纳入分析的观众样本 0 条、0 位。"


def refresh_comment_stats(video):
    """按当前评论列表刷新 commentStats 与倾向样本范围；保留人工倾向结论。"""
    cs = video.get("commentStats") or {}
    st = comment_stats(video.get("comments") or [], total=cs.get("total", video.get("commentCount", 0)),
                       fetched=cs.get("fetched"), reactions=cs.get("reactions", 0))
    video["commentStats"] = st
    if isinstance(video.get("tendency"), dict):
        video["tendency"]["scope"] = scope_text(st, legacy=(video.get("videoId") == "xFA8fsQ8KUs"))
    return st


def build_tendency(comments, *, total_comments=None, fetched=None, reactions=0):
    """按可追溯评论给出总体倾向草稿。创作者本人、译文存疑、提问、比价、玩梗不算肯定/否定。"""
    all_rows = rank_comments(comments, limit=400)
    st = comment_stats(all_rows, total=total_comments or 0, fetched=fetched, reactions=reactions)
    rows = [r for r in all_rows if not r.get("creator") and not r.get("uncertain")]
    pos = neg = neutral = 0
    for r in rows:
        text = r["text"]
        if _QUESTION_RE.search(text):
            neutral += 1
            continue
        # 历史/文化分享、单纯比价本身不代表肯定或否定。
        topic = _topic_of(text)
        if topic == "历史与文化":
            neutral += 1
            continue
        if _COMPARE_RE.search(text) and not _JUDGE_RE.search(text):
            neutral += 1
            continue
        p = bool(_POS_RE.search(text))
        n = bool(_NEG_RE.search(text))
        if n and not p:
            neg += 1
        elif p and not n:
            pos += 1
        else:
            neutral += 1
    valid = len(rows)
    if valid < 3:
        label, reason = "证据不足", "纳入分析的有效观众评论不足 3 条，不足以判断总体倾向。"
    elif pos >= 2 and neg >= 2 and min(pos, neg) / max(pos, neg) >= 0.5:
        label, reason = "分歧", f"观众评论中既有肯定（约 {pos} 条）也有批评（约 {neg} 条），存在明显分歧。"
    elif pos >= 3 and pos >= neg * 2:
        label, reason = "正向", f"观众评论中肯定意见占多数（约 {pos} 条），批评较少（约 {neg} 条）。"
    elif neg >= 3 and neg >= pos * 2:
        label, reason = "负向", f"观众评论中批评或质疑占多数（约 {neg} 条），肯定较少（约 {pos} 条）。"
    else:
        label = "中性"
        reason = f"观众评论以提问、比价、玩梗或中性分享为主（约 {neutral} 条），未形成明确的正负倾向。"
    return {"label": label, "reason": reason, "scope": scope_text(st)}
