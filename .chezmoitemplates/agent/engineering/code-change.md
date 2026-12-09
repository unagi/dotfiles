# コード変更

- 変更前承認条件（Codex/Claudeは `common/change-control.md`、Antigravityは `GEMINI.md` / `worker` 専用本文に同梱済み）を守る。本スキルの開発共通ガイドと、対象言語の `references/`（`java.md` / `python.md` / `node.md`）を読む。既読不変なら再読不要。
- 依頼側の仕様・受入条件・検証対象に沿って実装し、判断を変える不足は依頼元へ戻す。
- 変更前は `references/investigation.md` に従い、変更の影響と未解決の疑問に必要な範囲を調査する。確認済みの設計・根拠を再利用する。
- 同じ原因の再発や局所対応の限界が見えたら設計上の原因を見直す。修正回数だけで再設計せず、局所workerは上位方針を変える必要があれば根拠と改善案を依頼元へ返す。
- テスト・lintの前は `references/tdd.md`・`references/lint.md` を読む。Git変更操作の前は `references/git.md` を読む。
