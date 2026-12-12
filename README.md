# dotfiles

個人用dotfiles管理リポジトリ（[chezmoi](https://www.chezmoi.io/)使用）

## 概要

このリポジトリは、主に以下の設定ファイルを管理しています：

- **Claude Code設定** - AIコーディングアシスタントの個人設定
  - グローバル指示（CLAUDE.md）
  - 必須ゲート・モード入口（common/）
  - スキル（skills/：3製品共通10スキル＋外部定評スキル）
  - カスタムエージェント（agents/）
- **Codex設定**
  - グローバル指示（AGENTS.md）
  - 必須ゲート（common/）
  - カスタムエージェント（agents/）
  - スキル（`~/.agents/skills/`：3製品共通10スキル＋外部定評スキル）
- **Gemini / Antigravity設定**
  - グローバル指示（GEMINI.md：Antigravity・Gemini CLI 共用、必須ゲート同梱）
  - スキル（config/skills/：3製品共通10スキル＋外部定評スキル）
  - カスタムエージェント（config/agents/：責務別の4ロール）
- **外部定評スキルのピン留め管理**
  - `.chezmoidata/external_skills.json` + `.chezmoiexternal.toml.tmpl` でコミット SHA・SHA256・監査済みファイルを固定し 3 製品へ配布
- **source-onlyテンプレート**
  - `.chezmoitemplates/` に共通ガイド本文を配置し、Claude/Codex/Antigravity へ展開
- **Zsh・WSL2 連携設定**
  - `dot_zshrc` で Homebrew / `~/.local/bin` PATH 整備、Zsh 履歴・補完設定、Starship・Atuin 初期化、および WSL 向けランタイム連携（`BROWSER`, `wcd`）を管理
  - `dot_local/bin/` で `wslu` 非依存の WSL 自前コマンド群（`wsl-open`, `open`, `xdg-open`, `pbcopy`, `pbpaste`）を配布（`.chezmoiignore` により非 WSL 環境へは配布しない）
  - `dot_atuin/config.toml` で履歴から選んだコマンドを編集できる状態で呼び出す
  - 詳細は [WSL2 セットアップ・Ubuntu 26.04 移行ガイド](docs/wsl-setup.md) を参照

## スコープ

- このリポジトリの主目的は、`~/.agents/`、`~/.codex/`、`~/.claude/`、`~/.gemini/` のユーザーグローバル設定と、日常・WSL2 開発を支える最小限のシェル設定を管理・配布することです。
- プロジェクトローカルの指示ファイル（`AGENTS.md` など）は各プロジェクト側が正本であり、本リポジトリでは整備ガイドを提供します。

## セットアップ

### 前提条件

- [chezmoi](https://www.chezmoi.io/install/) がインストール済みであること

### 新規環境でのセットアップ

```bash
# リポジトリのクローン
git clone <your-repo-url> ~/dotfiles

# chezmoiで設定を適用
chezmoi init --apply --source ~/dotfiles
```

### 既存環境での初期化

```bash
# chezmoiのインストール
curl -fsLS get.chezmoi.io | sh

# dotfilesを使用してchezmoiを初期化
chezmoi init --source ~/dotfiles

# 設定の適用
chezmoi apply
```

## 使い方

### 共通 CLI ツール（Starship・Atuin・探索/解析系）の導入・更新

リポジトリのルートで、利用する環境のコマンドを実行します。マニフェストには管理対象のパッケージ（`starship`, `atuin`, `ripgrep`, `fd`, `fzf`, `tree`, `jq`, `yq`, `gh`, `shellcheck`, `bat`, `git-delta`）を記録し、バージョンは各パッケージマネージャーの配布元に従います。

macOS と WSL2（Ubuntu 24.04 / 26.04）では、[Homebrew](https://docs.brew.sh/Installation) を用意し、`brew` が `PATH` に入った状態で実行します。

```sh
brew bundle install --file=packages/Brewfile
```

Windows の PowerShell 設定と WinGet によるパッケージ管理は、後日扱います。

Zsh で `Ctrl+R` を押すと Atuin の履歴検索が開きます。候補を `Enter` または `Tab` で入力欄に戻し、必要に応じて編集してから `Enter` で実行できます。

### 設定ファイルの変更を反映

```bash
# 変更したファイルをchezmoiに追加
chezmoi add ~/.claude/CLAUDE.md

# 差分確認
chezmoi diff

# 変更をdotfilesにコミット
cd ~/dotfiles
git add .
git commit -m "update: ..."
git push
```

### 他の環境に変更を同期

```bash
# dotfilesを更新
cd ~/dotfiles
git pull

# 設定を適用
chezmoi apply
```

### 管理対象ファイルの確認

```bash
# chezmoi管理下のファイル一覧
chezmoi managed

# 特定のファイルの状態確認
chezmoi status
```

## ディレクトリ構造

```
~/dotfiles/
├── .chezmoitemplates/              # source-onlyテンプレート（デプロイ対象外）
│   └── agent/
│       ├── rules/                 # 作業種別を問わない原則・安全
│       ├── engineering/           # 開発・設定・Gitと言語別ガイド
│       │   ├── investigation.md   # コード調査の追加手順
│       │   └── languages/
│       └── team/                  # 担当選択、連携、役割別責務
├── .chezmoi.toml.tmpl              # chezmoi設定（暗号化設定含む）
├── .chezmoiignore                  # chezmoi管理対象外ファイル
├── .gitignore                      # Git追跡対象外ファイル
├── .editorconfig                   # エディタ設定
├── .gitattributes                  # Git属性
├── LICENSE                         # MITライセンス
├── README.md                       # このファイル
├── .chezmoidata/
│   └── external_skills.json        # 外部定評スキルのピン留め台帳（SHA・SHA256・監査済みファイル）
├── .chezmoiexternal.toml.tmpl      # 外部定評スキルを3製品のスキル領域へ展開
├── private_dot_agents/             # ~/.agents/ にデプロイされる（Codex 標準グローバルスキル）
│   └── skills/                     # 3製品共通10スキル（業務7＋agent-operations/planning/recovery）
├── private_dot_codex/              # ~/.codex/ にデプロイされる
│   ├── AGENTS.md.tmpl              # グローバル指示テンプレート
│   ├── agents/                     # Codex custom agents（GPT-6系、末端11ロール）
│   └── common/                     # 必須ゲート（root, change-control, implementation）
├── private_dot_claude/             # ~/.claude/ にデプロイされる
│   ├── CLAUDE.md.tmpl              # グローバル指示テンプレート
│   ├── agents/                     # Claude custom agents（責務別の4ロール）
│   ├── common/                     # 必須ゲート・モード入口
│   └── skills/                     # 3製品共通10スキル
└── private_dot_gemini/             # ~/.gemini/ にデプロイされる
    ├── GEMINI.md.tmpl              # グローバル指示テンプレート（Antigravity / Gemini CLI 共用、必須ゲート同梱）
    └── config/
        ├── agents/                 # Antigravity custom agents（責務別の4ロール）
        └── skills/                 # 3製品共通10スキル
```

## エージェント関連ドキュメント

指示・テンプレート・説明資料を編集する際は、[指示文書の保守ルール](docs/instruction-maintenance.md)で各文書の責務と重複・参照の基準を確認してください。この保守資料は配布対象外です。

以下は人向けの資料です。全体像をアウトラインと概念図で説明し、詳細は対応するエージェント向け指示・テンプレートへリンクしています。

- [Codexエージェントチーム](docs/codex-subagents.md)は、四つのroot系統、局所委任、独立レビューと引継ぎを説明します。
- [現行のモデル設定](docs/codex-agent-model-selection.md)には、末端11ロールの設定、受入ケース、変更履歴を記録しています。
- [Codexのモデル更新手順](docs/instruction-maintenance.md#codexのモデル更新手順)

## セキュリティ

### 完全除外（リポジトリに含まれない）

以下のファイルは**リポジトリに含まれません**（機密情報保護）：

- `.credentials.json` - API認証情報
- `settings.local.json` - 端末固有のClaude Code権限設定
- `history.jsonl` - コマンド実行履歴
- `projects/`, `session-env/`, `file-history/` など - 一時ファイル・キャッシュ

除外設定は `.chezmoiignore` および `.gitignore` で二重管理されています。

### 端末固有の設定

`~/.claude/settings.local.json` は、OS、ホームディレクトリ、パッケージマネージャー、ローカルの許可方針に依存するため chezmoi では管理しません。各端末で直接管理します。

## トラブルシューティング

### chezmoiが古いディレクトリを参照している

```bash
# ソースディレクトリの確認
chezmoi source-path

# 正しいディレクトリで再初期化
chezmoi init --source ~/dotfiles
```

### 設定ファイルが適用されない

```bash
# dry-runで確認
chezmoi apply --dry-run --verbose

# 強制適用
chezmoi apply --force
```

## ライセンス

MIT License - 詳細は [LICENSE](LICENSE) を参照

## Web・UI/UXデザイン

[デザインガイドラインの位置づけ](docs/design-guidelines.md)と[共有正本](.chezmoitemplates/agent/engineering/design.md)を参照。3製品の共通スキル `ui-ux-design` として配布され、企画・制作・批評の前に必要な担当が適用する。

## 指示の保守と読込量

[メンテナンス規約](docs/instruction-maintenance.md)に従い、`python3 scripts/measure-instructions.py` で基準値と比較する。[過去の整理結果](docs/instruction-reading-results.md)、[委任の記入例](docs/agent-interface-examples.md)を参照。旧市場データ台帳は[過去記録](docs/market-data-sources-history.md)として保存し、配布しない。
