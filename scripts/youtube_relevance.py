#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YouTube Temu 视频检索词优化与相关性 / 反恶搞过滤。

目标：
  1. 凡检索词包含独立品牌词 Temu（如 Temu / Temu gadgets / Temu sellers / Temu unboxing）
     均启用 Temu 相关性与反恶搞规则；非 Temu 主题/关键词原样透传，不做干扰；
  2. 检索词层面精简为符合 YouTube Data API v3 规范的简单 OR 分支，每个分支显式带 Temu，
     不在检索阶段加入会误伤真实平替测评的负短语（细分交给后置精准分类器）；
  3. 结果层面双层判定：
     - 先剥离简介末尾纯导流/优惠码/下载 App 推广段落，避免无关视频借推广尾段混入；
     - 跨语种同形词（波兰语 rok temu / 印尼语 temu bukti）结合语境判断：剥离同形词短语后
       若仍含真实品牌 Temu（如 na Temu），不误杀；
     - 动作词分档：专有购物词与泛用词（test/review/翻车）解耦，泛用词必须绑定实体商品/购买；
       竞品平台名（Amazon/Shein）不能单独构成电商分析或覆写恶搞信号；
     - 区分「人物贬损梗」与「角色衍生实体商品/平替测评/品牌分析」，既拦截 Temu Einstein /
       El profesor de Temu / Temu爱因斯坦，也保护 Temu Batman costume / Temu Barbie doll /
       Temu版戴森吸尘器开箱实测 / When you order a camera from Temu: full unboxing and review。
