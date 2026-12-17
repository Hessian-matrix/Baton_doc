# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / '_ext'))
language = 'en' if os.environ.get('DOCS_LANGUAGE') == 'en' else 'zh_CN'
docs_public_root = 'https://baton-doc.readthedocs.io/en/baton_mini/'
locale_dirs = ['locales/']
gettext_compact = False
gettext_additional_targets = ['raw', 'literal-block']

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'Baton Mini Developer Guide' if language == 'en' else 'Baton Mini 开发者文档'
copyright = '2024, hessian'
author = 'hessian'
release = '0.0'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'recommonmark',
    'sphinx_markdown_tables',
    'bilingual',
]

templates_path = ['_templates']
exclude_patterns = []
# Keep existing unlisted pages accessible without changing the homepage tree.
orphan_pages = ['SDK_Demo/HTTP_Demo', 'SDK_Demo/protocol', 'application/ntp-sync',
                'application/index', 'bag-recording']


# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_book_theme'
html_show_sourcelink = False
html_css_files = ['custom.css']
html_theme_options = {
    'use_repository_button': False,
    'use_issues_button': False,
    'use_edit_page_button': False,
    'use_download_button': False,
    'home_page_in_toc': True,
    'show_navbar_depth': 1,
    'navbar_persistent': ['language-switcher.html', 'search-button-field'],
}
html_static_path = ['_static']


def keep_unlisted_pages(app, doctree):
    if app.env.docname in orphan_pages:
        app.env.metadata[app.env.docname]['orphan'] = True


def setup(app):
    app.connect('doctree-read', keep_unlisted_pages)

