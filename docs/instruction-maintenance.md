# 指示文書の保守ルール（TO-BE）

## 対象と位置づけ

本書は、このリポジトリの指示・テンプレート・スキル・説明資料を編集するメンテナ向けの設計正本である。通常業務を行うエージェントへの行動指示ではなく、配布・`include` の対象にしない。配布先の変更や `chezmoi` 実行の許可も与えない。

本書は TO-BE の責務・スコープ・配布構造を定める。業務上の権限・承認・行動原則は対応する運用文書が定める。既存文書がこの構造に適合済みであることを意味せず、整理時も合意済みの意味・例外・承認条件を保持する。

## 文書ごとの責務

常時ルールは発火漏れを許せない最小限の「憲法」だけに絞り、すべての業務原則・言語規約・環境別運用手順・チーム企画手順・本リポジトリ自身の保守手順を Open Agent Skills 形式のスキルへ集約する。製品別 `common/` ディレクトリ、全スキルの手書き一覧（`implementation.md` 等）、数行ラッパー文書は持たない。

| レイヤー・配置 | 読者と読む場面 | 所有する内容 | 他へ置く内容 |
| --- | --- | --- | --- |
| 極薄常時ルール正本（`.chezmoitemplates/agent/rules/core.md`） | 全環境・全ロール。起動時に常時読込 | 全ターン必須の 4 原則のみ（〜1 KB）：①日本語応答・結論先行・相談と実行の区別、②機密保護・サンドボックス厳守（迂回禁止）、③破壊操作・外部公開・承認範囲外変更の事前承認、④該当業務・操作は対応スキルを適用し不足時は停止 | 製品別パス、個別スキル名の列挙、特定行為の細則（ブラウザ操作・依存/Git・不要コード削除・先行事例模倣）、業務手順、チーム編成 |
| 製品別常時入口（`private_dot_codex/AGENTS.md.tmpl`、`private_dot_claude/CLAUDE.md.tmpl`、`private_dot_gemini/GEMINI.md.tmpl`） | Local 各製品の root。起動時に常時読込 | `core.md` の直接 `include` と製品固有の最小入口数行（モデル無断切替禁止、Claude の既定モード選択、緊急避難時の Gemini CLI 扱い等）のみ | 業務手順全文、スキル一覧表、編成表、復旧・操作詳細 |
| 配布スキル群（共有正本 `.chezmoitemplates/agent/skills/` 等と各製品の `skills/`） | 該当業務・運用を行う全担当。各 `SKILL.md` の `description` により段階読込 | `portable` / `env-local` / `env-remote` / `env-product` の 4 スコープで責務分離された原則・言語規約・運用手順・補助スクリプト | 常時ルールが担う最小憲法の再定義 |
| 外部スキル定義（`.chezmoidata/external_skills.json` と `.chezmoiexternal.toml.tmpl`） | 保守担当・chezmoi・CI | 外部定評スキルの 40 桁コミット SHA・アーカイブ SHA256・監査済みファイル一覧のピン留め定義 | 未監査ブランチ参照、認証・MCP を伴うプラグイン管理 |
| 極薄カスタムサブエージェント定義（`.chezmoitemplates/agent/team/` と各製品の `agents/`） | Local 製品の専用ロール起動時 | 極薄 `core.md`＋該当ロールの最小境界（役割・入出力の数行）＋製品固有設定（モデル・effort・ツール権限）のみ | 業務・実装詳細や通信・レビュー手順の重複同梱 |
| 本リポジトリ保守スキル（`.agents/skills/`：`repo` スコープ） | 本リポジトリを保守するエージェント（Local / Remote 両対応） | 指示変更・計測・検証（`dotfiles-maintenance`）、外部スキル監査（`external-skill-audit`）、Codex モデル更新（`codex-model-update`）の定型手順 | 配布先での通常業務手順、アーキテクチャ設計正本 |
| 入口・記録・検証資産（ルート `AGENTS.md`、`README.md`、本書、履歴・設計意図 `docs/`、`scripts/`、GitHub Actions） | メンテナ・CI（配布対象外） | リポジトリ作業・配布境界（`chezmoi` 実行禁止）、TO-BE 設計正本、判断根拠・履歴・計測記録、自動検証スクリプト、展開済みスキル ZIP ビルド | 繰り返し実行する保守手順の長文ベタ書き、配布先向け独自規則 |

