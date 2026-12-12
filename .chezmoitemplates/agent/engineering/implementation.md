# 実作業の入口

まず必須安全ゲートを確認し、業務に応じたスキルを適用する。複合作業では組み合わせ、既読不変なら再読しない。

## 必須ゲート
- 変更前: 変更前承認条件（Codex/Claudeは `common/change-control.md`、Antigravityは `GEMINI.md` / `worker` 専用本文に同梱済み）
- 画面操作・ネットワークコマンド・作業領域外への書込み・中間保存・権限拒否: `agent-operations` スキル

## 業務別スキル
- コード調査・変更・テスト・lint・Git・言語ガイド: `dev-workflow`
- Web・UI/UXの企画・制作・批評: `ui-ux-design`
- Google Colabノートブックの設計・実装・変更: `colab-ops`
- 文書・設定変更、プロジェクト用指示ファイルの整備: `project-instructions`
- 設計書・仕様書・アーキテクチャ文書の作成・更新・構成整理: `design-doc`（用語・ADR は `domain-modeling`、境界設計は `codebase-design`、API契約は `api-and-interface-design` と併用）
- API・設定・CLIの仕様確認、Web参照: `tech-reference`
- 複雑な設計・解体・境界整理・リファクタ: `codebase-design`、`api-and-interface-design`、`domain-modeling`、`code-simplification`
- コード・設計の品質レビュー: `code-review-and-quality`
- セキュリティ観点のレビュー: `security-review`

必要本文・権限が不足したら該当行為を停止し、影響と必要な対応を返す。
