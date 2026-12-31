#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新闻质量过滤：抓取、入库与存量清理共用同一套低价值判定。

过滤目标（任一命中即丢弃）：
  1. 纯补丁说明 / 更新日志 / 版本说明、行情报价页等模板化低信息条目；
  2. 促销、限时免费、折扣码、赠品等纯营销条目；
  3. 主题与标题/摘要不相关（如泛财经、体育、娱乐新闻被关键词误召回）；
  4. 无有效摘要（空、占位文案或过短）且标题过短、属于赛事/预告片等低信息场景。

判定全程不依赖翻译结果：英文原文（fetch_news 阶段）与中文译文（update_news、
dedupe_news 阶段）都要能识别，避免翻译前后口径漂移。官方一手来源（LinkedIn
公司号、Ubisoft 官方站点）豁免“主题关键词”校验，避免把官方产品/卖家故事误杀，
但仍过滤补丁说明、营销与过短无摘要条目。
"""

import re

TOPIC_KEYWORDS = {
    "ubisoft": [
        "ubisoft", "育碧", "assassin", "刺客信条", "rainbow six", "彩虹六号",
        "far cry", "孤岛惊魂", "rayman", "雷曼", "just dance", "舞力全开",
        "the division", "全境封锁", "watch dogs", "看门狗", "ghost recon",
        "幽灵行动", "splinter cell", "细胞分裂", "prince of persia", "波斯王子",
        "the crew", "飙酷车神", "trackmania", "纪元", "anno ", "might and magic",
        "魔法门", "英雄无敌", "heroes of might", "for honor", "荣耀战魂",
        "riders republic", "极限国度", "skull and bones", "碧海黑帆", "xdefiant",
        "beyond good", "超越善恶", "rabbids", "疯狂兔子", "马力欧", "马里奥",
        "mario + rabbids", "child of light", "光之子", "valiant hearts",
        "勇敢的心", "snowdrop", "ubisoft connect", "uplay", "guillemot",
    ],
    "temu": [
        "temu", "pdd", "拼多多", "pinduoduo", "duoduo", "黄峥", "colin huang",
    ],
}

# 官方一手来源：不做话题关键词校验（内容由官方账号/站点发布）
OFFICIAL_SOURCE_PREFIXES = ("ubisoft",)

PATCH_RE = re.compile(
    r"补丁说明|更新说明|更新日志|patch\s*notes?|完整补丁|hotfix|维护公告|"
    r"PTS\s*补丁|版本\s*\d+(?:\.\d+)+|\[TU[Y]?\d|\bTU[Y]?\d",
    re.I,
)
QUOTE_RE = re.compile(r"股票价格.*(?:报价|行情)|股价.*(?:行情|报价)|Stock Price, News, Quote", re.I)
PROMO_RE = re.compile(
    r"^本周《|^This Week in|限时免费|免费畅玩|免费玩|免费领取|免费获得|免费拥有|"
    r"促销现已|促销中|特卖|折扣优惠|优惠券|赠品|今日热门优惠|热门优惠|折扣代码|折扣高达|"
    r"最高\s*\d+\s*%\s*折扣|\d+\s*%\s*(?:的)?折扣|giveaway|free to own|limited[- ]time free|"
    r"% off|on sale|sale now|discount code|promo code|pre-?order bonus|\bfor free\b",
    re.I,
)
ESPORTS_RE = re.compile(
    r"电竞|esports?|e-sports|\bBLAST\b|季后赛|巡回赛|挑战者|锦标赛|联赛|赛程|"
    r"夺冠|冠军|季前赛|排名赛|\bR6\b.*\bMajor\b",
    re.I,
)
TRAILER_RE = re.compile(r"预告片|\btrailers?\b|\bteasers?\b", re.I)
PLACEHOLDER_RE = re.compile(r"^(?:阅读更多|查看更多|点击查看|查看详情|read more|click here|\.{2,}|…+)$", re.I)

REASON_LABELS = {
    "patch-notes": "补丁说明/版本日志",
    "stock-quote": "行情报价模板页",
    "promo": "营销/折扣",
    "off-topic": "与话题无关",
    "short-no-summary": "无有效摘要且标题过短",
    "esports-no-summary": "无有效摘要且为电竞赛事",
    "trailer-no-summary": "无有效摘要且为预告片",
}


def clean_text(text):
    """去 HTML 标签并压缩空白，用于判断摘要是否有效。"""
    s = re.sub(r"<[^>]+>", " ", str(text or ""))
    return re.sub(r"\s+", " ", s).strip()


def has_valid_summary(item):
    """摘要非空、不是占位文案，且至少有 8 个字符的信息量。"""
    s = clean_text(item.get("summary"))
    return len(s) >= 8 and not PLACEHOLDER_RE.match(s)


def is_official(item):
    src = str(item.get("source") or "").strip().lower()
    if item.get("cat") == "官方" or src == "linkedin":
        return True
    return any(src == p or src.startswith(p + " ") for p in OFFICIAL_SOURCE_PREFIXES)


def is_topic_relevant(item):
    blob = (str(item.get("title") or "") + " " + str(item.get("summary") or "")).lower()
    keys = TOPIC_KEYWORDS.get(str(item.get("topic") or "").strip().lower(), [])
    return any(k in blob for k in keys)


def quality_reason(item):
    """返回命中的低价值原因代码；正常新闻返回 None。"""
    title = str(item.get("title") or "").strip()
    summary_ok = has_valid_summary(item)
    if PATCH_RE.search(title):
        return "patch-notes"
    if QUOTE_RE.search(title):
        return "stock-quote"
    if PROMO_RE.search(title):
        return "promo"
    if not is_official(item) and not is_topic_relevant(item):
        return "off-topic"
    if not summary_ok:
        if len(re.sub(r"[\s\W_]+", "", title)) < 8:
            return "short-no-summary"
        if ESPORTS_RE.search(title):
            return "esports-no-summary"
        if TRAILER_RE.search(title):
            return "trailer-no-summary"
    return None


def is_low_quality(item):
    return quality_reason(item) is not None


def describe_reason(code):
    return REASON_LABELS.get(code, code or "")
