# 指示文書の保守ルール

## 対象と位置づけ

本書は、このリポジトリの指示・テンプレート・説明資料を編集するメンテナ向けの正本である。通常業務を行うエージェントへの行動指示ではなく、配布・includeの対象にしない。配布先の変更やchezmoi実行の許可も与えない。

本書は文書の責務と配置を定める。業務上の権限・承認・行動原則は対応する運用文書が定める。既存文書がこの構造に適合済みであることを意味せず、整理時も合意済みの意味・例外・承認条件を保持する。

## 文書ごとの責務

| 文書・配置 | 読者と読む場面 | 所有する内容 | 他へ置く内容 |
| --- | --- | --- | --- |
| リポジトリ直下の `AGENTS.md` | このリポジトリの作業担当 | source編集・検証・配布の境界、保守ルールへの入口 | 配布先での業務手順、保守ルール全文 |
| `private_dot_codex/AGENTS.md.tmpl`、`private_dot_claude/CLAUDE.md.tmpl`、`private_dot_gemini/GEMINI.md.tmpl` | 各環境の通常エージェント | 常時必要な原則と制約、詳細指示を読む契機・参照先 | 階層別の詳細フロー、編成一覧、変更経緯 |
| `.chezmoitemplates/agent/rules/core.md` | 全担当 | 常設の原理原則、使用言語、人への説明、準拠・エッセンス模倣、承認・範囲・安全・根拠、詳細を読む境界 | 案件運用の手順、実装詳細 |
| `.chezmoitemplates/agent/rules/operations.md` | 操作・記録をする担当 | computer-use、中間領域、権限拒否の具体手順。該当行為前に読む | role選択・企画設計、実装手順 |
| `.chezmoitemplates/agent/engineering/` | 実装worker・自ら実作業をするParent/root | 開発共通ガイド、コード調査（`investigation.md`）、Git、TDD、lint、指示文書整備、設計書モデリング（`design-doc.md`）、技術参照、デザイン、Colab、セキュリティレビュー、言語別ガイド。各製品の共通スキル（`skills/`）または必須ゲート（`common/change-control.md.tmpl`、`common/implementation.md.tmpl`）へ直接includeして配布 | 一般の安全・承認境界、チーム編成 |
| `.chezmoitemplates/agent/team/root.md` | 会話root。案件開始時 | 意図、課題と仮説の根拠、出力時ガード（新規課題への構造・網羅的な提案前の `agent-planning` 導線）、確定条件・完了条件、承認、ユーザーへの報告、復旧本文への導線 | 製品固有の分担、復旧の詳細、編成識別子 |
| `.chezmoitemplates/agent/team/root-delegate.md` | Claude Codeの委任モードの会話root。モード選択時 | 直接扱う範囲、Parentの選定・指示・進捗確認・受入、初回委任と編成への導線 | Parentの実質的な調査・設計・制作、モード選択、復旧の詳細 |
| `.chezmoitemplates/agent/team/root-parent.md` | Claude CodeのParent兼務モードの会話root。モード選択時 | planningへの導線、兼務で責任を持てる範囲、現在のモードで進めにくい場合の新チャットへの引継ぎ | planningの手順の再掲、製品別編成、復旧の詳細 |
| `.chezmoitemplates/agent/team/recovery.md` | 回答・成果の不足、不満、再試行の依頼がユーザーの発言に現れたときの会話root。root本文から参照 | 指摘の範囲、元担当による修正、別個体による再作成 | 製品別の引継ぎ・担当選定、進捗確認、独立レビュー手順 |
| `.chezmoitemplates/agent/engineering/design.md` と各製品の `ui-ux-design` スキル | Web・UI/UXの企画・制作・批評を行う担当。該当行為の前 | 利用の流れ、重要案の比較、視覚表現、実画面の評価。共有本文を3製品の `ui-ux-design/SKILL.md.tmpl` へ直接include | 一般の要求整理・実装・承認・チーム編成 |
| `.chezmoitemplates/agent/engineering/design-doc.md` と各製品の `design-doc` スキル | 設計書・仕様書・アーキテクチャ文書の作成・更新・構成整理・レビューを行う担当。該当行為の前 | 2段階執筆、抽象度階層とビュー分離、図表先行・散文重複禁止、既存モデリングスキルとの連携。共有本文を3製品の `design-doc/SKILL.md.tmpl` へ直接include | 用語集・ADR形式の再定義、一般の承認・チーム編成 |
| `.chezmoitemplates/agent/engineering/platforms/colab.md` と各製品の `colab-ops` スキル | Colabノートブックの設計・実装・変更を行う担当。該当行為の前 | GPUの割り当てと適合の確認、入力と結果保存、ランタイムの維持、実行環境の選択。共有本文を3製品の `colab-ops/SKILL.md.tmpl` へ直接include | 言語別の開発手順、一般の承認・操作手順 |
| `docs/design-guidelines.md` | デザイン指示の利用者・メンテナ | 設計意図、教材との対応・限界、受入ケース、正本への入口 | 通常業務の独自規則 |
| `.chezmoitemplates/agent/team/planning.md` | Codexのroot、Claude CodeのParent・兼務root、Antigravityのroot | 確定条件を踏まえた調査・仮説検証・設計、後追い裏付け調査・証拠基準・引き直し／チャレンジ、分担・受入条件、検証計画、統合、独立レビュー、記録・再利用 | rootの意図整理、実装実行手順、製品別設定 |
| `.chezmoitemplates/agent/team/child.md` | worker・Advisor・Reviewer・assistant | 指定範囲への集中、矛盾・実現困難等の返却、再委任禁止 | 案件全体の要求整理・統合、共通の報告書式 |
| 同ディレクトリの `interface.md` | エージェント間で通信する全担当 | 英語の委任・報告・質問・訂正の共通契約、原文の扱い、項目の意味・省略条件 | 人への回答形式、担当選択、権限付与、レビュー条件 |
| 同ディレクトリの `worker.md` | worker | 指示範囲内の局所判断・実行・検証 | ユーザー意図の再定義、案件全体の受入 |
| 同ディレクトリの `advisor.md` | Advisor | 方針相談・成立条件・改善案 | 独立レビュー、ユーザー承認 |
| 同ディレクトリの `reviewer.md` | Reviewer | 原依頼・解釈・成果の整合、企画・設計の後追い裏付け検閲と行動制約、ユーザーへ返せるかの判定 | childの工程管理、成果の作成 |
| 各環境の編成定義（3製品とも `agent-planning` スキルの `references/team.md.tmpl`） | root・起動担当 | 製品別編成表・識別子・モデル対応・起動制約 | 共通案件運用の全文、承認ゲート再定義 |
| 各環境の root 入口（Codexは `common/root.md.tmpl`、Claudeは `common/root.md.tmpl`・`root-delegate.md.tmpl`・`root-parent.md.tmpl`、Antigravityは `GEMINI.md.tmpl`）と3製品共通の `agent-planning` / `agent-recovery` スキル | root・企画担当。各本文の読込条件に従う | 共有運用正本の直接includeと製品別の責務・読込・引継ぎ | 編成表や復旧本文の一括include、実装詳細 |
| 各環境の `common/implementation.md.tmpl` と実作業・操作用テンプレート | 該当行為の担当 | 実作業/操作の正本配布、行為前の参照先・製品固有手順 | 全担当への実装詳細の常設 |
| `private_dot_codex/agents/*.toml.tmpl` | 起動側と該当ロール | モデル・effort等の設定、固有の目的・入出力・制約、共通本文の取り込み | 取り込む共通本文の言い換え、rootに対する長い行動指示 |
| `private_dot_claude/agents/*.md.tmpl` | 起動側と該当ロール | Claudeの責務別assistant・worker・advisor・reviewerの設定と共通本文の取り込み | 旧職能ロールの復活、共通ゲートの再定義 |
| `private_dot_gemini/config/agents/*.md.tmpl` | 起動側と該当ロール | Antigravityの責務別assistant・worker・advisor・reviewerの設定（`subagent`/`mainAgent`/`tools`）と共通本文の取り込み | 組み込みエージェント名との衝突、共通ゲートの再定義 |
| 各製品の `skills/*`（Codexは `private_dot_agents/skills/`、Claudeは `private_dot_claude/skills/`、Antigravityは `private_dot_gemini/config/skills/`）と `.chezmoitemplates/agent/skills/` | 業務別・運用スキルを適用する全担当 | Open Agent Skills 形式の3製品共通10スキル（`dev-workflow`, `ui-ux-design`, `design-doc`, `colab-ops`, `security-review`, `project-instructions`, `tech-reference`, `agent-operations`, `agent-planning`, `agent-recovery`）＋補助スクリプト（`detect_env.py`, `init_agent_tmp.py`, `check_instructions.py`） | 常時ルール・安全必須ゲート（`core`, `root`, `change-control`）の代替 |
| `.chezmoidata/external_skills.json` と `.chezmoiexternal.toml.tmpl` | 保守担当・chezmoi・CI | 外部定評スキル（`systematic-debugging`, `verification-before-completion`, `frontend-design`, `web-design-guidelines` 等）のコミット SHA・SHA256・監査済みファイル一覧のピン留め定義 | 未監査ブランチ参照、MCP・認証を伴うプラグイン管理 |
| `docs/codex-subagents.md` | 構造を知りたい利用者 | 全体像、情報の流れ、設計意図、正本へのリンク | 運用規則の独自追加、詳細手順の複製 |
| `docs/codex-agent-model-selection.md` | 編成を確認・評価する利用者とメンテナ | 設定由来の比較表、評価・受入ケース、変更経緯 | 設定や権限の別の正本 |
| `docs/codex-model-selection-guidelines.md` | モデルや担当を見直すメンテナ | 仕事の種類別の評価軸、委任を含む総負担、根拠の扱い | 現行設定、採用履歴、変更手順、通常業務の担当選択 |
| `engineering/change-control.md` と各製品common | 変更担当・変更前 | 変更種別の承認条件、テスト・Gitへの導線 | 個別業務の実行手順 |
| `engineering/code-change.md`・`document-config.md` と各製品スキル | 該当業務の担当・実作業前 | `dev-workflow`・`project-instructions` スキルの入口本文と `references/` への導線 | 共通承認・レビューの再定義 |
| `docs/agent-interface-examples.md` | 共通契約の利用者・保守担当 | エージェント間通信の記入例と設計参考 | 運用規則の追加 |
| `docs/market-data-sources-history.md` | 過去記録を確認する保守担当 | 旧台帳の保存。配布しない | 現在の取得経路・利用許可の指定 |
| `docs/instruction-reading-results.md` | 整理結果を確認する保守担当 | 固定基準との比較結果、経路変更の説明、検証限界 | 規則の正本 |
| 本書 | 指示を追加・変更・整理するメンテナ | 配置、重複、参照、変更・検証の基準 | 通常業務で読むべき行動規則 |
| `scripts/measure-instructions.py`、`scripts/test_measure_instructions.py` | 保守担当・CI | 読込量の計測と計測器の検証 | 指示の権限や本文の変更 |
| `scripts/validate-agent-rules.py`、`scripts/test_validate_agent_rules.py` | 保守担当・CI | Antigravityのルール上限・二重読込防止・Skill/Agent互換性の検証とテスト | 指示の権限や本文の変更 |
| `docs/instruction-reading-cases.json`、`docs/instruction-reading-baseline.json` | 保守担当・レビュー担当 | 担当×業務の読込条件・経路、比較用基準値 | 実行時のルーティング規則 |
| `README.md` | リポジトリ利用者 | 目的、構造、各資料への入口 | 上記各文書の詳細な再掲 |

