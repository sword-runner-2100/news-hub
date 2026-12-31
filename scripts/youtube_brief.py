#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""视频简介与评论的离线整理规则。

只做清洗、截取和过滤：不调用任何模型或付费服务，不编造视频里没有的情节。
生成后的结果可由人工校对覆盖，update_youtube 会按 videoId 保护整理过的字段。
"""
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
        rows.append({"text": text, "likes": int(likes) if isinstance(likes, (int, float)) else 0})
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


def build_discussion(comments, *, limit=3):
    """有效评论 → 精炼的评论讨论条目 [{s}]；没有有效评论时返回空列表。"""
    rows = rank_comments(comments, limit=12)
    picked = []
    for row in rows:
        short = condense_comment(row.get("text"))
        if len(short) < 8 or not _has_content(short):
            continue
        if any(_similar(short, old) for old in picked):
            continue
        picked.append(short)
        if len(picked) >= limit:
            break
    return [{"s": short} for short in picked]
