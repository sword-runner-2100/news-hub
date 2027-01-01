#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YouTube Temu 视频检索词优化与相关性 / 反恶搞过滤。

目标：
  1. 仅在检索主题为 Temu 时启用（其他非 Temu 主题/关键词原样放行，不影响回归）；
  2. 检索词层面偏向 Temu 购物测评与 Temu 电商商业内容，并排除常见恶搞/玩梗词；
  3. 结果层面双层判定：
     - 反恶搞/反误召回层：拦截借 Temu 贬低某人/某物的玩梗（"Temu version of ...",
       "when you order X from Temu", "Temu Drake/Messi/Batman", 喜剧/恶搞/段子/
       parody/meme/roast 等）、跨语种同形词（波兰语 "lat temu"、印尼语 "temu bukti"）
       及纯引流 #temu 标签或频道人名巧合；
     - 正向相关性门禁：要求具备明确的「Temu 购物/开箱/测评/商品实测」或
       「Temu 电商平台/商业模式/卖家/供应链/监管/行业分析」证据；
  4. 防误杀：标题含 "from Temu" / "ordered ... from Temu" / "Temu version of <商品>"
     但属于真实下单、开箱、测评、商品实测的视频必须保留。
"""

import re

# ---------------------------------------------------------------------------
# 1. 主题判定与检索词构建
# ---------------------------------------------------------------------------
TEMU_QUERY_RE = re.compile(r"^\s*#?temu(?:\s+(?:shopping|ecommerce|e-commerce|review|haul|电商|购物))?\s*$", re.I)

TEMU_SHOPPING_QUERY = (
    'Temu (haul|unboxing|review|shopping|bought|ordered|tested|gadgets|finds|'
    '开箱|测评|购物|compré|probé|testei|購入品) '
    '-meme -parody -skit -roast -"temu version" -"dollar store"'
)

TEMU_ECOMMERCE_QUERY = (
    'Temu (ecommerce|business|seller|dropshipping|"supply chain"|shein|amazon|'
    'tariff|pdd|pinduoduo|电商|跨境|卖家|拼多多|供应链) '
    '-meme -parody -skit -roast -"temu version"'
)


def is_temu_query(query):
    """判断当前搜索主题是否为 Temu。非 Temu 主题不做 Temu 专用改写与过滤。"""
    return bool(TEMU_QUERY_RE.match(str(query or "")))


def build_search_queries(query="Temu"):
    """为 YouTube Data API v3 构建 (q, order) 检索计划。

    Temu 主题拆为「购物测评（热门+最新）」与「电商/商业（热门）」三路，
    兼顾全局多语种购物内容与平台行业分析，同时在检索层剔除典型恶搞词。
    非 Temu 主题保持原始两路检索（viewCount + date），不做任何改写。
    """
    q = str(query or "").strip() or "Temu"
    if not is_temu_query(q):
        return [(q, "viewCount"), (q, "date")]
    return [
        (TEMU_SHOPPING_QUERY, "viewCount"),
        (TEMU_SHOPPING_QUERY, "date"),
        (TEMU_ECOMMERCE_QUERY, "viewCount"),
    ]


# ---------------------------------------------------------------------------
# 2. 正则规则库
# ---------------------------------------------------------------------------

# 独立出现的 Temu 品牌词（允许紧邻中文/日文/符号/连字符，或 temuhaul/shoptemu 等复合标签，
# 但排除 temu 嵌在无关拉丁词内部，如 systemu / temuco / temur）
TEMU_BRAND_RE = re.compile(
    r"(?<![a-z])temu(?![a-z])|"
    r"(?<![a-z])temu(?=haul|finds|review|reviews|unboxing|shop|shopping|deals|fails|code|coupon|app)|"
    r"(?<=shop)temu(?![a-z])",
    re.I,
)

# 跨语种同形词：波兰语 "temu" = "以前/之前"（如 300 lat temu, rok temu）
POLISH_AGO_RE = re.compile(
    r"\b(?:\d+\s+)?(?:lat|lata|rok|roku|miesi[aąeę]c[ye]?|miesi[eę]cy|"
    r"tydzie[nń]|tygodni[ea]?|dni|dzie[nń]|godzin[yę]?|minut[yę]?|"
    r"sekund[yę]?|dawno|niedawno|chwil[eę]|troch[eę]|wieki|wieku)\s+temu\b",
    re.I,
)

# 跨语种同形词：印尼语/马来语 "temu" = "发现/会面/聚会"（如 temu bukti, temu kangen）
INDO_MEET_RE = re.compile(
    r"\btemu\s+(?:bukti|kangen|ramah|janji|wicara|karya|bual|duga|muka|"
    r"lawak|balik|warga|kader|akbar|alumni|nasional|usaha|mitra|konsultasi|"
    r"teknis|sapa|darat|kenal)\b",
    re.I,
)

# 人名 @提及（如 @Temu Mukora）
AT_TEMU_RE = re.compile(r"@temu\b", re.I)

# --- 强正向：真实 Temu 购物 / 开箱 / 测评 / 商品实测 ---
SHOPPING_ACTION_RE = re.compile(
    r"\b(?:haul|unbox(?:ing|ed)?|review(?:s|ing|ed)?|shopping|shopped|"
    r"bought|buy(?:ing)?|tried|trying|test(?:ed|ing)?|worth\s+it|"
    r"what\s+i\s+ordered|ordered\s+vs\.?\s+what\s+i\s+got|"
    r"expectation\s+vs\.?\s+reality|shopping\s+fails?|temu\s+(?:\w+\s+)?fails?|"
    r"freebies?|coupon\s*code|discount\s*code|promo\s*code|"
    r"remodel(?:ed|ing)?|built\s+(?:a|an|my)\b|camping\s+in|"
    r"compré|compre|probé|probe|probando|compras|comprinhas|comprei|"
    r"testei|testamos|recebidos|commande|acheté|déballage|"
    r"bestellt|getestet|auspacken|zakupy|δοκίμασα|купил|заказал|обзор|распаковка)\b|"
    r"开箱|测评|评测|实测|购物|网购|买(?:了|的|东西|来|到|过)|下单|购入|好物|"
    r"避雷|踩雷|翻车|值不值得买|值得买|试用|试吃|试穿|包裹|到货|优惠码|零元购|"
    r"購入品|買ってみた|買って|開封|レビュー|福袋|最低評価|写真詐欺|"
    r"бараа|захиалтал|paltarlar|ملابس|شراء|خرید",
    re.I,
)

SHOPPING_PRODUCT_RE = re.compile(
    r"\b(?:gadgets?|products?|items?|finds|must[- ]haves?|tech|electronics?|"
    r"clothes|clothing|outfits?|sweaters?|jackets?|dresses?|shoes?|sneakers?|"
    r"furniture|couch|sofa|chair|desk|lamp|decor|kitchen|cookware|appliances?|"
    r"makeup|skincare|beauty|jewelry|accessories|bags?|gifts?|toys?|squishy|"
    r"tools?|sawmill|tent|camping|camper|fitness|gym|console|consoles?|ps5|xbox|"
    r"laptop|tablet|pc|camera|headphones?|earbuds?|airpods|dyson|keyboard|mouse|"
    r"gaming\s+setup|food|snacks?|shrimp|boat|jet\s+boat|bike|scooter|"
    r"cheap(?:est)?\s+\w+|most\s+expensive\s+\w+|lowest\s+rated|scam\s+ads?|"
    r"productos?|produtos?|comida|ropa|regalos?|utensílios|"
    r"グッズ|商品|ノートpc|タブレット|衣服|家居|厨具|小家电|家具|沙发|椅子|"
    r"毛衣|夹克|数码|电子|工具|帐篷|游戏机|电脑|摄像头|食品|零食|捏捏乐|礼物|健身器材)\b|"
    r"(?:[\$£€¥]\s*\d+|\d+\s*(?:美元|英镑|欧元|日元|元|块))",
    re.I,
)

# 第一人称真实下单/购买句式（专门保护 "I ordered 15 cheap gadgets from Temu and tested them" 等边界句）
FIRST_PERSON_SHOPPING_RE = re.compile(
    r"(?:\b(?:i|we|my)\s+(?:just\s+)?(?:bought|ordered|tried|tested|built|spent|shopped|got|reviewed|unboxed)\b|"
    r"\bwhat\s+(?:i|we)\s+ordered\b|"
    r"\bthis\s+[\$£€¥]\d+.*\bfrom\s+temu\b|"
    r"\b(?:compré|probé|testei|testamos|comprei)\b|"
    r"(?:我|我们|博主).{0,12}(?:在\s*temu|从\s*temu|temu\s*上?).{0,10}(?:买|下单|购入|实测|试吃|试用|开箱|测评)|"
    r"temu\s*で.{0,24}(?:買っ|購入))",
    re.I,
)

# --- 强正向：Temu 电商平台 / 商业模式 / 卖家 / 供应链 / 监管 / 行业分析 ---
ECOMMERCE_RE = re.compile(
    r"\b(?:e-?commerce|business\s+model|supply\s+chain|cross[- ]border|"
    r"sellers?|merchants?|marketplace|dropshipping|fulfillment|warehouses?|"
    r"factory|factories|manufacturers?|pdd|pinduoduo|colin\s+huang|"
    r"earnings|revenue|profit|billions?|valuation|stock|market\s+share|"
    r"tariffs?|de\s+minimis|customs|regulat(?:ion|ory|ors?)|lawsuits?|"
    r"european\s+union|\beu\b|ftc|congress|investigation|data\s+privacy|"
    r"forced\s+labor|counterfeits?|contrefaçons|shein|amazon|aliexpress|"
    r"tiktok\s+shop|competit(?:ion|or|ors)|retail|shopping\s+app|fast\s+fashion|"
    r"subsid(?:y|ies)|ad\s+spend|super\s+bowl|logistics|shipping\s+costs?|"
    r"how\s+temu\s+(?:works|makes\s+money)|why\s+temu\s+is\s+so\s+cheap|"
    r"(?:truth|secrets?|dark\s+side|facts?)\s+(?:about|of|behind)\s+temu|"
    r"(?:rise\s+and\s+fall|downfall|collapse|chute\s+brutale|phénomène)\s+(?:of\s+|de\s+)?temu|"
    r"тайни\s+на\s+temu|comercio\s+electrónico|modelo\s+de\s+negocio|aranceles)\b|"
    r"电商|跨境(?:电商)?|商业模式|供应链|卖家|商家|入驻|半托管|全托管|"
    r"海外仓|本地仓|拼多多|黄峥|财报|营收|利润|市值|股价|关税|小额免税|"
    r"监管|欧盟|调查|诉讼|合规|希音|亚马逊|速卖通|低价模式|补贴|物流|出海|行业分析|"
    r"关于\s*temu\s*的.{0,8}(?:真相|秘密|事实)|temu\s*现象",
    re.I,
)

# --- 强负向：明确的贬损比喻 / 玩梗句式 ---
HARD_MEME_RE = re.compile(
    r"\bwhen\s+(?:you|u|ya)\s+(?:order(?:ed)?|buy|bought|get|got)\b.{0,80}\b(?:from|off|on)\s+temu\b|"
    r"\bmom[,:\s]+(?:can\s+we\s+have|we\s+have)\b.{0,80}\btemu\b|"
    r"\bwe\s+have\b.{0,60}\bat\s+home\b.{0,60}\btemu\b|"
    r"\bdollar\s*store\s*(?:/|or|vs\.?|and|&)?\s*temu\b|"
    r"\btemu\s*(?:/|or)\s*dollar\s*store\b|"
    r"\bwish\s*(?:/|or)\s*temu\s+(?:meme|memes|version|edition|joke)\b|"
    r"\b(?:bro|he|she|they|man|guy|dude)\s+(?:got|ordered|bought)\s+(?:his|her|their|a|an)\b.{0,50}\bfrom\s+temu\b|"
    r"\btemu\s+(?:meme|memes|slang|roast|parody|skit|joke|jokes)\b|"
    r"\b(?:meme|memes|parody|skit|roast)\s+(?:of\s+)?temu\b|"
    r"\bordered\s+(?:a|an|my|his|her|their|the)?\s*"
    r"(?:doctor|lawyer|cop|police|officer|security|bodyguard|girlfriend|boyfriend|"
    r"wife|husband|barber|haircut|trainer|coach|president|superhero|hero|villain|"
    r"batman|spider-?man|superman|iron\s*man|avengers|messi|ronaldo|drake|kanye|"
    r"lebron|jordan|taylor\s+swift|elon\s+musk|donald\s+trump|andrew\s+tate|"
    r"shark\s+tank|nba|nfl|ufc|wwe|olympics)\s+from\s+temu\b",
    re.I,
)

# "Temu version of ..." / "the Temu version" / "Temu版" 等贬损比喻
TEMU_VERSION_RE = re.compile(
    r"\b(?:the\s+|a\s+)?temu\s+(?:version|edition)\b|"
    r"\bversi[oó]n\s+(?:de\s+)?temu\b|"
    r"\btemu[- ]version\b|"
    r"temu\s*版",
    re.I,
)

# 借 Temu 讽刺人物/角色/概念（如 "Temu Drake", "Temu Sovereign Citizen", "Temu Napoleon Dynamite"）
DEROGATORY_PERSON_ROLE_RE = re.compile(
    r"\btemu\s+(?:drake|messi|ronaldo|batman|spider-?man|superman|iron\s*man|"
    r"avengers|lebron|jordan|kanye|taylor\s+swift|elon\s+musk|trump|biden|"
    r"andrew\s+tate|napoleon\s+dynamite|sovereign\s+citizen|john\s+wick|"
    r"jack\s+sparrow|gordon\s+ramsay|mr\.?\s*beast|pewdiepie|ishowspeed|"
    r"barbie|ken|shrek|goku|naruto|mario|sonic|pikachu|zack\s+\w+)\b|"
    r"\b(?:drake|messi|ronaldo|batman|spider-?man|superman|avengers|lebron|"
    r"kanye|elon\s+musk|napoleon\s+dynamite|zeydax)\s+(?:from|de|da|du)\s+temu\b",
    re.I,
)

# 喜剧 / 恶搞 / 玩梗 / reaction / 辟谣 / 执法拦截 / 政治讽刺等非购物语境信号
PARODY_CONTEXT_RE = re.compile(
    r"\b(?:parody|skit|skits|meme|memes|roast|roasting|prank|pranks|"
    r"comedy|humor|humour|gracioso|comedia|among\s*us|impostor|"
    r"debunking|pulled\s+over|gets\s+arrested|bodycam|mugshot|"
    r"pov:|reacting\s+to|repartidor\s+de\s+temu|"
    r"bombardea|ridículo|expulsa\s+a\s+todos)\b|"
    r"恶搞|玩梗|段子|鬼畜|家庭喜剧|脱口秀|吐槽某人|辟谣.*temu\s*版",
    re.I,
)

# 仅拿 Temu 作对比但并非购买/分析 Temu 本身的标题（如 "a site worse than temu"）
PASSING_COMPARE_RE = re.compile(
    r"\b(?:a\s+site|website|app|store)\s+(?:worse|cheaper|weirder)\s+than\s+temu\b",
    re.I,
)

# 纯讽刺/玩梗的 "from/de/da Temu" 泛化检测（当标题以 "from/de/da temu" 结尾或修饰人/事件，且无购物/电商信号）
MEME_TAGS = frozenset({
    "meme", "memes", "parody", "skit", "comedy", "humor", "humour",
    "roast", "prank", "amongus", "impostor", "satire", "funnyvideos",
})

REASON_LABELS = {
    "no-temu-mention": "正文与标题未提及 Temu 平台",
    "off-topic-channel": "仅频道名含 Temu，与购物/电商无关",
    "homonym-polish": "波兰语同形词 temu（意为“以前”）",
    "homonym-indonesian": "印尼/马来语同形词 temu（意为“发现/会面”）",
    "personal-name": "仅人名/@提及巧合",
    "derogatory-meme": "借 Temu 贬损/玩梗（如 Temu version / from Temu 梗）",
    "parody-skit": "恶搞/喜剧/段子/反应类非购物视频",
    "passing-mention": "仅顺带提及 Temu 作对比，非 Temu 购物或电商主题",
    "not-shopping-or-ecommerce": "缺少 Temu 购物或电商相关性证据",
}


# ---------------------------------------------------------------------------
# 3. 字段提取与相关性判定
# ---------------------------------------------------------------------------
def _extract_fields(video):
    """兼容 YouTube Data API 原始详情对象与已整理/翻译的 YOUTUBE_DATA 视频对象。"""
    if not isinstance(video, dict):
        return "", "", "", [], "", ""
    sn = video.get("snippet") if isinstance(video.get("snippet"), dict) else {}
    orig_title = str(video.get("titleOriginal") or sn.get("title") or "").strip()
    zh_title = str(video.get("title") or "").strip()
    if not orig_title:
        orig_title = zh_title
    title_blob = orig_title if not zh_title or zh_title == orig_title else f"{orig_title} {zh_title}"

    desc_parts = []
    for raw in (sn.get("description"), video.get("description"), video.get("intro")):
        if isinstance(raw, str) and raw.strip():
            desc_parts.append(raw.strip())
    summary = video.get("summary")
    if isinstance(summary, dict):
        for sec in summary.get("sections") or []:
            if isinstance(sec, dict) and isinstance(sec.get("text"), str) and sec["text"].strip():
                desc_parts.append(sec["text"].strip())
    desc_blob = "\n".join(desc_parts)

    raw_tags = sn.get("tags") if isinstance(sn.get("tags"), list) else video.get("tags")
    tags = [str(t).strip() for t in (raw_tags or []) if isinstance(t, str) and t.strip()]
    channel = str(sn.get("channelTitle") or video.get("channel") or "").strip()
    category_id = str(sn.get("categoryId") or video.get("categoryId") or "").strip()
    return orig_title, title_blob, desc_blob, tags, channel, category_id


def _has_meme_tag(tags, title_blob):
    lowered_tags = {re.sub(r"[^a-z0-9]+", "", t.lower()) for t in tags}
    if lowered_tags & MEME_TAGS:
        return True
    hashtags = {m.lower() for m in re.findall(r"#([a-z0-9_]+)", title_blob, re.I)}
    return bool(hashtags & MEME_TAGS)


def evaluate_video(video, *, query="Temu"):
    """评估视频是否满足检索主题相关性与反恶搞要求。

    返回：
        {
            "keep": bool,
            "reason": str | None,      # 拒收原因码；保留时为 None
            "category": str | None,    # "shopping" | "ecommerce" | "non-temu" | None
        }
    """
    if not is_temu_query(query):
        return {"keep": True, "reason": None, "category": "non-temu"}

    orig_title, title_blob, desc_blob, tags, channel, category_id = _extract_fields(video)
    tags_blob = " ".join(tags)
    content_blob = f"{title_blob}\n{desc_blob}\n{tags_blob}".strip()

    # 1. 必须在标题/简介/标签中真实提及 Temu（仅频道名含 Temu 视为人名巧合）
    title_has_temu = bool(TEMU_BRAND_RE.search(title_blob))
    content_has_temu = title_has_temu or bool(TEMU_BRAND_RE.search(desc_blob)) or bool(TEMU_BRAND_RE.search(tags_blob))
    if not content_has_temu:
        if channel and TEMU_BRAND_RE.search(channel):
            return {"keep": False, "reason": "off-topic-channel", "category": None}
        return {"keep": False, "reason": "no-temu-mention", "category": None}

    # 计算正向信号（标题权重高于简介，同时支持中英文与多语种）
    title_shopping_action = bool(SHOPPING_ACTION_RE.search(title_blob))
    title_shopping_product = bool(SHOPPING_PRODUCT_RE.search(title_blob))
    desc_shopping_action = bool(SHOPPING_ACTION_RE.search(desc_blob))
    desc_shopping_product = bool(SHOPPING_PRODUCT_RE.search(desc_blob))
    first_person_shopping = bool(FIRST_PERSON_SHOPPING_RE.search(title_blob))

    title_ecommerce = bool(ECOMMERCE_RE.search(title_blob))
    desc_ecommerce = bool(ECOMMERCE_RE.search(desc_blob))

    # 强购物信号：标题有购物动作，或第一人称下单+商品/价格，或标题有商品且正文有购物动作
    strong_shopping = (
        title_shopping_action
        or (first_person_shopping and (title_shopping_product or desc_shopping_product or desc_shopping_action))
        or (title_shopping_product and (desc_shopping_action or title_has_temu))
    )
    # 强电商信号：标题或正文明确讨论 Temu 商业/卖家/供应链/监管/竞争
    strong_ecommerce = title_ecommerce or (desc_ecommerce and title_has_temu)

    # 2. 跨语种同形词 & @人名巧合拦截
    if POLISH_AGO_RE.search(title_blob) or (POLISH_AGO_RE.search(desc_blob) and not (strong_shopping or strong_ecommerce)):
        return {"keep": False, "reason": "homonym-polish", "category": None}

    if INDO_MEET_RE.search(title_blob) and not (strong_shopping or strong_ecommerce):
        return {"keep": False, "reason": "homonym-indonesian", "category": None}

    # 标题中 temu 仅出现在 @Temu 人名提及中
    if AT_TEMU_RE.search(title_blob):
        stripped = AT_TEMU_RE.sub("", title_blob)
        if not TEMU_BRAND_RE.search(stripped) and not (strong_shopping or strong_ecommerce):
            return {"keep": False, "reason": "personal-name", "category": None}

    # 3. 明确恶搞 / 贬损比喻 / 玩梗拦截
    if HARD_MEME_RE.search(title_blob):
        return {"keep": False, "reason": "derogatory-meme", "category": None}

    if DEROGATORY_PERSON_ROLE_RE.search(title_blob):
        return {"keep": False, "reason": "derogatory-meme", "category": None}

    # "Temu version of ..." / "Temu版"：默认拦截，仅当属于第一人称真实购买/测评具体商品时放行
    if TEMU_VERSION_RE.search(title_blob):
        real_product_test = first_person_shopping and title_shopping_product and not PARODY_CONTEXT_RE.search(title_blob)
        if not real_product_test:
            return {"keep": False, "reason": "derogatory-meme", "category": None}

    # 仅拿 Temu 作对比而非讲 Temu 本身（如 "a site worse than temu"）
    if PASSING_COMPARE_RE.search(title_blob) and not (first_person_shopping or title_ecommerce):
        return {"keep": False, "reason": "passing-mention", "category": None}

    # 喜剧 / 恶搞 / 段子 / reaction / meme 标签语境拦截
    parody_cue = bool(PARODY_CONTEXT_RE.search(title_blob)) or _has_meme_tag(tags, title_blob)
    if parody_cue:
        # 例外：若标题明确是第一人称真实购物测评或严肃电商分析，且未命中上面硬玩梗，仍放行
        legit_override = (
            (first_person_shopping and (title_shopping_action or title_shopping_product))
            or title_ecommerce
        )
        if not legit_override:
            return {"keep": False, "reason": "parody-skit", "category": None}

    # Comedy 分类（YouTube categoryId=23）若缺乏强购物/电商证据，直接拦截
    if category_id == "23" and not (
        (first_person_shopping and (title_shopping_action or title_shopping_product))
        or title_shopping_action
        or title_ecommerce
    ):
        return {"keep": False, "reason": "parody-skit", "category": None}

    # 4. 正向相关性门禁：必须有明确 Temu 购物或 Temu 电商证据
    if strong_shopping and not title_ecommerce:
        return {"keep": True, "reason": None, "category": "shopping"}

    if strong_ecommerce:
        return {"keep": True, "reason": None, "category": "ecommerce"}

    if strong_shopping:
        return {"keep": True, "reason": None, "category": "shopping"}

    # 简介中具备完整购物/电商双信号（应对标题偏隐晦、如 "غیر ضروری‌ترین خریدهامون" 或 "Niech ktoś usunie TEMU"）
    if desc_shopping_action and desc_shopping_product and content_has_temu:
        return {"keep": True, "reason": None, "category": "shopping"}
    if desc_ecommerce and content_has_temu:
        return {"keep": True, "reason": None, "category": "ecommerce"}

    return {"keep": False, "reason": "not-shopping-or-ecommerce", "category": None}


def reject_reason(video, *, query="Temu"):
    """返回拒收原因码；符合相关性要求返回 None。"""
    return evaluate_video(video, query=query)["reason"]


def is_relevant_video(video, *, query="Temu"):
    """视频是否符合检索主题的相关性与反恶搞要求。"""
    return evaluate_video(video, query=query)["keep"]


def describe_reason(code):
    return REASON_LABELS.get(code, code or "")