共有本文を変更するときは `include` 元を検索して全製品・全配布経路への影響を確認する。新しい種類の文書・スキルが必要なら、スコープ・読者・発火契機・所有内容を先に本表とスキル一覧へ定める。

## 担当ごとの受領時点

全担当は起動時に極薄 `core.md` のみを直接受領する。以降の業務原則・環境別手順・企画・操作・復旧・保守手順は、すべて各スキルの YAML frontmatter（`name` / `description`）による段階開示で必要時のみ読み込む。既読不変なら再読不要とし、必要な本文や権限が取得できなければ該当行為を停止する。

| 担当 | 起動時の読込本文 | 追加で読む契機（すべてスキル段階開示） |
| --- | --- | --- |
| Local 各製品の root（Codex CLI / Claude Code Local / Antigravity Local） | 製品別常時入口（極薄 `core.md`＋製品最小入口数行） | 業務・設計・言語実装・レビュー時は `portable`、ローカル環境・操作・復旧時は `env-local`、企画・委任・製品固有 CLI 時は `env-product` スキルを自律読込 |
| Remote / Cloud 各製品のエージェント（Codex Cloud / Claude Code Web / Antigravity Remote） | アタッチ済みリポジトリの `AGENTS.md` / `GEMINI.md`（本リポジトリ保守時は `.agents/skills/` も自動認識） | 業務・実装・レビュー時は導入済み `portable`、PR 完結フローは `env-remote`、個別リポジトリ手順は `repo` スキルを自律読込 |
| Local カスタムサブエージェント（Worker / Reviewer / Advisor / Assistant） | 極薄 `core.md`＋ロール最小境界（数行） | 委任された業務・言語・レビュー内容に応じて該当スキルを自律読込 |

## スキル体系・スコープ・配布設計

### スコープの 5 区分

| スコープ | 性質 | 配布・配置先 | 含めてよいもの / 含めてはいけないもの |
| --- | --- | --- | --- |
| `portable` | 実行形態・製品・対話形態に依存しない**原理・原則・品質基準** | Local 3 製品 ＋ Remote 3 製品 ＋ 任意環境 | **含める**：設計・責務分離・不要コード残置禁止、言語規約・Autofix 基準、TDD、lint、レビュー基準、一次資料照合、設計書モデリング<br>**含めない**：端末パス（`~/.codex/` 等）、ローカルランナー固有コマンド（`devcontainer` / `mise` / `uv` / `SDKMAN!`）、対話特有の承認手順、製品固有編成・CLI |
| `env-local` | ステートフルなローカル PC 開発・対話運用に依存する手順 | Local 3 製品のみ | ローカル環境選択（`devcontainer` / `mise` / `uv` / `SDKMAN!`）、依存/ロック・手元作業ツリー前提の Git 承認、実ブラウザ操作・computer-use・`.agent-tmp/`・サンドボックス対応、対話でのやり直し・別会話引継ぎ |
| `env-remote` | 隔離クラウド VM／コンテナ・非同期実行・PR 完結ワークフロー共通の手順 | Remote 3 製品（Codex Cloud / Claude Code Web / Antigravity Remote）のみ | 隔離環境でのブランチ作成・自動検証・Autofix 実行・PR 提出可能なクリーン差分と PR 本文の完結手順（`gh pr create` を決め打ちせず、GitHub 接続環境では PR 作成まで実施。ローカル向け Worktree・`devcontainer`/`mise` 手順を持ち込まない） |
| `env-product` | 製品別のサブエージェント編成・モード仕様・固有 CLI に依存する手順 | 該当製品のみ | 製品別編成表、ロール識別子、モデル対応、Claude 委任/兼務モード、Codex 固有 CLI/Web 参照手順 |
| `repo` | 個別リポジトリのツール実設定・固有規約・リポジトリ保守手順 | 各リポジトリ内（`.agents/skills/`・`AGENTS.md`・ツール設定ファイル） | 対象リポジトリの Ruff / ESLint+Prettier / Spotless 実設定、`.agents/environment.json`。本リポジトリ自身では `dotfiles-maintenance` / `external-skill-audit` / `codex-model-update` を `.agents/skills/` へ置く |

### 配布アーキテクチャ（単一正本・2 経路配布）

1. **Local 3 製品向け（`chezmoi` 直接配布）**：
   - `private_dot_agents/skills/`（Codex）、`private_dot_claude/skills/`（Claude Code）、`private_dot_gemini/config/skills/`（Antigravity Local）へ `portable`＋`env-local`＋該当 `env-product` を展開配布する。
