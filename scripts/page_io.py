"""内联数据的读写边界。只接受标记内的赋值，整页写好后才替换原文件。"""
import json
import math
import os
import re
import shutil
import stat
import tempfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


def _finite_number(text):
    number = float(text)
    if not math.isfinite(number):
        raise ValueError("数据中包含非有限数字")
    return number


STRICT_JSON = json.JSONDecoder(parse_constant=_finite_number, parse_float=_finite_number)


def inline_json(data, *, pretty=False):
    options = {"indent": 2} if pretty else {"separators": (",", ":")}
    text = json.dumps(data, ensure_ascii=False, allow_nan=False, **options)
    # 防止标题、字幕等在 HTML 解析阶段提前闭合 script 或伪造标记。
    return text.replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")


def valid_day(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def valid_minute(value):
    return (isinstance(value, str) and len(value) == 16 and valid_day(value[:10])
            and re.fullmatch(r"T(?:[01]\d|2[0-3]):[0-5]\d", value[10:]) is not None)


def balanced_object(src, name):
    """兼容现有工具。跳过字符串中出现的花括号和转义引号。"""
    pos = src.index("{", src.index(name))
    depth = 0
    quote, escaped = "", False
    for k in range(pos, len(src)):
        if quote:
            if escaped:
                escaped = False
            elif src[k] == "\\":
                escaped = True
            elif src[k] == quote:
                quote = ""
        elif src[k] in ("'", '"'):
            quote = src[k]
        elif src[k] == "{":
            depth += 1
        elif src[k] == "}":
            depth -= 1
            if depth == 0:
                return pos, k + 1
    raise ValueError("%s 的花括号不配平" % name)


def eval_js_object(literal):
    """兼容旧版 Steam 和视频块里的无引号键，不执行 JavaScript。"""
    try:
        return STRICT_JSON.decode(literal)
    except json.JSONDecodeError:
        tokens = r'"(?:[^"\\]|\\.)*"|(\b[a-zA-Z_]\w*)(?=\s*:)'
        quoted = re.sub(tokens, lambda m: json.dumps(m[1]) if m[1] else m[0], literal)
        return STRICT_JSON.decode(quoted)


def read_block(html, name):
    """返回数据、起始标记位置和末尾标记位置。标记重复或跨块时拒绝写入。"""
    start = "/* <<<%s_START>>> */" % name
    end = "/* <<<%s_END>>> */" % name
    if html.count(start) != 1 or html.count(end) != 1:
        raise ValueError("%s 标记缺失或重复" % name)
    s, e = html.index(start), html.index(end)
    block = html[s + len(start):e]
    match = re.match(r"\s*const\s+" + re.escape(name) + r"\s*=\s*", block)
    if not match:
        raise ValueError("%s 赋值缺失或标记错位" % name)
    literal = block[match.end():]
    if name == "SEED_DATA":
        # 标题、摘要可以包含 ];，不能依靠非贪婪正则截取 JSON。
        data, stop = STRICT_JSON.raw_decode(literal)
        tail = r'\s*;\s*const\s+DATA_VERSION\s*=\s*"[^"]*"\s*;\s*'
        if not isinstance(data, list) or not re.fullmatch(tail, literal[stop:]):
            raise ValueError("SEED_DATA 数组或 DATA_VERSION 赋值异常")
    else:
        if not literal.startswith("{") or not literal.rstrip().endswith(";"):
            raise ValueError("%s 对象赋值异常" % name)
        data = eval_js_object(literal.rstrip()[:-1])
    return data, s, e


def read_seed(html):
    return read_block(html, "SEED_DATA")


def render_block(html, name, data, start, end, *, version=None):
    """复用 read_block 给出的边界，只替换对应数据块，不经正则替换字符串。"""
    head = "/* <<<%s_START>>> */" % name
    body = inline_json(data, pretty=(name != "YOUTUBE_DATA"))
    rendered = "%s\nconst %s = %s;\n" % (head, name, body)
    if name == "SEED_DATA":
        if version is None:
            # 存量补译保留抓取版本。
            version = re.search(r'const\s+DATA_VERSION\s*=\s*"([^"]*)"\s*;\s*$', html[start:end])[1]
        rendered += "const DATA_VERSION = %s;\n" % inline_json(version)
    return html[:start] + rendered + html[end:]


def atomic_write(path, text):
    """临时文件与目标同目录，保证替换不会跨文件系统。"""
    path = Path(path)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o600
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


def backup_page(path, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y%m%d-%H%M%S-%f")
    dest = folder / ("index-%s.html" % stamp)
    shutil.copy2(path, dest)
    snapshots = sorted(f for f in folder.glob("index-*.html")
                       if re.fullmatch(r"index-\d{8}-\d{6}(?:-\d{6})?\.html", f.name))
    for old in snapshots[:-10]:
        try:
            old.unlink()
        except OSError:
            pass
    return str(dest)


def save_page(path, original, revised, backup=None, on_success=None):
    """只锁提交阶段，抓取或翻译期间有其他写入时保留较新的页面。"""
    path = Path(path)
    lock = None
    try:
        if os.name == "posix":
            import fcntl
            # 替换会改变文件的 inode。使用目录锁使并行脚本始终锁定同一对象。
            lock = os.open(path.parent, os.O_RDONLY)
            fcntl.flock(lock, fcntl.LOCK_EX)
        if path.read_text(encoding="utf-8") != original:
            raise RuntimeError("index.html 在更新期间发生变化，已保留新版本，请重新运行本次更新")
        if revised != original:
            if backup:
                backup()
            atomic_write(path, revised)
        if on_success:
            on_success()
    finally:
        if lock is not None:
            os.close(lock)
