---
name: translate-docs
description: docs-JAを英訳してdocs-ENに反映する。ドキュメントの英訳、英語版の更新を頼まれたとき、またはpush前に使う。
---

# docsの英訳

docs-JAを原本、docs-ENをその英訳にする。理由: 2つを別々に編集すると内容がずれるため。

## 手順
1. docs-JAとdocs-ENのファイルを比べる。`レジュメ.md` の英語版は `resume.md`、それ以外は同じ名前。
2. docs-ENにないファイルは、docs-JAの内容を英訳して追加する。
3. docs-JAの内容が変わったファイルは、docs-ENの該当箇所を英訳して更新する。

## 注意

- docs-JAは書き換えない。
- コマンド、コード、ファイル名は訳さない。理由: 訳すと動かなくなるため。