2. **Remote 環境向け（展開済みバンドル ZIP の GitHub Release 配布＋直接登録）**：
   - `docs/skills-catalog.json` と `.chezmoidata/external_skills.json` を機械正本とし、`scripts/build-skill-zips.py` および `.github/workflows/build-skill-zips.yml` で `include` 解決・`.tmpl` 除去済みのフラットなバンドル ZIP（`remote-recommended-bundle.zip`・`remote-recommended-with-external-bundle.zip` 等、`manifest.json`・`SHA256SUMS.txt` 同梱）をローリング GitHub Release（`skills-latest`）へ自動公開する。
   - **Codex Cloud**：Plugin 経由は Local 環境と共用され `env-remote` の混入・重複を招くため、Codex Cloud の Environment Install script から `skills-latest` のバンドル ZIP を `$HOME/.agents/skills/` へ展開して Publish（環境に焼き込み）し、Local と分離する。
   - **Antigravity Remote**：UI のフォルダ選択が 1 スキルずつで煩雑なため、当面は Antigravity Remote セッションから直接パーソナルスキル登録する運用とし、一括導入手段が改善された時点で自動配布経路を拡張する。
3. **本リポジトリ自身の保守（`.agents/skills/`）**：
   - リポジトリ内へコミットして配置し、Local / Remote どちらから本リポジトリを開いても同じ保守スキルが自動読込されるようにする。

### 選定・配置の判定ルール

1. **常時ルール vs スキル**：スキル発火漏れを許容できない 4 原則（言語・対話姿勢、機密・サンドボックス、破壊・範囲外変更の事前承認、対応スキル適用）だけを `core.md` に置き、特定行為の細則・業務手順・設計原則・保守ワークフローはすべてスキルへ置く。
2. **ルーティングの正本**：全スキルの手書き一覧表は常時ルールにも共通入口にも置かない。各 `SKILL.md` の YAML frontmatter（`name` / `description`）による段階開示を唯一のルーティング正本とする。
3. **`portable` の純化**：本文から端末パス・ローカルランナー・製品固有仕様を除いても価値が成立する知識は `portable` に置き、`env-*` 手順と混在させない。
4. **言語規約の粒度**：Python / Node.js(TS) は細かな実務で乗り入れることが多く、Java も単独分離コストが高いため、言語横断原則＋3 言語リファレンスは `coding-standards` 1 パッケージ（`references/{python,node,java,tdd,lint}.md`）にまとめる。
5. **不要な中間層の排除**：製品別 `common/` ディレクトリ、手書きスキル案内、数行ラッパー文書、`docs/` への定型手順ベタ書きは行わない。

### TO-BE スキル一覧

本一覧の機械定義正本は [skills-catalog.json](skills-catalog.json)（自作スキル 16 件・ZIP バンドル定義）および [external_skills.json](../.chezmoidata/external_skills.json)（外部スキル 9 件の `scope` / `remote_tier`）であり、`scripts/validate-agent-rules.py` が実ファイルとの全単射・`portable` 3 製品同一性・ローカルパス非混入を自動検証する。

#### 自作配布スキル（Local / Remote 向け）