共有本文を変更するときは、include元を検索して双方への影響を確認する。製品固有の設定値・ツール権限は各環境の末端テンプレートで管理する。新しい種類の文書が必要なら、読者・読む契機・所有内容・参照元を先にこの表へ定める。

## 担当ごとの受領時点

全担当は `rules/core.md` を直接受領する。エージェント間の共通契約 `team/interface.md` は全専用設定と3製品の `agent-planning` スキル（`references/interface.md.tmpl`）から直接includeする。専用ロールは起動時、rootは初回委任前に受領し、既読不変なら再読しない。root/planning入口へ共通契約を重複includeしない。末端担当への必要安全の配布は、グローバル指示を継承するかどうかに依存しない。汎用入口に実作業の詳細を常設しない。

| 担当 | 起動時の専用本文 | 追加で読む時点 |
| --- | --- | --- |
| Codexのroot | グローバル入口のcore | 案件開始時に `common/root.md`。実質的な企画・設計や新規課題への構造的・網羅的な提案、委任前に `agent-planning` スキル（編成・interface含む）。復旧は `agent-recovery` スキル |
| Antigravity / Geminiのroot | グローバル入口（`GEMINI.md`：core・root・change-control・implementationを直接同梱） | 実質的な企画・設計や新規課題への構造的・網羅的な提案、委任前に `agent-planning` スキル（編成・interface含む）。操作・中間保存前に `agent-operations` スキル。復旧は `agent-recovery` スキル |
| Claude Codeのroot | グローバル入口のcore、既定モードと開始時の選択 | 案件開始時に `common/root.md` と選んだモードの本文1件。復旧は `agent-recovery` スキル |
| Claude CodeのParent・兼務root | 兼務rootは上記のrootと同じ。プロジェクト定義で独立したParentを置く場合はその定義 | `agent-planning` スキル（編成・interface含む）。自ら実作業をする前は `common/implementation.md` と必要スキル |
| Worker | core、team/child.md、team/worker.md | 実作業前に `common/implementation.md`・`common/change-control.md`、業務に応じて `dev-workflow` 等の共通スキルと必要リファレンス |
| Reviewer・Advisor・assistant | core、team/child.md、担当別本文 | 委任された案件資料・必要な個別規約。実装詳細は一括配布しない |

