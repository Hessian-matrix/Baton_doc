# Baton Mini 文档

中文原稿位于 `source/`，英文通过 `source/locales/en/LC_MESSAGES/` 的 PO 词条维护。中英文共用页面路径和图片，在当前 `baton_mini` 分支构建。

## 本地构建与预览

在本仓库安装依赖：`python3 -m pip install -r source/requirements.txt`。然后在包含两个仓库的工作目录运行：

```bash
./docs_build_preview.sh mini build
./docs_build_preview.sh mini-en build
./docs_build_preview.sh mini preview
```

两种语言编译后可从同一预览服务切换。修改中文后可用 `make i18n-update` 更新词条（需安装 `sphinx-intl`），审阅译文后用 `make bilingual` 检查词条、站内链接和语言切换。外部链接可另用 `make linkcheck-zh linkcheck-en` 检查。

## 发布入口

Read the Docs 构建当前版本后发布以下入口，发布前请审核英文译文：

- 中文：https://baton-doc.readthedocs.io/en/baton_mini/zh/
- English：https://baton-doc.readthedocs.io/en/baton_mini/en/

原版本根目录仍提供中文，历史中文路径由 `source/legacy-redirects.json` 兼容。