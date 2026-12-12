# dotfiles AGENTS

## 最優先ガードレール：実環境への反映はユーザーが管理する
- このリポジトリの開発者責務は、リポジトリ内のsourceと保守用ファイルの編集・検証・レビューまでとする。chezmoiの実行と実環境への反映は本リポジトリの開発者責務に含めず、ユーザーが管理する別作業とする。
- 実環境への反映を開発の残作業・完了条件として扱わない。開発完了時にchezmoiの実行や配布先更新を提案したり、その承認を求めたりしない。対象と操作を指定したユーザーからの別途明示依頼がある場合だけ、その依頼の範囲で扱う。
- ユーザーが対象と操作を明示して指示しない限り、`~/.codex/`、`~/.claude/`などの配布先・実環境のファイルを直接作成・変更・削除してはならない。コピー、スクリプト、他ツール経由でも同じである。
- ユーザーの明示的な実行指示がない限り、`chezmoi`を実行してはならない。`apply`だけでなく、`diff`、`execute-template`、`--dry-run`などの確認・検証目的の実行も含む。必要な検証は既存CIに委ねるか、chezmoiを使わない範囲で行い、未検証部分を報告する。
- 「修正して」「反映して」「コミットして」「pushして」などのリポジトリ作業の依頼を、配布先の更新やchezmoi実行の許可と解釈しない。README等の適用手順、一般的な自律実行・検証方針も許可の根拠にはならない。
- このガードレールは本リポジトリ内の通常の作業・検証手順より優先する。許可のない操作は試行せず、実行権限があっても行わない。サンドボックス拒否を受けてから昇格を求める進め方にせず、拒否された操作を別経路で迂回しない。

## 目的
- このリポジトリは `chezmoi` の source として、ユーザーグローバル設定を管理する。
- リポジトリ保守用ファイルは配布対象ではなく、`chezmoi` 管理外にする。

## 復元先
- `private_dot_agents/` → `~/.agents/`（Codex 向けの標準グローバルスキル `skills/`）
- `private_dot_codex/` → `~/.codex/`
- `private_dot_claude/` → `~/.claude/`
- `private_dot_gemini/` → `~/.gemini/`
- `dot_local/bin/` → `~/.local/bin/`（WSL 環境向けの自前ラッパーコマンド群。`.chezmoiignore` により非 WSL 環境へは配布しない）

## Codex 管理方針
- `~/.codex` は「明示的に管理する固定資産」と「Codex エコシステムが内部管理する状態ファイル」が混在する。
- `chezmoi` で管理するのは、移植性があり、意図的に配布したいファイルだけに限定する。
- 必須ゲート（`common/`）とカスタムエージェント（`agents/`）は `private_dot_codex/` 配下で管理し、スキルは Open Agent Skills / Codex の標準グローバルパスである `private_dot_agents/skills/`（→ `~/.agents/skills/`）配下で明示管理する。
- 外部の定評スキルは `.chezmoidata/external_skills.json` と `.chezmoiexternal.toml.tmpl` で 40 桁コミット SHA・SHA256 チェックサム・監査済みファイル一覧を固定して 3 製品へ配布する（更新時は [外部スキルの導入・監査・更新手順](docs/instruction-maintenance.md#外部スキルの導入監査更新手順) に従う）。
- built-in / stateful な領域は `chezmoi` に取り込まない。部分同期すると整合性が崩れやすいため。

## Codex で除外するもの
- `config.toml`
- 認証情報、履歴、ログ、キャッシュ、DB、テンポラリ、セッション
- `~/.codex/skills` 配下全体（built-in `.system` やレガシー領域。自作スキルは `~/.agents/skills/` で管理する）
- Codex が内部的に生成・更新するファイル

## Gemini / Antigravity 管理方針
- `~/.gemini` は Antigravity（App / IDE / CLI）と Gemini CLI の共有ホームであり、「明示的に管理する固定資産」と「認証情報・端末固有設定・内部管理状態」が混在する。
- `chezmoi` で管理するのは、Antigravity が公式に認識する静的資産（常時ルール `GEMINI.md`、明示管理する `config/skills/`、`config/agents/`）だけに限定する。Antigravity の保護境界で読込拒否される独自フォルダ（`config/common/` 等）は作らない。
- 常時ルールは `private_dot_gemini/GEMINI.md.tmpl`（→ `~/.gemini/GEMINI.md`）を唯一の正本とし、必須ゲート（`core`・`root`・`change-control`・`implementation`）を直接同梱して Antigravity と Gemini CLI の双方で効かせつつ二重読込を避ける。
- Antigravity のルールサイズ上限（1ファイル 24,000 bytes）と合算予算を CI テストで常時検証する。

## Gemini / Antigravity で除外するもの
- `config/config.json`（Antigravity がアトミック更新するユーザー設定・権限・プラグイン有効状態。手動編集・chezmoi 管理禁止）
- `config/mcp_config.json`（端末固有パスや認証を含むため個別管理）
- `config/plugins/`（Marketplace 等から導入するプラグイン群）
- `antigravity/`、`antigravity-cli/`（アプリ本体データ、brain/artifacts、builtin、CLI ローカル設定）
- `oauth_creds.json`、`.env`、`settings.json`、`extensions/`、`tmp/`、`history` 等の認証・キャッシュ・内部状態
- 明示管理対象外のユーザー個別スキル（`config/skills/` や `skills/` 配下で source に含めないもの）

## 運用ルール
- 指示・テンプレート・説明資料を追加・変更・整理する場合は、先に [指示文書の保守ルール](docs/instruction-maintenance.md) を読み、文書の責務・正本・参照関係に従う。
- Codexのサブエージェントのモデル・effortを見直す場合は、[モデル更新手順](docs/instruction-maintenance.md#codexのモデル更新手順) に従う。
- `~/.codex` や `~/.gemini` 配下の新規ファイルを取り込む前に、「ユーザーが保守する静的資産」か「ツールが管理する状態」かを先に判定する。
- 判定に迷うものは、先に `AGENTS.md` と `.chezmoiignore` の方針を更新してから取り込む。
- ルート直下の `AGENTS.md`、`README.md`、`LICENSE` などのリポジトリ保守用ファイルは、`.chezmoiignore` に明示する。
