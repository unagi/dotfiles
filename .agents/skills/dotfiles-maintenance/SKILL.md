---
name: dotfiles-maintenance
description: この dotfiles リポジトリで指示文書・テンプレート・スキル・サブエージェント定義を追加・変更・整理し、読込量計測やルール上限・互換性検証を行うときに使用する。
---

# dotfiles 指示文書・スキルの保守手順

## 必須ガードレール
- `AGENTS.md` の最優先ガードレールに従い、ユーザーの明示指示がない限り `chezmoi` を実行せず、`~/.codex/`・`~/.claude/`・`~/.gemini/` 等の実環境へ触れない。
- 文書・スキルの配置とスコープ境界は [docs/instruction-maintenance.md](../../../docs/instruction-maintenance.md) を正本とする。

## 変更と確認の手順
1. 変更前に、対象となる判断規則の正本、`include`・参照元、影響するロール・スキル・説明資料を特定する。
2. 意味を保つ整理（移動・重複除去）と権限・内容の変更を区別し、整理を理由に未承認の権限変更を混ぜない。
3. 正本を更新し、依存テンプレート・`docs/skills-catalog.json`・説明資料・相対リンク・計測ケースを同一差分で揃える。
4. リポジトリ横断検索で、旧表現・古い参照（廃止ファイル・リンク切れ）・重複記述が残っていないか照合する。
5. 完了時は、正本の配置、削減した重複、保持した条件・例外、検証済み事項と未検証範囲（CI の `chezmoi` 展開・GitHub Actions の ZIP ビルド・実モデル行動試験）を報告する。構文検査の通過だけでモデル行動改善を実証済みとしない。

## ローカル検証コマンド（Python 標準ライブラリのみ、`chezmoi` 不使用）
```sh
python3 scripts/validate-agent-rules.py
python3 scripts/measure-instructions.py
python3 scripts/measure-instructions.py --format json
python3 -B -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/build-skill-zips.py --out /tmp/skill-zips-check && rm -rf /tmp/skill-zips-check
```

- **読込量計測**：担当×業務の総読込文字数（Unicode コードポイント数・LF 正規化）を比較する。基準値更新（`python3 scripts/measure-instructions.py --write-baseline`）は計測方法・ケース条件・増減理由をレビューした明示指示時のみ実行する。
- **ルール上限・互換性・カタログ整合**：Antigravity 常時ルール 1 ファイル 24,000 bytes 以下（20,000 bytes 超で警告）、常時合算 36,000 bytes かつ 15,000 文字以下、重複 `include` 禁止、`SKILL.md` frontmatter の `name`（親ディレクトリ名一致・kebab-case・64 文字以内）と `description`（非空・500 文字以内）、`docs/skills-catalog.json` と実ディレクトリの全単射、`portable` 3 製品同一性・ローカルパス非混入を確認する。