Codexはユーザーが選んだrootで直接進め、必要な局所作業のみ担当を起動する。Claude Codeは開始時の指定を優先し、既定はParent兼務モードとする。委任やレビューに先立つ読込は各製品のroot運用とplanningに従う。実作業・操作・記録などの行為前に読む資料はcoreから案内し、専用ロールに重ねて記載しない。既読不変なら再読不要。必読資料が取得できなければ該当行為を進めない。

## 用語の表記

Codexの会話全体を担当するエージェントは、小文字の `root` に統一する。rootと末端担当の役割は[チームの全体像](codex-subagents.md)に示す。設定の識別子・ファイル名、過去の原文引用は表記統一のために改変しない。

## 配置を決める順序

1. 追加する内容が「業務の行動規則」「ロール固有の手順・設定」「人向けの説明」「メンテナの編集規則」のどれかを決める。
2. 対象読者と、その情報が必要になる場面を特定する。全員に必要なら共通本文、特定ロールだけならその本文へ置く。
3. 同じ判断を既に定める正本を検索する。存在するならそこを修正し、別の場所に補足規則を積み上げない。
4. 新規文書に分けるのは、読者・読む契機・更新理由が独立し、参照経路を維持できる場合とする。文字数だけで細分化しない。

## 重複と参照の基準