| スキル名 | スコープ | Codex Local | Claude Local | AGY Local | Remote 3 製品 | 所有内容（責務・主要同梱物） |
| --- | --- | :---: | :---: | :---: | :---: | --- |
| `coding-standards` | `portable` | 配布 | 配布 | 配布 | **推奨**（ZIP） | 言語横断の設計・責務分離・CLI 設計・不要コード残置禁止・調査スコープ原則、`references/` に Python / Node.js / Java 設計＆Autofix 義務化・TDD・lint 原則（ランナー固有コマンドは含めない） |
| `security-review` | `portable` | 配布 | 配布 | 配布 | **推奨**（ZIP） | 認証・認可・入力検証・秘密情報・エラー処理・セッション管理のセキュリティ設計／コードレビュー基準 |
| `tech-reference` | `portable` | 配布 | 配布 | 配布 | **推奨**（ZIP） | API・設定・CLI・推奨構成提案前のバージョン特定と公式一次資料照合（製品固有 CLI 手順は含めない） |
| `design-doc` | `portable` | 配布 | 配布 | 配布 | **推奨**（ZIP） | 2 段階執筆・抽象度階層とビュー分離・図表先行モデリングによる設計書／仕様書／RFC 作成・レビュー |
| `project-instructions` | `portable` | 配布 | 配布 | 配布 | 任意（ZIP） | 文書・設定変更、`AGENTS.md` / `GEMINI.md` / `.agents/skills` 整備ガイド、`scripts/check_instructions.py` |
| `ui-ux-design` | `portable` | 配布 | 配布 | 配布 | 任意（ZIP） | Web・UI/UX の利用フロー設計・重要案比較・視覚表現・実画面批評 |
| `colab-ops` | `portable` | 配布 | 配布 | 配布 | 任意（ZIP） | Google Colab ノートブック設計・GPU/T4 メモリ最適化・Drive 保存 |
| `local-dev-env` | `env-local` | 配布 | 配布 | 配布 | 対象外 | ローカル環境選択（`devcontainer` / `mise` / `uv` / `SDKMAN!`、`scripts/detect_env.py`）、依存・ロック変更承認とロック保護実行、手元作業ツリー前提の Git 変更承認・既定 Git フロー（`rebase` 追従・源流取り込み時のみマージ）・Conventional Commits |
| `agent-operations` | `env-local` | 配布 | 配布 | 配布 | 対象外 | 実ブラウザ操作（明示依頼限定）・computer-use・ネットワークコマンド・作業領域外書込み・`.agent-tmp/`（`scripts/init_agent_tmp.py`）・サンドボックス権限エラー対応 |
| `agent-recovery` | `env-local` | 配布 | 配布 | 配布 | 対象外 | 対話での回答・成果不足や不満・再試行依頼時の修正／別個体再作成／別会話引継ぎ手順 |
| `remote-pr-workflow` | `env-remote` | 対象外 | 対象外 | 対象外 | **推奨**（ZIP） | 隔離クラウド VM／コンテナ・非同期実行前提のブランチ作成・既定 Git フロー（`rebase` 追従・源流取り込み時のみマージ）、Autofix・テスト検証、PR 提出可能なクリーン差分＋PR 本文（接続環境では PR 作成）完結手順 |
| `agent-planning` | `env-product` | 配布（Codex版） | 配布（Claude版） | 配布（AGY版） | 対象外 | 先行事例の模倣・価値観相談・後追い裏付け調査・独立レビュー、製品別編成表（`references/team.md`）、Claude 委任/兼務モード運用、英語委任契約（`references/interface.md`） |
| `codex-cli-ops` | `env-product` | 配布 | 対象外 | 対象外 | 対象外 | Codex 固有の高速 CLI 探索（`rg` / `fdfind` / `batcat` / `fzf`）・Web 参照（`lynx` / `w3m`）・`gh pr create --body-file` 手順 |

#### 本リポジトリ保守スキル（`.agents/skills/`：`repo` スコープ）

| スキル名 | スコープ | 対象環境 | 所有内容（責務） |
| --- | --- | --- | --- |
| `dotfiles-maintenance` | `repo` | 本リポジトリ（Local / Remote） | 指示・テンプレート・スキルの変更手順、読込量計測（`scripts/measure-instructions.py`）、ルール上限・互換性検証（`scripts/validate-agent-rules.py`）およびユニットテスト実行手順 |
| `external-skill-audit` | `repo` | 本リポジトリ（Local / Remote） | 外部スキルの FIT&GAP 評価、全抽出ファイルのセキュリティ監査、40 桁コミット SHA・SHA256 ピン留め更新（`.chezmoidata/external_skills.json`）、CI 展開検証手順 |
| `codex-model-update` | `repo` | 本リポジトリ（Local / Remote） | Codex サブエージェントのモデル・effort 候補照合、採用／暫定採用／維持／保留の判定、TOML・CI・チーム設定・判断履歴（`docs/codex-agent-model-selection.md`）の同期更新手順 |

#### 外部スキル（`.chezmoidata/external_skills.json` 管理）

