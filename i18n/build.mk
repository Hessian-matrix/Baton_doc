PYTHON ?= python3
SPHINXINTL ?= sphinx-intl
SITE = $(BUILDDIR)/site
POT = $(BUILDDIR)/gettext
LOCALES = $(SOURCEDIR)/locales

.PHONY: html-zh html-en gettext i18n-update i18n-check bilingual hosted linkcheck-zh linkcheck-en
html-zh:
	@DOCS_LANGUAGE=zh_CN $(SPHINXBUILD) -b html -d "$(BUILDDIR)/doctrees-zh" "$(SOURCEDIR)" "$(SITE)/zh" $(SPHINXOPTS) $(O)
html-en:
	@DOCS_LANGUAGE=en $(SPHINXBUILD) -E -b html -d "$(BUILDDIR)/doctrees-en" "$(SOURCEDIR)" "$(SITE)/en" $(SPHINXOPTS) $(O)
gettext:
	@DOCS_LANGUAGE=zh_CN $(SPHINXBUILD) -E -b gettext -d "$(BUILDDIR)/doctrees-gettext" "$(SOURCEDIR)" "$(POT)"
i18n-update: gettext
	@$(SPHINXINTL) update -p "$(POT)" -l en -d "$(LOCALES)"
i18n-check: gettext
	@$(PYTHON) i18n/check.py catalogs "$(POT)" "$(LOCALES)/en/LC_MESSAGES" "$(SOURCEDIR)"
bilingual: i18n-check html-zh html-en
	@$(PYTHON) i18n/check.py site "$(SITE)" "$(SOURCEDIR)"
linkcheck-zh:
	@DOCS_LANGUAGE=zh_CN $(SPHINXBUILD) -W --keep-going -b linkcheck "$(SOURCEDIR)" "$(BUILDDIR)/linkcheck-zh"
linkcheck-en:
	@DOCS_LANGUAGE=en $(SPHINXBUILD) -W --keep-going -b linkcheck "$(SOURCEDIR)" "$(BUILDDIR)/linkcheck-en"

hosted: export DOCS_PREVIEW = 0
hosted: bilingual
	@test -n "$(READTHEDOCS_OUTPUT)"
	@mkdir -p "$(READTHEDOCS_OUTPUT)/html"
	@cp -a "$(SITE)/zh/." "$(READTHEDOCS_OUTPUT)/html/"
	@cp -a "$(SITE)/zh" "$(SITE)/en" "$(READTHEDOCS_OUTPUT)/html/"