"""

import re

# ---------------------------------------------------------------------------
# 1. 品牌词、主题判定与检索词构建
# ---------------------------------------------------------------------------

# 独立出现的 Temu 品牌词（允许紧邻中文/日文/符号/连字符，或 temuhaul/shoptemu 等复合标签，
# 但排除 temu 嵌在无关拉丁词内部，如 systemu / temuco / temur）
TEMU_BRAND_RE = re.compile(
    r"(?<![a-z])temu(?![a-z])|"
    r"(?<![a-z])temu(?=haul|finds|review|reviews|unboxing|shop|shopping|deals|fails|code|coupon|app)|"
    r"(?<=shop)temu(?![a-z])",
    re.I,
)

# 精简且符合 YouTube Data API v3 官方 `|` (OR) 语法的检索词：
# - 每个正向分支显式包含 Temu，避免括号分组解析不确定性
# - 不加 -"temu version" / -"dollar store" 等会提前误伤真实平替与比价测评的负词
TEMU_SHOPPING_POPULAR_QUERY = "Temu haul|Temu unboxing|Temu review|Temu shopping"
TEMU_SHOPPING_RECENT_QUERY = "Temu haul|Temu unboxing|Temu review|Temu 开箱|Temu 测评"
TEMU_ECOMMERCE_QUERY = "Temu ecommerce|Temu business|Temu seller|Temu 电商|Temu 跨境"


def is_temu_query(query):
    """判断当前搜索主题是否属于 Temu（含 Temu gadgets / Temu sellers / Temu unboxing 等子主题）。"""
    return bool(TEMU_BRAND_RE.search(str(query or "")))


def build_search_queries(query="Temu"):
    """为 YouTube Data API v3 构建 (q, order) 检索计划。

    - 裸 Temu 主题：拆为「购物测评（热门+最新）」与「电商/商业（热门）」三路简洁查询；
    - 带具体子意图的 Temu 查询（如 "Temu sellers"）：保留用户查询 + 两路排序；
    - 非 Temu 主题：保持原始两路检索（viewCount + date），纯透传不做改写。
    """
    q = str(query or "").strip() or "Temu"
    if not is_temu_query(q):
        return [(q, "viewCount"), (q, "date")]
    if re.fullmatch(r"#?temu", q, re.I):
        return [
            (TEMU_SHOPPING_POPULAR_QUERY, "viewCount"),
            (TEMU_SHOPPING_RECENT_QUERY, "date"),
            (TEMU_ECOMMERCE_QUERY, "viewCount"),
        ]
    return [(q, "viewCount"), (q, "date")]


# ---------------------------------------------------------------------------
# 2. 跨语种同形词、推广尾段清洗与核心正则库
# ---------------------------------------------------------------------------

# 波兰语 "temu" = "以前/之前"（如 300 lat temu, rok temu）
POLISH_AGO_RE = re.compile(
    r"\b(?:\d+\s+)?(?:lat|lata|rok|roku|miesi[aąeę]c[ye]?|miesi[eę]cy|"
    r"tydzie[nń]|tygodni[ea]?|dni|dzie[nń]|godzin[yę]?|minut[yę]?|"
    r"sekund[yę]?|dawno|niedawno|chwil[eę]|troch[eę]|wieki|wieku)\s+temu\b",
    re.I,
)

# 印尼语/马来语 "temu" = "发现/会面/聚会"（如 temu bukti, temu kangen）
INDO_MEET_RE = re.compile(
    r"\btemu\s+(?:bukti|kangen|ramah|janji|wicara|karya|bual|duga|muka|"
    r"lawak|balik|warga|kader|akbar|alumni|nasional|usaha|mitra|konsultasi|"
    r"teknis|sapa|darat|kenal)\b",
    re.I,
)

# 人名 @提及（如 @Temu Mukora）
AT_TEMU_RE = re.compile(r"@temu\b", re.I)

# 简介中的纯推广/下载 App/优惠码导流句（用于标题未提 Temu 时防止尾部广告误触发相关性）
AFFILIATE_SENTENCE_RE = re.compile(
    r"(?:download\s+(?:the\s+)?temu(?:\s+shopping)?\s+app|"
    r"(?:use|enter|search)\s+(?:my\s+)?(?:coupon|promo|discount|referral|invite)?\s*code|"
    r"click\s+(?:the\s+)?link\s+(?:below|in\s+bio)|"
    r"get\s+[\$£€¥]?\d+\s+(?:coupon|off|bundle)|"
    r"下载\s*temu|使用(?:我的)?(?:优惠码|折扣码|邀请码)|点击下方链接)",
    re.I,
)

# 简介中显式声明「非购物/纯模仿/纯恶搞」的否定句
NON_SHOPPING_DISCLAIMER_RE = re.compile(
    r"\b(?:no\s+(?:purchase|shopping|commerce|product\s+testing|marketplace\s+comparison)|"
    r"not\s+a\s+(?:product\s+review|shopping\s+video)|"
    r"no\s+hay\s+compras|no\s+una\s+compra|una\s+imitaci[oó]n\s+barata|"
    r"burlarse\s+del?\b|a\s+lookalike\b|football\s+match\s+blooper|football\s+parody)\b|"
    r"没有商品购买|不是商品|非购物|人物搞笑剪辑|低配的意思|与\s*temu\s*(?:购物|平台)?无关",
    re.I,
)

# 考试/球赛等非商品语境（防止 science test / test de física / goalkeeper review 触发购物）
NON_PRODUCT_TEST_RE = re.compile(
    r"\b(?:science|math|physics|chemistry|biology|history|iq|driving|spelling|fitness\s+exam)\s+test\b|"
    r"\btest\s+de\s+(?:f[ií]sica|matem[aá]ticas|qu[ií]mica|historia|ciencias|iq)\b|"
    r"\b(?:quiz|exam|goalkeeper|referee|football|soccer|basketball|match\s+blooper)\b|"
    r"连\s*1\s*\+\s*1\s*都不会|科学测试|物理测试|数学题",
    re.I,
)

# --- 专有购物动作词（本身即高度指向购物/开箱/下单，不含泛用 test/review/翻车） ---
EXCLUSIVE_SHOPPING_RE = re.compile(
    r"\b(?:haul|unbox(?:ing|ed)?|shopping|shopped|bought|purchas(?:ed|ing)|"
    r"what\s+(?:i|we)\s+ordered|ordered\s+vs\.?\s+what\s+(?:i|we)\s+got|"
    r"expectation\s+vs\.?\s+reality|shopping\s+fails?|temu\s+(?:christmas\s+|holiday\s+|shopping\s+)?fails?|"
    r"worth\s+it|freebies?|remodel(?:ed|ing)?|built\s+(?:a|an|my)\b|camping\s+in|"
    r"arrived\b|keeping\s+it|\b(?:months?|weeks?|years?)\s+later\b|temu\s+tech\b|"
    r"compré|compre|probé|probe|probando|compras|comprinhas|comprei|"
    r"testei|testamos|recebidos|commande|acheté|déballage|"
    r"bestellt|auspacken|zakupy|kupiłem|kupilem|δοκίμασα|купил|заказал|распаковка)\b|"
    r"开箱|网购|购物|买(?:了|的|东西|来|到|过|猫抓板)|下单|购入|好物|便宜能买吗|"
    r"值不值得买|值得买|试用|试吃|试穿|拆包裹|包裹|到货|优惠码|零元购|"
    r"購入品|買ってみた|買って|開封|福袋|最低評価|写真詐欺|"
    r"бараа|захиалтал|paltarlar|ملابس|شراء|خرید",
    re.I,
)

# --- 泛用测评/测试词（必须搭配实体商品或购买价格证据才算购物，不能单独触发） ---
GENERIC_EVAL_RE = re.compile(
    r"\b(?:review(?:s|ing|ed)?|test(?:ed|ing)?|tried|trying|honest\s+opinion|po\s+roku|"
    r"image\s+quality|battery\s+life|fabric|quality|worth\s+buying|estafa|обзор)\b|"
    r"测评|评测|实测|避雷|踩雷|翻车|吸力|续航|做工|质量|手感|吐槽.*商品|刷到.*商品|レビュー",
    re.I,
)

# --- 实体商品 / 价格 / 规格词 ---
SHOPPING_PRODUCT_RE = re.compile(
    r"\b(?:gadgets?|products?|items?|finds|must[- ]haves?|tech|electronics?|"
    r"clothes|clothing|outfits?|sweaters?|jackets?|dresses?|shoes?|sneakers?|costume|cosplay|"
    r"doll|dolls|plush|action\s+figure|toys?|squishy|lego|mocs?|board\s+game|card\s+game|tabletop\s+game|"
    r"furniture|couch|sofa|chair|desk|lamp|decor|kitchen|cookware|appliances?|vacuum|"
    r"makeup|skincare|beauty|jewelry|accessories|bags?|gifts?|"
    r"tools?|sawmill|tent|camping|camper|fitness|gym|console|consoles?|ps5|xbox|"
    r"laptop|tablet|pc|camera|kamer[aę]|headphones?|earbuds?|airpods|dyson|keyboard|mouse|"
    r"gaming\s+setup|food|snacks?|shrimp|boat|jet\s+boat|bike|scooter|knives|garden|homeware|"
    r"cheap(?:est)?\s+(?:gadgets?|tech|items?|products?|gifts?|consoles?|camera|pc|clothes|stuff)|"
    r"most\s+expensive\s+\w+|lowest\s+rated|scam\s+ads?|dupes?|"
    r"productos?|produtos?|c[aá]mara|comida|ropa|regalos?|utens[ií]lios)\b|"
    r"グッズ|商品|ノートpc|タブレット|吸尘器|戴森|耳机|相机|衣服|裙子|包|家居|厨具|小家电|家具|沙发|椅子|"
    r"毛衣|夹克|数码|电子|工具|帐篷|游戏机|电脑|摄像头|食品|零食|捏捏乐|礼物|健身器材|猫抓板|蒸笼|玩偶|手办|服装|"
    r"(?:[\$£€¥]\s*\d+|\d+\s*(?:美元|英镑|欧元|日元|兹罗提|元|块))",
    re.I,
)

# 角色周边实体商品词（如 Temu Batman costume / Temu Barbie doll，保护不被人物梗误杀）
MERCH_PRODUCT_RE = re.compile(
    r"\b(?:costume|cosplay|doll|dolls|toy|toys|figure|figurine|plush|plushie|mask|"
    r"shirt|t-shirt|hoodie|jacket|mug|poster|lego|merch|merchandise|keychain|backpack|shoes|sneakers)\b|"
    r"玩偶|手办|公仔|模型|服装|战衣|面具|周边|卫衣|毛绒",
    re.I,
)

# 第一人称真实下单/购买句式
FIRST_PERSON_SHOPPING_RE = re.compile(
    r"(?:\b(?:i|we|my)\s+(?:actually\s+|just\s+)?(?:bought|purchased|ordered|paid|tried|tested|built|spent|shopped|reviewed|unboxed)\b|"
    r"\bwhat\s+(?:i|we)\s+ordered\b|"
    r"\bthis\s+[\$£€¥]\d+.*\bfrom\s+temu\b|"
    r"\b(?:compré|probé|testei|testamos|comprei|kupiłem|kupilem)\b|"
    r"(?:我|我们|博主).{0,12}(?:在\s*temu|从\s*temu|temu\s*上?).{0,10}(?:买|下单|购入|实测|试吃|试用|开箱|测评)|"
    r"temu\s*で.{0,24}(?:買っ|購入))",
    re.I,
)

# --- 核心 Temu 电商 / 平台商业分析词（不含单独出现的竞品名 Amazon/Shein） ---
CORE_ECOMMERCE_RE = re.compile(
    r"\b(?:e-?commerce|business\s+(?:model|strategy|analysis)|pricing\s+strategy|expansion\s+strategy|"
    r"brand\s+reputation|supply\s+chain|cross[- ]border|"
    r"sellers?|merchants?|marketplace|dropshipping|fulfillment|warehouses?|"
    r"factory|factories|manufacturers?|pdd|pinduoduo|colin\s+huang|"
    r"earnings|revenue|profit|billions?|valuation|stock|market\s+share|"
    r"tariffs?|de\s+minimis|customs|regulat(?:ion|ory|ors?)|lawsuits?|"
    r"european\s+union|ftc|congress|investigation|data\s+privacy|"
    r"forced\s+labor|counterfeits?|contrefaçons|"
    r"competit(?:ion|or|ors)|retail|fast\s+fashion|"
    r"subsid(?:y|ies)|ad\s+spend|super\s+bowl|logistics|shipping\s+costs?|"
    r"how\s+temu\s+(?:works|makes\s+money)|why\s+temu\s+(?:is\s+so\s+cheap|prices?)|"
    r"(?:truth|secrets?|dark\s+side|facts?)\s+(?:about|of|behind)\s+temu|"
    r"(?:rise\s+and\s+fall|downfall|collapse|chute\s+brutale|phénomène)\s+(?:of\s+|de\s+)?temu|"
    r"тайни\s+на\s+temu|comercio\s+electrónico|modelo\s+de\s+negocio|aranceles)\b|"
    r"电商|跨境(?:电商)?|商业模式|商业策略|供应链|卖家|商家|入驻|半托管|全托管|"
    r"海外仓|本地仓|拼多多|黄峥|财报|营收|利润|市值|股价|关税|小额免税|"
    r"监管|欧盟|合规|低价模式|补贴|物流|出海|行业分析|品牌口碑|"
    r"关于\s*temu\s*的.{0,8}(?:真相|秘密|事实)|temu\s*现象",
    re.I,
)

# 竞品平台名（必须与电商/市场/竞争分析语境共同出现，绝不能单独覆写 parody）
COMPETITOR_BRAND_RE = re.compile(
    r"\b(?:shein|amazon|aliexpress|tiktok\s+shop)\b|希音|亚马逊|速卖通",
    re.I,
)
COMMERCE_COMPARE_CUE_RE = re.compile(
    r"\b(?:vs\.?|versus|battle|war|rival|compet|market|price|pricing|shipping|shopping|seller|business|retail)\b|"
    r"对比|竞争|大战|市场|价格|商家|平台|购物",
    re.I,
)

# --- 负向：贬损比喻 / 玩梗 / 人物低配梗 / 喜剧短剧 ---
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
    r"wife|husband|barber|haircut|trainer|coach|president|superhero|hero|villain|goalkeeper|professor|teacher|"
    r"batman|spider-?man|superman|iron\s*man|avengers|messi|ronaldo|drake|kanye|"
    r"lebron|jordan|taylor\s+swift|elon\s+musk|donald\s+trump|andrew\s+tate|einstein|"
    r"shark\s+tank|nba|nfl|ufc|wwe|olympics)\s+from\s+temu\b",
    re.I,
)

# "Temu version of ..." / "Temu版..." 等贬损比喻
TEMU_VERSION_RE = re.compile(
    r"\b(?:the\s+|a\s+)?temu\s+(?:version|edition)\b|"
    r"\bversi[oó]n\s+(?:de\s+)?temu\b|"
    r"\btemu[- ]version\b|"
    r"temu\s*版",
    re.I,
)

# 人物/角色/职业贬损构式（涵盖英、西、中常见构式，不依赖枚举所有人名）
PERSON_ROLE_NOUNS = (
    r"drake|messi|ronaldo|batman|spider-?man|superman|iron\s*man|avengers|lebron|jordan|"
    r"kanye|taylor\s+swift|elon\s+musk|trump|biden|andrew\s+tate|napoleon\s+dynamite|"
    r"sovereign\s+citizen|john\s+wick|jack\s+sparrow|gordon\s+ramsay|mr\.?\s*beast|"
    r"pewdiepie|ishowspeed|barbie|ken|shrek|goku|naruto|mario|sonic|pikachu|einstein|"
    r"zack\s+\w+|zeydax|goalkeeper|professor|profesor|teacher|doctor|lawyer|cop|police|"
    r"barber|coach|referee|bodyguard|plumber|chef|pilot|president|genius|爱因斯坦|蝙蝠侠|梅西|钢铁侠|蜘蛛侠"
)
DEROGATORY_PERSON_ROLE_RE = re.compile(
    rf"\btemu\s+(?:{PERSON_ROLE_NOUNS})\b|"
    rf"\b(?:{PERSON_ROLE_NOUNS})\s+(?:from|de|da|du)\s+temu\b|"
    r"\bel\s+temu\s+de\s+[a-z\u00c0-\u024f]+|"
    rf"\b(?:el|la|un|una)\s+(?:{PERSON_ROLE_NOUNS})\s+de\s+temu\b|"
    rf"temu\s*(?:版)?(?:爱因斯坦|蝙蝠侠|梅西|钢铁侠|蜘蛛侠|老师|教授|门将|律师|医生)",
    re.I,
)

# 喜剧 / 恶搞 / 玩梗 / reaction / 辟谣 / 执法拦截 / 政治讽刺语境
PARODY_CONTEXT_RE = re.compile(
    r"\b(?:parody|skit|skits|meme|memes|roast|roasting|prank|pranks|"
    r"comedy|humor|humour|gracioso|comedia|among\s*us|impostor|backrooms|"
    r"debunking|pulled\s+over|gets\s+arrested|bodycam|mugshot|"
    r"pov:|reacting\s+to|repartidor\s+de\s+temu|"
    r"bombardea|ridículo|expulsa\s+a\s+todos)\b|"
    r"恶搞|玩梗|段子|鬼畜|家庭喜剧|脱口秀|吐槽某人|辟谣.*temu\s*版",
    re.I,
)

# 仅拿 Temu 作对比而非讲 Temu 本身（如 "a site worse than temu"）
PASSING_COMPARE_RE = re.compile(
    r"\b(?:a\s+site|website|app|store)\s+(?:worse|cheaper|weirder)\s+than\s+temu\b",
    re.I,
)

MEME_TAGS = frozenset({
    "meme", "memes", "parody", "skit", "comedy", "humor", "humour",
    "roast", "prank", "amongus", "impostor", "satire", "funnyvideos", "backrooms",
})

REASON_LABELS = {
    "no-temu-mention": "正文与标题未提及 Temu 平台",
    "off-topic-channel": "仅频道名含 Temu，与购物/电商无关",
    "affiliate-only": "仅简介末尾含 Temu 推广/优惠码，视频主题与 Temu 无关",
    "homonym-polish": "波兰语同形词 temu（意为“以前”）",
    "homonym-indonesian": "印尼/马来语同形词 temu（意为“发现/会面”）",
    "personal-name": "仅人名/@提及巧合",
    "derogatory-meme": "借 Temu 贬损/玩梗（如 Temu version / from Temu / 人物低配梗）",
    "parody-skit": "恶搞/喜剧/段子/反应类非购物视频",
    "passing-mention": "仅顺带提及 Temu 作对比，非 Temu 购物或电商主题",
    "not-shopping-or-ecommerce": "缺少 Temu 购物或电商相关性证据",
}


# ---------------------------------------------------------------------------
# 3. 文本提取与相关性判定
# ---------------------------------------------------------------------------
def _strip_affiliate_tail(desc_text, title_has_temu):
    """标题未提 Temu 时，剥离简介里的纯导流/下载 App/优惠码句，防止无关视频混入。"""
    if not desc_text or title_has_temu:
        return desc_text
    kept_lines = []
    for line in desc_text.splitlines():
        parts = re.split(r"(?<=[.!?。！？])\s+", line.strip())
        clean_parts = [p for p in parts if p and not AFFILIATE_SENTENCE_RE.search(p)]
        if clean_parts:
            kept_lines.append(" ".join(clean_parts))
    return "\n".join(kept_lines)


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


def _has_brand_after_homonym_strip(text, homonym_re):
    """剥离跨语种同形词短语后，检查是否仍存在独立的 Temu 品牌词。"""
    return bool(TEMU_BRAND_RE.search(homonym_re.sub(" ", text or "")))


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

    orig_title, title_blob, raw_desc, tags, channel, category_id = _extract_fields(video)
    tags_blob = " ".join(tags)
    title_has_temu = bool(TEMU_BRAND_RE.search(title_blob))
    raw_desc_has_temu = bool(TEMU_BRAND_RE.search(raw_desc))

    # 剥离标题无 Temu 时的尾部推广导流句
    desc_blob = _strip_affiliate_tail(raw_desc, title_has_temu)
    desc_has_temu = bool(TEMU_BRAND_RE.search(desc_blob))
    tags_has_temu = bool(TEMU_BRAND_RE.search(tags_blob))
    content_has_temu = title_has_temu or desc_has_temu or tags_has_temu

    # 1. 必须在标题/有效简介/标签中真实提及 Temu
    if not content_has_temu:
        if raw_desc_has_temu:
            return {"keep": False, "reason": "affiliate-only", "category": None}
        if channel and TEMU_BRAND_RE.search(channel):
            return {"keep": False, "reason": "off-topic-channel", "category": None}
        return {"keep": False, "reason": "no-temu-mention", "category": None}

    combined_blob = f"{title_blob}\n{desc_blob}".strip()

    # 2. 跨语种同形词（语境化：剥离同形词短语后若仍有品牌 Temu，如 "na Temu ... rok temu"，不误杀）
    if POLISH_AGO_RE.search(title_blob) and not _has_brand_after_homonym_strip(title_blob, POLISH_AGO_RE):
        return {"keep": False, "reason": "homonym-polish", "category": None}
    if POLISH_AGO_RE.search(desc_blob) and not title_has_temu and not _has_brand_after_homonym_strip(desc_blob, POLISH_AGO_RE):
        return {"keep": False, "reason": "homonym-polish", "category": None}

    if INDO_MEET_RE.search(title_blob) and not _has_brand_after_homonym_strip(title_blob, INDO_MEET_RE):
        return {"keep": False, "reason": "homonym-indonesian", "category": None}

    # 标题中 temu 仅出现在 @Temu 人名提及中
    if AT_TEMU_RE.search(title_blob):
        stripped = AT_TEMU_RE.sub("", title_blob)
        if not TEMU_BRAND_RE.search(stripped):
            return {"keep": False, "reason": "personal-name", "category": None}

    # 3. 简介显式声明非购物/模仿/恶搞（如 "no purchase", "没有商品购买", "no hay compras"）
    explicit_non_shopping = bool(NON_SHOPPING_DISCLAIMER_RE.search(desc_blob))
    non_product_test = bool(NON_PRODUCT_TEST_RE.search(combined_blob))

    # 4. 计算正向信号（严格区分专有购物词 vs 泛用词，核心电商词 vs 竞品平台名）
    title_excl_shopping = bool(EXCLUSIVE_SHOPPING_RE.search(title_blob))
    desc_excl_shopping = bool(EXCLUSIVE_SHOPPING_RE.search(desc_blob))
    title_generic_eval = bool(GENERIC_EVAL_RE.search(title_blob)) and not non_product_test
    desc_generic_eval = bool(GENERIC_EVAL_RE.search(desc_blob)) and not non_product_test

    title_product = bool(SHOPPING_PRODUCT_RE.search(title_blob))
    desc_product = bool(SHOPPING_PRODUCT_RE.search(desc_blob))
    any_product = title_product or desc_product
    has_merch_product = bool(MERCH_PRODUCT_RE.search(combined_blob))
    first_person_shopping = bool(FIRST_PERSON_SHOPPING_RE.search(combined_blob))

    # 强真实购物证据：非显式非购物声明，且有明确商品/购买+开箱测评实测
    strong_real_shopping = (not explicit_non_shopping) and (
        (title_excl_shopping and (any_product or title_has_temu))
        or (desc_excl_shopping and any_product and title_has_temu and not non_product_test)
        or ((title_generic_eval or desc_generic_eval) and any_product and (first_person_shopping or title_excl_shopping or desc_excl_shopping))
        or (title_product and (title_generic_eval or desc_excl_shopping))
        or (first_person_shopping and title_product and title_has_temu and not non_product_test)
        or (first_person_shopping and any_product and (title_excl_shopping or desc_excl_shopping or title_generic_eval or desc_generic_eval))
    )

    # 核心电商/平台商业分析（竞品名需配合商业对比语境，且不能在恶搞声明下成立）
    parody_cue = bool(PARODY_CONTEXT_RE.search(title_blob)) or _has_meme_tag(tags, title_blob)
    title_core_ecom = bool(CORE_ECOMMERCE_RE.search(title_blob))
    desc_core_ecom = bool(CORE_ECOMMERCE_RE.search(desc_blob))
    competitor_ecom = (
        bool(COMPETITOR_BRAND_RE.search(title_blob))
        and bool(COMMERCE_COMPARE_CUE_RE.search(combined_blob))
        and not parody_cue
        and not explicit_non_shopping
    )
    strong_ecommerce = (not explicit_non_shopping) and (
        title_core_ecom
        or competitor_ecom
        or (desc_core_ecom and title_has_temu and not parody_cue)
    )

    # 5. 显式非购物/纯恶搞声明直接拦截
    if explicit_non_shopping and not strong_ecommerce:
        return {"keep": False, "reason": "derogatory-meme", "category": None}

    # 6. 贬损比喻 / 玩梗 / 人物低配梗拦截（含真实实体商品平替 & 品牌商业分析保护）
    if HARD_MEME_RE.search(title_blob):
        # 保护真实下单开箱测评（如 "When you order a camera from Temu: full unboxing and review"）
        real_unbox_override = (
            any_product
            and (title_excl_shopping or desc_excl_shopping or first_person_shopping)
            and (title_generic_eval or desc_generic_eval or title_excl_shopping)
            and not parody_cue
            and not non_product_test
        )
        if not real_unbox_override:
            return {"keep": False, "reason": "derogatory-meme", "category": None}

    if DEROGATORY_PERSON_ROLE_RE.search(title_blob):
        # 保护角色衍生实体商品（如 "Temu Batman costume review" / "Temu Barbie doll unboxing"）
        real_merch_override = (
            has_merch_product
            and (title_excl_shopping or desc_excl_shopping or title_generic_eval or desc_generic_eval)
            and not parody_cue
            and not non_product_test
        )
        if not real_merch_override:
            return {"keep": False, "reason": "derogatory-meme", "category": None}

    if TEMU_VERSION_RE.search(title_blob):
        # 保护具体商品平替测评（如 "Temu version of AirPods: unboxing and review" / "Temu版戴森吸尘器开箱实测"）
        # 以及讨论 "Temu version" 口碑影响的严肃商业/卖家分析
        real_product_override = (
            any_product
            and (title_excl_shopping or desc_excl_shopping or title_generic_eval or desc_generic_eval)
            and not parody_cue
            and not non_product_test
        )
        if not (real_product_override or strong_ecommerce):
            return {"keep": False, "reason": "derogatory-meme", "category": None}

    # 仅拿 Temu 作对比而非讲 Temu 本身（如 "a site worse than temu"）
    if PASSING_COMPARE_RE.search(title_blob) and not (first_person_shopping or title_core_ecom):
        return {"keep": False, "reason": "passing-mention", "category": None}

    # 喜剧 / 恶搞 / 段子 / reaction / meme 标签语境拦截
    if parody_cue:
        legit_override = (
            (first_person_shopping and any_product and (title_excl_shopping or title_generic_eval))
            or title_core_ecom
        )
        if not legit_override:
            return {"keep": False, "reason": "parody-skit", "category": None}

    # Comedy 分类（YouTube categoryId=23）若缺乏明确购物或电商证据，直接拦截
    if category_id == "23" and not (strong_real_shopping or strong_ecommerce):
        return {"keep": False, "reason": "parody-skit", "category": None}

    # 7. 正向相关性门禁：必须有明确 Temu 购物或 Temu 电商证据
    # 购物优先于简介偶发电商词（避免商品实测因简介提一句调查被归类为 ecommerce）
    if strong_real_shopping and not title_core_ecom:
        return {"keep": True, "reason": None, "category": "shopping"}

    if strong_ecommerce:
        return {"keep": True, "reason": None, "category": "ecommerce"}

    if strong_real_shopping:
        return {"keep": True, "reason": None, "category": "shopping"}

    # 简介中具备明确商品 + 购物/浏览选品双信号（应对标题隐晦如 "Niech ktoś usunie TEMU💀" / "غیر ضروری‌ترین خریدهامون"）
    if desc_product and (desc_excl_shopping or desc_generic_eval) and content_has_temu and not non_product_test:
        return {"keep": True, "reason": None, "category": "shopping"}

    return {"keep": False, "reason": "not-shopping-or-ecommerce", "category": None}


def reject_reason(video, *, query="Temu"):
    """返回拒收原因码；符合相关性要求返回 None。"""
    return evaluate_video(video, query=query)["reason"]


def is_relevant_video(video, *, query="Temu"):
    """视频是否符合检索主题的相关性与反恶搞要求。"""
    return evaluate_video(video, query=query)["keep"]


def describe_reason(code):
    return REASON_LABELS.get(code, code or "")
