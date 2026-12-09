# Codexエージェントチーム

ユーザーがチャットのrootに使うモデルとeffortを選ぶ。rootは目的・承認・調査・制作・検証・統合に責任を持ち、原則として直接進める。切り出せる作業に委任の利点がある場合や、重要な判断に独立した視点が必要な場合は、末端担当をrootが直接起動する。

## rootの四つの系統

| ユーザーが選ぶroot | 局所作業の候補 |
| --- | --- |
| Luna high | Luna low、Terra medium |
| Sol low / medium | 上記に加え Luna high |
| Sol high / xhigh、Astra low | 上記に加え Sol low |
| Astra medium | 上記に加え Sol high |

候補は作業の内容とrootが受入を確認できるかで選ぶ。系統は実行環境が明示する現在のモデル・effortまたはユーザー指定から確認する。不明なら最初の依頼から適切な系統を提案してユーザーに確認し、同じチャットで引き継ぐ。確認待ちの間は直接作業と共通候補のLuna low・Terra mediumで進められる範囲を扱う。詳細は[root運用](../private_dot_codex/common/root.md.tmpl)を参照する。rootはモデル・effortの変更や案件全体の委任を自動で行わない。前提・判断・成果を共有する続きは同じチャットで扱い、独立した仕事を分ける場合はユーザーが別チャットのrootを選べる。ロール名、用途、起動条件は[チーム設定](../private_dot_agents/skills/agent-planning/references/team.md.tmpl)を参照する。

## 局所作業と独立レビュー

| 担当 | 受け取る内容と返す結果 |
| --- | --- |
| Assistant | 指定された文書や視覚資料を読み、必要な根拠と不確実性を返す |
| Worker | 範囲・方針・受入条件を受け取り、独立して進められる局所作業と検証を返す |
| Advisor | 判断を左右する前提・方針の検討を受け、選択肢、成立条件、助言を返す |
| Reviewer | 原依頼・解釈・対象版・根拠を受け取り、ユーザー意図と結論の妥当性を独立評価する |

Assistantは全系統で利用できる。Advisor・Reviewerは、rootの系統を起動理由にせず、論点の難度・影響・別の視点による効果を踏まえて選ぶ。通常の検証はrootが行う。Reviewerが作成者と同じモデル・effortでも、作成・設計・統合・助言に参加していない別個体なら独立性を確保できる。独立レビューが必要な場合は、修正後の版と判定まで追えるようにする。

委任時は成果の範囲・所有・裁量・承認・検証方法を明示する。rootは依頼した条件に成果と根拠を照らして受け入れ、全体へ統合する。末端担当は再委任しない。変更はWorkerの所有範囲で扱い、Assistant・Advisor・Reviewerは読み取りと報告を担う。委任と結果報告の英語書式は[共通インターフェース](../.chezmoitemplates/agent/team/interface.md)と[記入例](agent-interface-examples.md)を参照する。

## 指摘後の修正

具体的な不足は元の作成担当が修正する。改善点を絞れない広域・抽象的な指摘では、切り出せる範囲を別Workerが原依頼から再作成する。案件全体やroot自身の判断を見直す必要がある場合は、原依頼と確認済みの根拠を引き継げるようにし、ユーザーが別のrootを選ぶ。独立レビューの要否は通常の条件に従う。[Codexの復旧手順](../private_dot_agents/skills/agent-recovery/SKILL.md.tmpl)

## 正本

- [root運用](../private_dot_codex/common/root.md.tmpl)と[企画・統合](../private_dot_agents/skills/agent-planning/SKILL.md.tmpl)は、意図・承認・直接実行、局所委任・受入・独立レビューを定める。
- [チーム設定](../private_dot_agents/skills/agent-planning/references/team.md.tmpl)と[各ロールのTOML](../private_dot_codex/agents/)は、担当の選択条件とモデル・effortを定める。
- [共通の原理原則](../.chezmoitemplates/agent/rules/core.md)と[実作業の入口](../.chezmoitemplates/agent/engineering/implementation.md)は、全担当の権限境界と行為前の読込条件を定める。
- [モデル選択資料](codex-agent-model-selection.md)は、設定の経緯と受入ケースを示す。
