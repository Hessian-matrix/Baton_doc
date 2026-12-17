"""Check the current gettext extraction and both rendered sites."""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

import polib

HAN = re.compile(r"[\u3400-\u9fff]")
URL = re.compile(r"https?://[^\s<>\"')]+")
TECH = re.compile(r"(?<![\w.])(?:-?\d+\.\d+|\d+(?=\s*(?:bps|Hz|ms|kHz|Mbps|V)\b))(?![\d.])", re.I | re.ASCII)
BANNED = re.compile(r"\b(?:upper computer|upper machine|burn the firmware)\b", re.I)
# A translated control name may retain its original Chinese screenshot label.
UI_LABEL = re.compile(r'\([\w /-]*[\u3400-\u9fff][\w /-]*\)|“[\w /-]*[\u3400-\u9fff][\w /-]*”|["“]stereo3运行中(?:\.\.\.|…)["”]')


def catalogs(pots, translations, source):
    errors = []
    for pot in sorted(pots.rglob("*.pot")):
        name = pot.relative_to(pots).with_suffix(".po")
        if not any((source / name).with_suffix(s).is_file() for s in (".md", ".rst")):
            continue
        expected = [e for e in polib.pofile(pot) if HAN.search(e.msgid)]
        if not expected:
            continue
        path = translations / name
        actual = {e.msgid: e for e in polib.pofile(path)} if path.is_file() else {}
        for item in expected:
            entry = actual.get(item.msgid)
            loc = f"{name}:{item.occurrences[0][1] if item.occurrences else '?'}"
            if not entry or not entry.translated():
                errors.append(f"{loc}: missing English: {item.msgid[:135]}")
                continue
            text = entry.msgstr
            if HAN.search(UI_LABEL.sub("", text)):
                errors.append(f"{loc}: Chinese in English translation: {text[:135]}")
            if BANNED.search(text):
                errors.append(f"{loc}: use approved technical terminology: {text[:135]}")
            for token in sorted(set(URL.findall(item.msgid)) | set(TECH.findall(item.msgid))):
                if token not in text:
                    errors.append(f"{loc}: protected link or value missing: {token}")
    return errors


class Page(HTMLParser):
    def __init__(self, file):
        super().__init__()
        self.ids, self.links, self.switches, self.alternates, self.chinese = set(), [], [], {}, []
        self.lang = ""
        self.ignored = 0
        self.feed(file.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        if tag == "html":
            self.lang = attrs.get("lang", "")
        if tag in {"script", "style"}:
            self.ignored += 1
        if "id" in attrs:
            self.ids.add(attrs["id"])
        href = attrs.get("href")
        if tag == "link" and attrs.get("rel") == "alternate":
            self.alternates[attrs.get("hreflang")] = href
        if tag == "a" and href:
            self.links.append(href)
            if "hm-language-switch" in attrs.get("class", "").split():
                self.switches.append(href)
        if tag == "img" and attrs.get("src"):
            self.links.append(attrs["src"])
        for key in ("alt", "title", "aria-label"):
            if HAN.search(attrs.get(key, "")):
                self.chinese.append(attrs[key])

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.ignored -= 1
    def handle_data(self, text):
        if not self.ignored and HAN.search(UI_LABEL.sub("", text)) and text.strip() != "中文":
            self.chinese.append(text.strip())


def site(root, source):
    errors = []
    legacy = json.loads((source / "legacy-redirects.json").read_text(encoding="utf-8"))
    pages_by_language = {}
    for lang in ("zh", "en"):
        base = root / lang
        pages_by_language[lang] = {
            p.relative_to(base).as_posix(): Page(p) for p in base.rglob("*.html")
            if not p.relative_to(base).parts[0].startswith("_")
        }
    zh, en = pages_by_language["zh"], pages_by_language["en"]
    for old, new in legacy.items():
        if old not in zh or new not in zh or old in en:
            errors.append(f"invalid legacy redirect: {old} -> {new}")
    if "index.html" not in zh or (set(zh) - set(legacy)) != set(en):
        errors.append("Chinese and English page sets differ")
    for lang, pages in (("zh", zh), ("en", en)):
        other = "en" if lang == "zh" else "zh"
        for name, page in pages.items():
            if name in legacy:
                continue
            loc = f"{lang}/{name}"
            if not page.lang.startswith(lang):
                errors.append(f"{loc}: unexpected page language {page.lang}")
            if lang == "en" and page.chinese:
                errors.append(f"{loc}: visible Chinese: {page.chinese[:6]}")
            if not page.switches:
                errors.append(f"{loc}: missing language switch")
            targets = [(other, h) for h in page.switches]
            targets.extend((code, page.alternates.get(tag)) for code, tag in (("zh", "zh-CN"), ("en", "en")))
            for code, href in targets:
                target = urlsplit(urljoin('/' + loc, href or ''))
                suffix = '' if name == 'index.html' else name
                if not href or not unquote(target.path).endswith(f"/{code}/{suffix}"):
                    errors.append(f"{loc}: invalid {code} language link: {href}")
            for href in page.links:
                u = urlsplit(href)
                if u.scheme or u.netloc:
                    continue
                target = urlsplit(urljoin('/' + loc, href))
                path = unquote(target.path).lstrip("/")
                if path.endswith("/"):
                    path += "index.html"
                if not (root / path).is_file():
                    errors.append(f"{loc}: broken local link: {href}")
                elif target.fragment and path.startswith(lang + '/') and path[3:] in pages:
                    anchor = unquote(target.fragment)
                    if anchor not in pages[path[3:]].ids:
                        errors.append(f"{loc}: missing target anchor: {href}")
    return errors


if __name__ == "__main__":
    mode, *paths = sys.argv[1:]
    errors = {"catalogs": catalogs, "site": site}[mode](*map(Path, paths))
    for error in dict.fromkeys(errors):
        print(error, file=sys.stderr)
    if errors:
        sys.exit(1)
    print(f"Bilingual {mode} checks passed.")