- 一つの判断規則には一つの正本を置く。正本以外には、必要な短い要約と参照先だけを置き、条件・例外を独自に追加しない。
- includeによる同じ本文の配布は、手書きの重複とは区別する。各担当に必要な本文が届くことを優先するが、取り込み後に同じ説明を再記述しない。
- 必須のcoreはグローバル入口と全専用設定から直接includeする。末端はchildと担当別本文も直接includeする。条件読込のroot/planning/implementation/operations等は両製品のcommonテンプレートから直接includeして配布する。共有Markdownに評価されない入れ子のincludeを置かない。
- 参照だけで届くと仮定しない。通常業務の担当が保守用docsを読まなくても動けるよう、必要な指示は配布される本文に含めるか、実際に読める配布先と読む契機を指定する。
- sourceの相対リンクと配布先の参照を区別する。メンテナ向け資料ではsourceへリンクし、運用本文に配布されないdocsへの必須参照を作らない。
- ロール側には「この担当が何を受け取り、何を判断し、何を返すか」を書く。依頼側には「いつ誰へ何を渡し、結果をどう扱うか」を書く。同じ受け渡しを両側から説明しても、共通原則や相手の手順全文は繰り返さない。
- 人向けの図・比較表は正本の説明として再掲できる。正本へのリンクを付け、正本変更時に追従させる。受入ケースは規則の具体化であり、新たな権限や例外を追加する場所にしない。
- 入口文書には詳細へ進むための要点を残す。重要な制約を削って短くするのではなく、判断の分岐が増える箇所を適切な正本へ移す。

