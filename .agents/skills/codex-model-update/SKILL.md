---
name: codex-model-update
description: この dotfiles リポジトリで Codex サブエージェントのモデル・effort・編成を見直し、TOML・CI・チーム設定・判断履歴を更新するときに使用する。
---

# Codex サブエージェントのモデル更新手順

## 1. 候補と影響を確認する
1. 新モデル公開・旧モデル廃止・利用条件変更・実運用課題を契機とし、対象ロールと現行モデル・effort を `private_dot_codex/agents/` と `private_dot_agents/skills/agent-planning/references/team.md.tmpl` から整理する。
2. [Codex のモデル資料](https://learn.chatgpt.com/docs/models)・[変更履歴](https://learn.chatgpt.com/docs/changelog)・公開モデルカタログ（`openai/codex` の該当リリースタグ）で正式モデル ID・対応 effort・最低 CLI 版・プラン条件を照合し、API 提供・クライアント対応・実アカウント起動可否を分けて記録する。
3. `docs/codex-model-selection-guidelines.md` に沿って代表案件の品質と委任込みの総負担を比較し、承認範囲を超える変更は事前確認する。

## 2. ロールごとに判定する

| 判定 | 条件 | 次の作業 |
| --- | --- | --- |
| 採用 | 必要条件を満たし、代表案件や既存運用の観測で受入条件を満たす根拠がある | source を更新し、確認範囲を記録する |
| 暫定採用 | 必須互換性を確認でき改善見込みの根拠があるが、実環境検証に未確認が残る（戻せる差分） | source を更新し、未確認事項・再評価条件・戻す設定を記録する |
| 維持 | 現行設定を選ぶ理由がある | 設定と判断理由を記録する |
| 保留 | 非対応・必須 effort/ツール欠落、または重要な仕様・影響を確認できない | 現行維持し、再判断に必要な証拠を記録する |

## 3. source 更新・照合・履歴記録
1. 各 TOML テンプレート（正本）、`.github/workflows/validate-codex-agents.yml` のモデル対応表と期待値、`docs/codex-agent-model-selection.md` の現行表と判断履歴を同一差分で更新する（起動者・呼出先・レビュー要件が変わる場合はチーム設定と受入ケースも更新）。
2. 旧モデル ID と対象ロールを検索して更新漏れを確認し、`python3 scripts/validate-agent-rules.py`・`python3 scripts/measure-instructions.py`・`python3 -B -m unittest discover -s scripts -p 'test_*.py'` を実行する（`chezmoi` は CI 側で検証）。
3. `docs/codex-agent-model-selection.md` に日付・旧/新設定・対象業務・理由・反証/限界・未確認事項・出典 URL・確認日・次の見直し契機を残す。過去の結論は履歴として保持する。