| スキル名 | 出典 | スコープ | Local 3 製品 | Remote 3 製品 | 用途 |
| --- | --- | --- | :---: | :---: | --- |
| `verification-before-completion` | `obra/superpowers` | `portable` | 配布 | **推奨**（ZIP） | 完了主張前の実コマンド検証規律 |
| `systematic-debugging` | `obra/superpowers` | `portable` | 配布 | **推奨**（ZIP） | 根本原因特定の体系デバッグ手順 |
| `code-review-and-quality` | `addyosmani/agent-skills` | `portable` | 配布 | **推奨**（ZIP） | 変更・PR 前の品質・性能・セキュリティ観点レビュー |
| `code-simplification` | `addyosmani/agent-skills` | `portable` | 配布 | **推奨**（ZIP） | 過剰実装の簡素化・リファクタ |
| `api-and-interface-design` | `addyosmani/agent-skills` | `portable` | 配布 | **推奨**（ZIP） | API・インターフェース契約設計 |
| `codebase-design` | `mattpocock/skills` | `portable` | 配布 | **推奨**（ZIP） | モジュール境界・コードベース構造設計 |
| `domain-modeling` | `mattpocock/skills` | `portable` | 配布 | 任意（ZIP） | 用語集（`GLOSSARY.md`）・ADR 策定の対話ファシリテーション（主戦場は Local） |
| `frontend-design` | `anthropics/skills` | `portable` | 配布 | 任意（ZIP） | フロントエンド視覚実装（Remote 組み込みとの重複に注意） |
| `web-design-guidelines` | `vercel-labs/agent-skills` | `portable` | 配布 | 任意（ZIP） | Web UI 監査 |

## 配置・重複・参照の基準

- **用語**：Codex の会話全体を担当するエージェントは小文字の `root` に統一する（[チームの全体像](codex-subagents.md)）。識別子・ファイル名・過去原文は改変しない。
- **配置順序**：①「常時ルール / スキル / ロール境界 / 保守資料」を判定 → ②スコープと発火契機（`description`）を特定 → ③既存正本を検索し重複追加を避ける → ④スコープ・読者・更新理由が独立する場合のみ新規分割する（文字数だけで細分化しない）。
- **単一正本と `include`**：一つの判断規則には一つの正本を置く。`include` による配布は手書き重複と区別し、取り込み後に再記述しない。共有 Markdown に評価されない入れ子の `include` を置かない。
- **ルーティングの一本化**：スキルの発火条件は各 `SKILL.md` の `description` に一本化し、常時ルールや別ファイルへ手書き一覧を作らない。
- **配布境界**：通常業務の担当が保守用 `docs/` を読まなくても動けるよう、必要な指示は常時ルールまたは対応スキルに含める。メンテナ向け資料では source へリンクし、運用本文から配布されない `docs/` への必須参照を作らない。
- **品質・上限の不変条件**：
  - Antigravity 常時ルールは 1 ファイル 24,000 bytes 以下（20,000 bytes 超で警告）、常時ルール合算は 36,000 bytes かつ 15,000 文字以下とし、同一共有テンプレートの重複 `include` を禁止する。
  - `SKILL.md` は YAML frontmatter に `name`（親ディレクトリ名一致・kebab-case・64 文字以内）と `description`（非空・500 文字以内）を必須とする。
  - ローカル検証は `python3 scripts/validate-agent-rules.py`・`python3 scripts/measure-instructions.py`・`python3 -B -m unittest discover -s scripts -p 'test_*.py'` を標準ライブラリのみで実行し、`chezmoi` 実行を伴う展開検証は CI に委ねる。

## 保守ワークフローの委譲先

繰り返し実行する本リポジトリの保守手順は `.agents/skills/`（`repo` スコープ）を正本とし、本書には不変の制約と入口のみを置く。

### 指示文書の変更・計測・検証

詳細な変更手順・読込量比較・基準値更新（`--write-baseline`）・ルール互換性検証は `.agents/skills/dotfiles-maintenance` に従う。整理時は意味を保つ移動と権限変更を区別し、構文検査の通過だけでモデル行動改善を実証済みとしない。

### Codexのモデル更新手順

詳細な候補照合・判定区分（採用／暫定採用／維持／保留）・TOML／CI／チーム設定の同期手順は `.agents/skills/codex-model-update` に従う。評価軸は [モデル選定基準](codex-model-selection-guidelines.md)、現行設定と判断履歴は [選択記録](codex-agent-model-selection.md) を正本とする。

### 外部スキルの導入・監査・更新手順

詳細な FIT&GAP 評価・セキュリティ監査・ピン留め更新手順は `.agents/skills/external-skill-audit` に従う。ブランチ名・タグ名参照は禁止とし、`.chezmoidata/external_skills.json` へ 40 桁コミット SHA・64 桁 SHA256・監査済み全ファイル一覧を固定する。