## 変更と確認の手順

1. 変更前に、変更する判断規則、その正本、include・参照元、影響するロールと説明資料を特定する。
2. 内容を変える変更と、意味を保つ移動・重複除去を区別し、承認範囲を確認する。整理を理由に未承認の権限変更を混ぜない。
3. 正本を更新し、依存する本文・説明・リンクを同じ変更で合わせる。切り出した本文への入口を確保してから旧記述を整理する。過去の説明を残す場合は履歴であると明示する。
4. sourceの検索・差分確認で、同じ規則の別表現、古い例外、参照切れ、共通本文の再説明が残っていないか確認する。文書単体だけでなく、対象ロールが受け取る本文全体で確認する。
5. 既存の構文・include検証に加え、通常経路・例外・未解決時の受け渡しを具体例で照合する。静的な照合と実際のモデル動作試験を区別する。chezmoi実行と実環境反映には別途明示指示が必要である。

完了時は、正本の配置、削減した重複、保持した条件・例外、検証と未検証範囲を報告する。構文検査が通っただけで読みやすさや行動の改善を実証済みとしない。

## 運用上の確認

### 指示の読込量を計測する

指示本文・include・参照条件を変更するときは、次のコマンドで変更前後を比較する。Python 3.9以降の標準ライブラリだけを使い、chezmoiやテンプレート内の処理を実行しない。

