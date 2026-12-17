"""Shared Sphinx hooks for bilingual Baton manuals."""
import json
import os
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

from docutils import nodes
from sphinx.transforms.i18n import init_locale
from sphinx.transforms import SphinxTransform
from sphinx.util.nodes import extract_messages

HAN = re.compile(r"[\u3400-\u9fff]")


class TranslateVerbatim(SphinxTransform):
    # Run after Sphinx marks extra nodes and before its normal locale transform.
    default_priority = 19

    def apply(self, **kwargs):
        if self.config.language != "en":
            return
        catalog, _ = init_locale(
            [os.path.join(self.env.srcdir, p) for p in self.config.locale_dirs],
            "en", self.env.docname,
        )
        # Recommonmark parses a translated numbered paragraph as a list.
        # Keep plain-text nodes in their original structure and retain heading IDs.
        for node, source in list(extract_messages(self.document)):
            if not HAN.search(source) or not isinstance(node, (nodes.title, nodes.paragraph)):
                continue
            translated = catalog.gettext(source)
            if translated == source or not translated:
                continue
            plain = all(isinstance(child, nodes.Text) for child in node.children)
            if plain and (isinstance(node, nodes.title) or re.match(r"^\d+[.)] ", translated)):
                node.children = []
                node += nodes.Text(translated)
                node["translatable"] = False
            elif isinstance(node, nodes.title):
                literals = [child for child in node.children if isinstance(child, nodes.literal)]
                if len(literals) == 1 and all(isinstance(child, (nodes.Text, nodes.literal)) for child in node.children):
                    value = literals[0].astext()
                    if translated.count(value) == 1:
                        before, after = translated.split(value, 1)
                        node.children = []
                        node.extend([nodes.Text(before), literals[0], nodes.Text(after)])
                        node["translatable"] = False
        # recommonmark cannot parse Sphinx's reST wrapper for verbatim units.
        for node in self.document.findall(
            lambda n: isinstance(n, (nodes.raw, nodes.literal_block))
        ):
            source = node.rawsource or node.astext()
            if not node.get("translatable") or not HAN.search(source):
                continue
            translated = catalog.gettext(source)
            if translated != source:
                node.children = []
                node += nodes.Text(translated)
                node.rawsource = translated
                node["translatable"] = False


def page_context(app, pagename, template, context, doctree):
    page = "" if pagename == "index" else quote(pagename) + ".html"
    root = app.config.docs_public_root.rstrip("/")
    # The preview script serves both language trees from the same root.
    if app.config.docs_preview:
        root = "../" * (1 + pagename.count("/"))
    else:
        root += "/"
    context["docs_zh_url"] = root + "zh/" + page
    context["docs_en_url"] = root + "en/" + page
    context["docs_is_english"] = app.config.language == "en"


def legacy_pages(app, error):
    if error or app.builder.name != "html" or app.config.language == "en":
        return
    root = Path(app.outdir)
    legacy = json.loads(Path(app.srcdir, "legacy-redirects.json").read_text(encoding="utf-8"))
    for old, new in legacy.items():
        path = root / old
        if old[:-5] in app.env.found_docs or not (root / new).is_file():
            raise ValueError(f"Invalid legacy page mapping: {old!r} -> {new!r}")
        href = quote(os.path.relpath(root / new, path.parent))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            '<!doctype html><html lang="zh-CN"><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0; url={escape(href)}">'
            f'<link rel="canonical" href="{escape(href)}">'
            '<title>页面已移动</title>'
            f'<script>location.replace({json.dumps(href)} + location.search + location.hash);</script>'
            f'<a href="{escape(href)}">打开新页面</a></html>\n', encoding="utf-8",
        )


def setup(app):
    app.add_config_value("docs_public_root", "", "html")
    app.add_config_value("docs_preview", os.environ.get("DOCS_PREVIEW") == "1", "html")
    app.add_transform(TranslateVerbatim)
    app.connect("html-page-context", page_context)
    app.connect("build-finished", legacy_pages)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
