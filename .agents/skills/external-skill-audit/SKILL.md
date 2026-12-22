---
name: external-skill-audit
description: この dotfiles リポジトリで外部スキル（.chezmoidata/external_skills.json）を追加・監査・更新・廃止するときに使用する。
---

# 外部スキルの導入・監査・更新手順

外部の定評スキルは `.chezmoidata/external_skills.json` と `.chezmoiexternal.toml.tmpl` で 40 桁コミット SHA・アーカイブ SHA256・監査済みファイル一覧を固定し、3 製品の公式スキル領域（`~/.agents/skills/`, `~/.claude/skills/`, `~/.gemini/config/skills/`）へ配布する。追加・更新・廃止は個別の案件（PR）として実施する。

## 手順
1. **FIT & GAP 評価**：既存の自前スキル・安全規約（特に `core.md`、`coding-standards`、`agent-operations`、TDD の使い捨てツール例外、`.agent-tmp/` 規約）と衝突しないか、自前保守を置き換え・補完する価値があるかを確認する。
2. **セキュリティ監査（必須）**：対象リポジトリの特定 40 桁コミット SHA のアーカイブから抽出対象となる全ファイル（`SKILL.md`・`references/`・スクリプト）を読み取り、外部通信・隠しコマンド実行・機密ファイル探索・プロンプトインジェクション・不要な権限要求がないことを確認する。
3. **ピン留め更新**：`.chezmoidata/external_skills.json` に `scope`（`portable`）・`remote_tier`（`recommended` / `optional` / `none`）・`repo`・40 桁 `commit`・64 桁 `sha256`・`archive_prefix`・`source_path`・`audited_at`・`targets`・監査済み `files` 一覧を記録する（ブランチ名・タグ名参照は禁止）。
4. **検証**：
   - ローカルで `python3 scripts/validate-agent-rules.py` と `python3 -B -m unittest discover -s scripts -p 'test_*.py'` を実行する（`chezmoi` は実行しない）。
   - PR 上の GitHub Actions で `.chezmoiexternal.toml.tmpl` の実展開・SHA256 検証・一時ディレクトリへの `chezmoi apply` テストが通ることを確認する。