```sh
python3 scripts/measure-instructions.py
python3 scripts/measure-instructions.py --format json
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

- 主指標は担当×業務の総読込文字数。初期読込は全専用ロールを別ケースにする。各ケースは独立して計測し、異なる担当へ同じ安全規約を配ることを重複削減の対象にしない。
- Unicodeコードポイント数で数え、空白・改行を含む。改行はLFへ正規化し、トークン数・課金額・実測コンテキスト量とは呼ばない。案件資料・依頼文・ツール出力は対象外。グローバル指示や履歴の継承はケースで明記し、専用設定へ暗黙加算しない。
- `include "相対パス"` を再帰展開する。Codexは改行直後から始まる三重引用符の `developer_instructions` 本文のみ、Claudeは先頭frontmatterを除く本文を数える。Codex本文のエスケープや他のテンプレート式等、未対応の構文はエラーにし、推定で通さない。
- 総読込文字数は同じ本文の再登場も数える。固有本文文字数は同一sourceファイルの同じ区間を一度だけ数える。重複文字数はその差。同文でも異なるsourceに手書きされたものは自動重複判定しない。意味上の重複は別途レビューする。
- ファイル読込回数は入口とinclude先の出現回数、固有ファイル数はその異なり数。実ツール呼出回数ではない。出力にはケース条件、読込理由、展開先一覧・出現回数を含める。
- 自然言語の参照条件は自動解析しない。ケース定義に読込順と理由を明記する。既読不変で再読不要な参照は一度だけ列挙するが、複数入口に埋め込まれた同じ本文は重複として数える。
- 新規ガイド・読込条件・ロールの追加や廃止時はケース定義も確認する。対象業務の意味を維持した経路変更と、業務・検証範囲を狭める変更を区別し、削減を過大評価しない。ケースの追加・削除・定義変更はレポートで明示される。
- CIは計測エラー（欠落・循環・未対応構文等）を失敗にする。文字数増加には理由を付けてレビューし、増加だけでは失敗にしない。必要な安全・承認条件の欠落で数値を改善しない。一律上限・削減率は現時点で設けない。
- 基準値は2026-11-06の整理前sourceを初期値とする。基準更新は計測方法・ケース条件・増減理由をレビューしてから、次の明示コマンドで行う。通常実行・CIでは更新しない。計測方法変更時はmeasurement_versionも変更し、旧値との単純比較を避ける。

```sh
python3 scripts/measure-instructions.py --write-baseline
```

基準値には本文そのものや端末固有絶対パスを保存しない。基準値更新の理由と前後差を変更説明に残す。計測器・テストは `scripts/`、ケースと基準値は `docs/` に置き、いずれも配布対象外とする。

### ルール上限とスキル・エージェント互換性を検証する

Antigravity の常時ルール上限（1 ファイル 24,000 bytes、合算 20,000 tokens 予算に対する保守的上限）、二重読込防止、および 3 製品共通の `SKILL.md` / Antigravity カスタムエージェント frontmatter の整合は、次のコマンドと GitHub Actions で常時テストする。Python 3.9 以降の標準ライブラリのみを使用し、`chezmoi` を実行しない。

```sh
python3 scripts/validate-agent-rules.py
python3 -B -m unittest discover -s scripts -p 'test_*.py'
```

- 1 ファイル上限: 展開後の Antigravity ルールファイルは UTF-8 で 24,000 bytes 以下とする（20,000 bytes 超は警告）。
- 常時ルール合算予算: Antigravity の常時読込ルール合計は保守的上限（36,000 bytes かつ 15,000 文字）以下とする。
- 二重読込防止: 複数の常時ルールファイル（`GEMINI.md.tmpl` と `config/rules/*` 等）に同一の共有テンプレート（例: `core.md`）を重複 `include` しない。
- Skill 互換性: 3 製品共通の `SKILL.md` は YAML frontmatter に `name`（親ディレクトリ名と一致、kebab-case、64 文字以内）と `description`（非空、500 文字以内）を必須とする。
- CI ではこれに加え、`chezmoi execute-template` による展開結果に対しても同じルール上限・構文検査を実行する。

整理ごとに対象・保持条件・検証結果を確認する。共通の安全・承認境界はcore、課題設定と承認仲介はroot、指摘後の修正・交代はrecovery、企画・受入・独立レビューはplanning、末端責務はchildと担当別本文、実作業はengineeringが所有する。製品別の責務と引継ぎは対応する入口で定める。全ロールは共通原則を明示的に取り込む。保守用docsを運用時の必須参照にしない。

## Codexのモデル更新手順

### 候補と影響を確認する

1. 新モデルの公開・旧モデルの廃止予定・利用条件の変更・実運用での問題を見直しの契機とする。対象ロールと担当業務、現行のモデル・effort、選び直す理由を [TOMLテンプレート](../private_dot_codex/agents/) と [チーム設定](../private_dot_agents/skills/agent-planning/references/team.md.tmpl) から整理する。
2. [Codexのモデル資料](https://learn.chatgpt.com/docs/models) と [変更履歴](https://learn.chatgpt.com/docs/changelog) で、対象クライアントでの提供、正式なモデルID、プラン・ワークスペース条件を確認する。対応effortや最低CLI版は、対象版の一次資料や [Codexの公開モデルカタログ](https://github.com/openai/codex/blob/main/codex-rs/models-manager/models.json) の該当リリースタグで照合する。APIでの提供、クライアントの対応、利用環境のアカウントでの起動可否はそれぞれ記録する。
3. 候補ごとにロールの用途と必要なツール、入力形式、コンテキスト、権限を照合する。同じ系統の後継は現行effortを起点とする。非対応の場合は候補値を根拠付きで比較し、選定根拠が足りなければそのロールを保留する。[モデル選定基準](codex-model-selection-guidelines.md)に沿って、代表案件で必要な品質と総負担を定め、候補を評価する。担当や権限の変更が承認範囲を超える場合は確認する。

### ロールごとに判断する

| 判定 | 条件 | 次の作業 |
| --- | --- | --- |
| 採用 | 必要条件を満たし、代表案件や既存運用の観測で受入条件を満たす根拠がある | sourceを更新し、確認の範囲を記録する |
| 暫定採用 | Codexの仕様でモデルID・effortとロールに必須の互換性を確認でき、用途の適合や品質・総負担に改善を見込める根拠がある。実環境での検証に未確認の項目が残り、source差分を戻せる | sourceを更新し、未確認事項、再評価の条件、戻す設定を記録する |
| 維持 | 候補が現在の用途で満たす条件や改善の根拠を確認した結果、現行設定を選ぶ理由がある | 設定と判断理由を記録する |
| 保留 | Codex非対応や必要なeffort・ツールの欠落が判明した、または重要な仕様・影響を確認できない | 該当ロールの設定を維持し、再判断に必要な証拠を記録する |

### sourceを更新して照合する

1. 各TOMLを設定の正本とし、採用したモデルID・effortを変更する。[CI](../.github/workflows/validate-codex-agents.yml) のモデル対応表とロール別期待値、[モデル選択資料](codex-agent-model-selection.md) の現行表と判断履歴を同じ差分で更新する。起動者・役割・呼出先・独立レビューの要件に変更がある場合は、チーム設定と対応する受入ケースも更新する。
2. 旧IDと対象ロール名を検索し、現行設定への更新漏れを確認する。差分で承認済みの変更範囲、呼出経路、共通指示のincludeを照合する。上記の計測とユニットテストを実行し、CIの `Validate team policy in source` でモデルID・effort・ロール・includeの整合を確認する。テンプレート展開は既存CIの対象とする。
3. 代表ケースでは、対象の役割で必須の入力・ツールを扱えるか、期待した呼出経路と権限で動けるか、成果が受入条件を満たすかを確認する。実際の起動は既存の承認・操作範囲に従う。静的照合、CI、実モデルの結果は個別に記録する。実運用で起動失敗や受入条件を満たさない結果が出た場合は、原因をモデル・effort・指示・権限・環境の観点から確認し、記録した旧設定への復帰か、条件の修正かを判断する。

### 決定根拠を残す

- 現行設定と判断の変遷は[選択記録](codex-agent-model-selection.md)に集約する。
- 見直しごとに日付、旧設定、新設定、対象の呼出元・仕事、採用または維持の理由、反証・限界、未確認事項を記録する。過去の結論と理由は履歴に残す。
- [モデル選定基準](codex-model-selection-guidelines.md)の根拠区分に沿って、出典URL、確認日、比較条件、次の見直しの契機を記録する。

## 外部スキルの導入・監査・更新手順

外部の定評スキルは、本リポジトリの `.chezmoidata/external_skills.json` と `.chezmoiexternal.toml.tmpl` で 40 桁コミット SHA・アーカイブ SHA256・監査済みファイル一覧を固定し、3 製品の公式スキル領域（`~/.agents/skills/`, `~/.claude/skills/`, `~/.gemini/config/skills/`）へ配布する。追加・更新・廃止は個別の案件（PR）として実施する。

1. **FIT & GAP 評価**：既存の自前スキル・安全規約（特に `core.md`、`agent-operations`、TDD の使い捨てツール例外、`.agent-tmp/` 規約）と衝突しないか、自前保守を置き換え・補完する価値があるかを確認する。
2. **セキュリティ監査（必須）**：対象リポジトリの特定 40 桁コミット SHA のアーカイブから抽出対象となる全ファイル（`SKILL.md`・`references/`・スクリプト）を読み取り、外部通信・隠しコマンド実行・機密ファイル探索・プロンプトインジェクション・不要な権限要求がないことを確認する。
3. **ピン留め更新**：`.chezmoidata/external_skills.json` に `repo`・40 桁 `commit`・64 桁 `sha256`・`archive_prefix`・`source_path`・`audited_at`・`targets`・監査済み `files` 一覧を記録する（ブランチ名・タグ名参照は禁止）。
4. **検証**：ローカルで `python3 scripts/validate-agent-rules.py` とユニットテストを実行し、PR 上の GitHub Actions で `.chezmoiexternal.toml.tmpl` の実展開・SHA256 検証・一時ディレクトリへの `chezmoi apply` テストが通ることを確認する。
