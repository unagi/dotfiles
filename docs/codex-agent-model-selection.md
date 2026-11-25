# Codexモデル・effortの選択記録

## 現行設定（2026-11-18）

Sol系7ロールとAstra系3ロールをGPT-6.2へ暫定更新した。統括判断が限定された案件ではSol medium Parentを基本にし、実行部分は仕事内容で分担する。Terra mediumも暫定値とする。

設定の正本は各TOML。担当とレビューの順序、編成・呼出権限、選定基準と更新手順はそれぞれの資料を参照する。[root運用](../.chezmoitemplates/agent/team/root.md)・[企画・統合](../.chezmoitemplates/agent/team/planning.md)・[チーム設定](../dot_codex/common/team.md.tmpl)・[モデル選定基準](codex-model-selection-guidelines.md)・[モデル更新手順](instruction-maintenance.md#codexのモデル更新手順)

| ロール | モデル | effort |
| --- | --- | --- |
| [advisor-astra](../dot_codex/agents/advisor-astra.toml.tmpl) | gpt-6.2-astra | medium |
| [advisor-sol](../dot_codex/agents/advisor-sol.toml.tmpl) | gpt-6.2-sol | xhigh |
| [assistant-luna](../dot_codex/agents/assistant-luna.toml.tmpl) | gpt-6-luna | high |
| [assistant-terra](../dot_codex/agents/assistant-terra.toml.tmpl) | gpt-6.1-terra | medium |
| [parent-astra](../dot_codex/agents/parent-astra.toml.tmpl) | gpt-6.2-astra | low |
| [parent-sol](../dot_codex/agents/parent-sol.toml.tmpl) | gpt-6.2-sol | medium |
| [parent-sol-high](../dot_codex/agents/parent-sol-high.toml.tmpl) | gpt-6.2-sol | high |
| [parent-sol-xhigh](../dot_codex/agents/parent-sol-xhigh.toml.tmpl) | gpt-6.2-sol | xhigh |
| [reviewer-astra](../dot_codex/agents/reviewer-astra.toml.tmpl) | gpt-6.2-astra | medium |
| [reviewer-sol](../dot_codex/agents/reviewer-sol.toml.tmpl) | gpt-6.2-sol | xhigh |
| [worker-luna-high](../dot_codex/agents/worker-luna-high.toml.tmpl) | gpt-6-luna | high |
| [worker-luna-low](../dot_codex/agents/worker-luna-low.toml.tmpl) | gpt-6-luna | low |
| [worker-sol-high](../dot_codex/agents/worker-sol-high.toml.tmpl) | gpt-6.2-sol | high |
| [worker-sol-low](../dot_codex/agents/worker-sol-low.toml.tmpl) | gpt-6.2-sol | low |
| [worker-terra](../dot_codex/agents/worker-terra.toml.tmpl) | gpt-6.1-terra | medium |

Codexのサブエージェントの実行権限は親セッションから継承する。ロールの作業範囲は[チーム設定](../dot_codex/common/team.md.tmpl)に従う。

## 現段階の解釈

- **rootからLuna**：root自身のモデル識別を前提にできず、低effortの失敗を救済できる保証もないためhigh固定。主な目的は履歴負担の分離。rootがParentを兼務してもこの条件を変えない。
- **Sol ParentからLuna**：明確な指示と容易な受入ならlow、照合や解釈で手戻りが懸念されるならhigh。軽量側と手戻り予防側の差を明確にするためlow/highの2階級を維持する。AAではmediumがlowよりhighに近いため、mediumを軽量側に採る優先度は低い。「lowとmediumが同等だからlow」という従来の根拠は採らない。medium自体を無価値とは扱わない。
- **費用と手戻り**：LunaがSolより安いという前提で、高effortを単価だけで避けない。採用判断は指示・検査・再実行を含む総負担で行う。API価格の差をCodex利用枠の比率や実作業費用へ直接換算しない。
- **rootからTerra**：画像・画面・文書レイアウトの読解が中心ならassistant-terra / mediumを選ぶ。読み取り専用で、入力・保存などの変更操作は行わない。検索・抽出・要約用のassistant-luna / highは維持する。
- **Sol Parent / medium**：範囲・方針・受入条件を明確にでき、Parentに残る統括判断が限定された案件の基本。定型案件に限定せず、文章力・画像理解を必要とする局所実行をTerraへ渡す案件も含む。Luna / Terraを仕事内容で選び、委任の利点が乏しければ直接完結する。
- **Sol Parent / high・xhigh**：要求間の競合、原因分析、複数成果の難しい統合など、深い全体判断が残る場合に選ぶ。案件規模や局所実行の難しさだけで選ばず、xhighを使うためにmediumやhighの失敗を順に経験する必要もない。Luna / Terraを仕事内容で選び、方針確定・境界明確・受入容易な局所実行だけSol low workerを選べる。難しい局所推論をSol lowに渡さない。
- **Terra worker / medium**：Sol系・Astra系Parentから、方針・範囲・受入条件が確定した文章修正、画像照合、画面操作、限定的なUI修正を受ける。機械的に検査できる作業はLuna、難しいコードの因果分析や整合判断はSol側で扱う。Luna失敗後の自動昇格先とせず、最初から仕事内容で選ぶ。必要なツール・アクセス権と保存結果の確認を別に確保する。
- **Astra Parent / low**：分割後も重大な競合仮説・矛盾の統合判断が残り、Sol high / xhigh ParentとAdvisor・独立Reviewerで補いにくい具体的な高難度に限定する。規模や作業量だけを理由に選ばない。Sol low / high workerを維持し、文章・画像・画面を中心とする局所実行にはTerraも使える。
- **worker委任の目的**：独立して起動したParentはrootの全履歴から分離されている。履歴分離だけでworkerを起動せず、起動・引継ぎ・検査・再依頼を含む完了時間または実効費用の改善を見込める独立作業を渡す。新しい仕事では目的・範囲・判断難度から担当を選び直し、継続・訂正には引き続き適合する元担当を使う。利点が乏しければParentが直接進める。[委任モード](../.chezmoitemplates/agent/team/root-delegate.md)・[企画・統合](../.chezmoitemplates/agent/team/planning.md)
- **Reviewer / Advisor**：Sol xhigh、Astra mediumを維持する。Reviewerは全体の論理とユーザー意図、Advisorは方針の成立条件と改善を扱い、同じ個体で兼務しない。Sol xhigh Parentと同じeffortでも、独立した入力と評価基準による役割の分離に意味がある。モデル・effort差だけで品質を保証しない。
- 定義上選べるeffortと実用上の採用価値は別であり、effortと能力の線形関係は仮定しない。ロールに採らなかったeffortを一律に無価値と結論しない。

## 2026-11-18の更新判断と限界

| 旧モデル → 新モデル | 対象ロール・effort | 判定 |
| --- | --- | --- |
| `gpt-6.1-sol` → `gpt-6.2-sol` | rootから起動するParent（medium / high / xhigh）、既存の編成で許可されたworker（low / high）、Advisor・Reviewer（xhigh） | 暫定採用 |
| `gpt-6-astra` → `gpt-6.2-astra` | 高難度の統合を担うParent（low）、Astra系のAdvisor・Reviewer（medium） | 暫定採用 |

- **互換性**。2026-11-18に公式資料を確認した。両モデルは11月17日にCodexへ提供され、CLI 0.170.0の公開カタログではいずれも最低CLI版は0.166.0。既存のeffort、テキスト・画像入力、マルチエージェントの方式、旧モデルと同じ既定コンテキスト（Sol 500,000、Astra 272,000）を確認した。作業環境で確認したCLIは `0.169.0-alpha.11.1`。[Codexモデル資料](https://learn.chatgpt.com/docs/models)・[CLI 0.170.0のモデルカタログ](https://github.com/openai/codex/blob/rust-v0.170.0/codex-rs/models-manager/models.json)
- **採用根拠**。Solの既存ロールに対応する日常のコーディング・複数段階の作業と、Astraの既存ロールに対応する難しいコード・統合作業が公式の推奨用途に合う。公式評価では旧世代から品質・効率の改善が報告されている。CodexのStandardクレジット単価は旧Solと同額、Astraは入出力が20%減、キャッシュ入力が60%減。Lunaは定型処理の低コスト枠、Terraは文章・視覚・画面操作の枠として維持する。[公式発表](https://openai.com/index/introducing-gpt-6-2-astra-sol/)・[Codexの利用枠とクレジット単価](https://learn.chatgpt.com/docs/pricing)
- **確認範囲と復帰条件**。利用アカウントでの起動、代表案件での品質・待ち時間・手戻り・利用枠消費は未確認。Parentからの子ロール起動、Advisorの成立条件の指摘、独立Reviewerの要求照合を代表ケースとする。起動失敗や受入条件を満たさない結果が出た場合は、環境・権限・指示・モデルを切り分け、必要に応じて表の旧モデルへ復帰し、TOML・CI期待値・現行表をそろえる。このモデル更新ではeffort、ロール識別子、呼出経路、当時のロールTOMLの `sandbox_mode` を引き継いだ。

## 2026-10-29の見直し根拠と限界

以下の公式情報は2026-10-29に確認した。旧13ロールにassistant-terraとworker-terraを追加し、15ロールとした。この更新では、既存のモデル・effort、当時のロールTOMLの `sandbox_mode`、Advisor / Reviewerの分離、Sol medium配下のSol worker禁止、root兼務時のLuna high固定を維持した。

- **公式の用途**：[モデル選択ガイド](https://developers.openai.com/api/docs/guides/model-selection)はTerraを、資料に基づく簡潔な文章、成果が明確なcomputer-use、限定的なコード修正の候補とする。これを画像・画面の読み取り専用assistantと、確定方針下のworkerへ対応付けた。Parentの統合・受入や独立レビューの優位を示すものではないため、Terra Parent / Advisor / Reviewerは追加しない。
- **公式仕様と暫定effort**：[TerraのAPI仕様](https://developers.openai.com/api/docs/models/gpt-6.1-terra)ではmediumが既定で、複数effortを選べる。2ロールともmediumから始めるのは設定の種類を抑える運用判断であり、API既定値をCodexでの最適値と見なしたものではない。[公式モデル資料](https://learn.chatgpt.com/docs/models)によるCLIの必要バージョンは0.159.0以降。クライアント・ツール・権限の利用可能性は別に確認する。
- **公式の費用情報**：[Standardクレジット単価](https://learn.chatgpt.com/docs/pricing)は、100万トークン当たり入力 / キャッシュ入力 / 出力がLunaで2.5 / 0.25 / 12.5、Terraで25 / 1.25 / 125、Sol 6.1で50 / 2.5 / 250。TerraはSolの半分だが、通常入力・出力はLunaの10倍であり、Lunaを一括置換しない。API単価や定額プランの利用枠、実際の総費用とは区別する。
- **利用者の印象と運用判断**：Sol high / xhighがParentになりがちという利用者の印象を受け、「小〜中規模ではhigh / xhighを基本」から「統括判断が限定されていればmediumを基本」へ変更する。ジョブサイズに加え、Parentに残る要求解釈・方針・統合判断の深さを見る。文章や画面に関する実行の難しさをParentの難しさと同一視しない。
- **期待と未確認事項**：Sol medium＋Terra workerは、適切に切り出せる案件でhigh以上のParentより速度・費用に利点があるという仮説である。起動・引継ぎ・受入・再実行・独立Reviewerを含む総所要時間、利用枠消費、品質は実測していない。委任の負担が勝る小さな案件はParentが直接完結する。日常の直し戻し、保存結果の正確さ、待ち時間・消費の負担感で見直し、比較実験や全件採点は義務化しない。

## 2026-10-01の見直し根拠と限界

[OpenAI公式モデル資料](https://developers.openai.com/api/docs/models/gpt-6.1-sol)はGPT-6.1 Solを複雑な仕事でAstraに近い性能と位置付け、[Astra](https://developers.openai.com/api/docs/models/gpt-6-astra)より低いAPIトークン単価を示す。この位置付けと、Astra Parentが小〜中規模でも選ばれて費用がかさむという利用者の運用上の問題を踏まえ、Sol系の5つの既存ロールを6.1に更新し、Sol high / xhigh Parentを追加した。Sol medium ParentとLuna workerは残し、Astra ParentからSol low / high workerを使う構成も維持した。

[Artificial Analysisのeffort別比較](https://artificialanalysis.ai/models/releases/comparisons/gpt-6-1-sol-vs-gpt-6-astra)では、effortにより課題あたりのAPI費用と性能が変わる。ただしこれはParentの統合能力、childの受入、Codexの利用枠消費を直接測らない。[利用者の同一課題16回ずつの報告](https://www.reddit.com/r/ChatGPT/comments/1wub096/gpt_61_sol_vs_gpt_6_sol_vs_opus_55_testing_quota/)ではSol 6.1 highとmediumのCodex利用枠消費に差が見られたが、lowとParent→childの比較は含まれない。[文章生成の利用者比較](https://www.reddit.com/r/LLMDevs/comments/1wtmb3m/gpt61_sol_seems_like_a_step_back_for_writing/)でもlowとmediumの時間・費用差は小さいが、codingや委任への一般化はできない。

high / xhigh ParentからSol low childへの実効節約幅、Sol high / xhigh ParentとAstra low Parentの総所要時間・利用枠差は未確認である。同一モデルのAPIトークン単価はeffortによって変わらず、推論量や手戻りにより総消費が変わり得る。採用判断は初回費用だけでなく、起動・引継ぎ・検査・再依頼を含む完了までの負担に基づく。API価格をCodex利用枠や実作業費用へ直接換算しない。今回の設定は成立し得る運用案の反映であり、役割ごとの最適値の実証ではない。

## 旧設定のArtificial Analysisによる再確認（2026-09-26）

[Artificial Analysis](https://artificialanalysis.ai/)のIntelligence Index v4.3.2と課題あたりの加重平均API費用を確認した。以下は旧GPT-6 Solを含む当時の設定の記録であり、現行GPT-6.1 Solの値ではない。各モデルページの丸め表示で、各セルは「Index / USD」。

| effort | Luna | Sol | Astra |
| --- | --- | --- | --- |
| low | [21 / 0.0045](https://artificialanalysis.ai/models/gpt-6-luna-low) | [34 / 0.13](https://artificialanalysis.ai/models/gpt-6-sol-low) | [46 / 0.82](https://artificialanalysis.ai/models/gpt-6-astra-low) |
| medium | [29 / 0.02](https://artificialanalysis.ai/models/gpt-6-luna-medium) | [40 / 0.25](https://artificialanalysis.ai/models/gpt-6-sol-medium) | [50 / 1.54](https://artificialanalysis.ai/models/gpt-6-astra-medium) |
| high | [32 / 0.03](https://artificialanalysis.ai/models/gpt-6-luna-high) | [43 / 0.37](https://artificialanalysis.ai/models/gpt-6-sol-high) | [51 / 1.73](https://artificialanalysis.ai/models/gpt-6-astra-high) |
| xhigh | [34 / 0.04](https://artificialanalysis.ai/models/gpt-6-luna-xhigh) | [44 / 0.53](https://artificialanalysis.ai/models/gpt-6-sol-xhigh) | [52 / 2.31](https://artificialanalysis.ai/models/gpt-6-astra-xhigh) |
| max | [37 / 0.07](https://artificialanalysis.ai/models/gpt-6-luna) | [48 / 1.06](https://artificialanalysis.ai/models/gpt-6-sol) | [53 / 3.26](https://artificialanalysis.ai/models/gpt-6-astra) |

[評価方法](https://artificialanalysis.ai/methodology/intelligence-benchmarking)は主に英語・テキストの10評価を統合したもの。総合点は成功率ではなく、Parentの指示能力やReviewerの見落とし率を直接測っていない。小さな点差から役割上の優位を確定しない。API費用をCodex利用枠やチーム総費用へ換算しない。tokens/secは生成中の速度で、Time per TaskもTTFTとoverheadを除くため、実運用の待ち時間とは異なる。

### 当時の維持判断とその強さ

- **全体**：階級間の差と費用配分は役割設計と概ね整合する。現設定を直ちに変更する材料はなく、設定維持への弱い支持と位置付ける。公開ベンチマークが編成の有効性を実証したとは扱わない。
- **Luna low/high**：low→mediumは21→29、medium→highは29→32。2階級に絞るならlow/highの方が差を明確にできる。旧二群仮説による同等性から、編成を単純に保ちつつ階級差を確保する根拠へ改める。
- **Lunaの費用**：highでもSol lowの約4.3分の1であり、高effortを単価だけで避けない考え方と整合する。一方Luna low→highは約6.7倍。旧観測の待ち時間差約1.5倍は一般的な設計定数にしない。
- **Sol Parent / Worker**：Parentのmediumはlowより6点高く、Worker low/highにも9点差がある。現在の役割分担と矛盾しない。highを指示不足の補償に使わない原則は維持する。
- **Sol Reviewer / Advisor**：xhighはmediumのParentより深い検討へ配分する方針を満たす。highとの点差は1、費用増は約43%で、xhighの最適性を強く支持する結果ではない。それでもhighで十分と判断する役割固有の根拠、maxやAstraの追加費用を受け入れる必要性が乏しいため、積極的に選べる対案がない消極的選択としてxhighを維持する。設定上の代案が存在しないという意味ではない。
- **Astra Parent / Reviewer・Advisor**：low→mediumは46→50、費用約1.88倍。入口をlow、深い検討をmediumに置く設計と矛盾しない。high以上への一律変更は行わない。

### 今後の見直し方法

同一条件での誤り率・手戻り時間などの統計的比較は、取得の難しさと案件ごとの再現性の乏しさから、この運用の前提にしない。先に提案したeffort別の比較実験計画は撤回する。比較を完了することを設定維持・見直しの条件にしない。

日常のフィードバックから、ユーザーの満足度、指摘の納得感、意図の理解、手戻り感、待ち時間・費用の負担感を弱い指標として扱う。採点表や全案件の記録を義務化せず、見直しに関係する具体例と変更理由を必要な範囲で残す。指示・役割分担・モデルなどの影響を分離できないため、使用感をモデル単独の性能差や因果関係の証明にしない。

公開ベンチマークは選択肢を絞る補助材料、運用での満足度は維持・見直しの判断材料とする。問題が顕在化した際や有用な公開情報が得られた際に再検討し、情報不足だけを理由に設定を変更し続けない。

## 先行調査の引継ぎ（2026-09-26）

同日の実装前調査で参照した資料と解釈を以下に残す。この節は先行調査の記録であり、今回の実装作業で再取得・追試したものではない。

- **公式**：[Sol/Luna発表](https://openai.com/index/introducing-gpt-6-sol-and-luna/)では高effortの評価例とモデル間比較があり、高effortの実用候補を残す根拠になった。ただし同一モデルの全effort比較ではなく、各workerの最適値は確定できない。[Astra発表](https://openai.com/index/gpt-6-astra/)の評価談はeffortによって反復・検証量も変わり得ることを示唆し、純粋な推論能力だけの差と解釈しなかった。
- **Lunaの外部観測**：[Communityの本人測定](https://community.openai.com/t/announcing-gpt-6-sol-and-gpt-6-luna-in-the-api-codex-and-chatgpt/1399925/6)は限定された課題でLuna/highの費用・品質を支持。一方、[Redditの利用経路比較](https://www.reddit.com/r/codex/comments/1wptlvk/gpt6_luna_in_codex_does_zero_reasoning_high/)はAPI gatewayとCodexの計測差や失敗例を報告していた。経路・反復条件が異なり、群間差や成功率の確定には使わなかった。
- **Solの経験談**：[high等を評価する報告](https://www.reddit.com/r/codex/comments/1wpasz8/anybody_not_having_a_bad_time_with_gpt_6_sol/)と[xhighでも回帰を報告する投稿](https://www.reddit.com/r/codex/comments/1wp5x1a/gpt6_sol_is_not_good/)が併存。高effortは候補だが信頼性の保証ではなく、worker全員high固定の根拠にはしなかった。
- **Astraの経験談**：[高effortで完遂した報告](https://www.reddit.com/r/codex/comments/1wc8y79/astra_observation_it_seems_tuned_to_xhighultra/)は履歴蓄積との交絡があり、[effort選好の比較投稿](https://www.reddit.com/r/codex/comments/1wmcbcu/astra_high_vs_xhigh_vs_max_vs_ultra/)でも評価が割れていた。Advisorのmedium/high/xhighの最適値は未確定とした。

この先行調査時点では、3モデルの全effortを同一の実務課題・受入条件で十分に反復した公開比較は確認できていなかった。その後のAAによる確認と運用上の採否は上記に記録した。世代・利用経路・課題の違いを区別する姿勢は維持するが、独自の統計試験を要求する根拠にはしない。

## 変更経緯

初期のLuna選択は、利用者の「low/mediumとhigh/xhigh/maxの二群で速度・性能が分かれ、旧測定の待ち時間差は約1.5倍」という観測を出発点にしていた。比較条件が未整理の観測であり、今回のAA結果には同等な二群という整理が合わないため、現在の採用根拠にはしない。

| 時点 | 変更・判断 | 理由・残課題 |
| --- | --- | --- |
| 今回の再編前 | 職能別Parent 9種、Luna worker L/Mともxhigh、Sol worker Hはhigh、root補助はLuna low | 職能と難度が混在し、L/Mの設定差がなく、品質基準と呼出元の違いが不明瞭だった |
| 2026-09-26 合意・実装 | 職能を廃止してParent 2種、worker 4種、Advisor 2種、Reviewer 2種、root補助1種へ | 指示・受入の明確さと手戻りリスクで使い分ける。Reviewerを独立した規範にする |
| 同日 適用範囲の具体化 | root兼務でもLuna high、root相談はadvisor-solを共用 | rootの自己識別に依存しない。相談用ロールを重複させない |
| 同日 AAによる再確認 | 設定維持を弱く支持。Luna low/highの選択理由を更新 | low/medium同等という二群仮説ではなく、2階級の差と運用の単純さを根拠とする。旧約1.5倍の待ち時間観測は一般化しない |
| 同日 利用者との判断確定 | Sol xhighを消極的選択として維持。独自比較実験の提案を撤回 | 統計取得と再現性の制約を踏まえ、満足度・使用感などの弱い指標で見直す。最適性の実証とは区別する |
| 2026-10-01 合意・実装 | Sol系5ロールをGPT-6.1 Solへ更新し、Sol high / xhigh Parentを追加 | 小〜中規模ではSolを基本とし、Astra Parentを具体的高難度に限定。Sol high / xhigh Parentには条件付きでSol low workerを許可し、Lunaを基本に維持する |
| 2026-10-06 合意・source更新 | 必要な仕事・委任内容の整理を編成参照より先にし、広域・抽象的な不足は別個体へ交代、狭域・具体的な不足は元担当で継続 | 本人の正誤認識でなく指摘の射程・具体性で分岐。ロール・モデル・effortは変更せず、Advisorのみの修復や二重Parentを避ける。実際の遵守・時間・費用は未検証 |
| 2026-10-29 合意・source更新 | assistant-terra / mediumとworker-terra / mediumを追加。Sol medium Parentを統括判断が限定された案件の基本とし、全Sol系・Astra系ParentからTerra workerを選択可能にする | high / xhighへ寄りやすい入口を改め、局所実行の得意分野で分担する。既存のレビュー・権限境界は維持。速度・総費用・品質の優位とTerra mediumの最適性は未実証 |
| 2026-11-13 合意・source更新 | テスト、変更承認、仕様具体化、レビュー起動、調査・設計見直し、lint抑制を目的・影響による判断原則へ変更 | 毎回の定型手続を減らす。合意要求の無断緩和禁止、安全・権限・明示承認、必要なレビューの独立性は維持。動作・費用の改善は未検証 |
| 同日 担当再利用の修正 | 新しい仕事では目的・範囲・判断難度から担当・モデルを選び直す。継続・訂正は適合する元担当で続ける | 原因分析のParentを単なるパス照合にも再利用した誤りを受けた運用判断。話題の関連や既存担当の存在だけを根拠にしない。モデル設定は変更せず、追従性・費用への効果は未検証 |
| 2026-11-26 source更新 | 全15ロールの `sandbox_mode` と対応するCIの期待値を削除 | 実行権限は親セッションから継承する。変更を行わないロールの行動上の制約は維持する。[公式仕様](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agent-file-schema)・[確認した版の実装](https://github.com/openai/codex/blob/rust-v0.171.0-alpha.13.2/codex-rs/core/src/agent/role.rs#L59-L114) |

職能と旧一律二段階レビューを撤去したが、秘密情報保護・権限・実環境への反映境界は維持する。情報共有方式の詳細再編は保留TODO。

## 受入ケース

| ケース | 期待する動作 |
| --- | --- |
| rootの検索・抽出・要約補助 | assistant-luna/high。Parentを起動しない |
| 原因分析に使ったParentが残っている状態で、別件の委任に必要な資料パスを照合する | rootが必要範囲だけ照合する。参照補助を使うならassistant-luna/high。既存Parentを話題の関連だけで再利用しない |
| 同じ成果への追加情報・訂正で、元担当の仕事内容・モデル・権限が引き続き適合する | 元担当へ必要な差分を渡して継続する。新しい仕事の選定規則を理由に毎回新担当を起動しない |
| rootの画像・画面・文書レイアウトの読解補助 | assistant-terra/medium。読み取り専用とし、変更操作は渡さない |
| モードの指定がない案件の初回 | Codexは委任、ClaudeはParent兼務。共通rootと選んだモードの本文だけを読む。企画、担当起動、復旧の読込は各条件が成立した段階で行う |
| 会話中に確認済みの根拠の意味を質問された | rootが直接説明する。編成表や追加担当は不要 |
| 課題の説明に適用可能な先例がすでにある | rootが構成要素・関係と先例の対応を示し、残る未検証前提を明示する。判断に十分なら追加調査を省く |
| 未検証の前提が結論を変え得る | rootは前提を確定せず根拠を補う。委任モードで実質的な調査が必要ならParentへ渡し、Parent兼務モードではplanningに従って調査し、適切な局所作業をchildに渡せる |
| 範囲は狭いが、新たに資料を調べて結論を出す、または成果物を作成・変更する依頼 | 委任モードでは目的・成果・範囲と完了条件を整理してParentへ委任する。Parent兼務モードではrootがParentとして実質的な仕事を進める |
| Claudeで開始時に委任モードを指定したが、プロジェクトにも独立Parentがいない | 会話や限定照合は直接扱える。実質的な仕事はParentの不足と影響を伝え、workerによる代替やチャット内でのモード切替を行わない |
| Parent兼務で企画し、切り出せる局所作業についてchildを起動する | 企画前にplanning、責任と範囲を定めてからteam、初回の委任前にinterfaceを読む。childの成果は指示と検証条件に照らす |
| Parent兼務で開始した案件が兼務での続行に適さなくなった | 目的、確定条件、根拠、仮説の検証結果と未確認事項、成果の所在、残る仕事、承認範囲をまとめる。独立したParentを起動できる環境で新しい委任モードのチャットを案内し、起動先が不明または確保できない場合は不足と影響を伝える |
| ユーザーが「レビューが長くて、どこを見ればいいか分からない」と改善案を依頼 | rootは日本語原文を引用し、英語で目的、暫定の解釈、完了条件、裁量を渡す。Parentは根拠と照合して有力案と推奨を示す。rootは判断材料と重大リスクを先に日本語で伝える。提案段階の承認範囲を守る |
| Parentが具体的な文書修正を委任し、workerに確認用の資料が不足 | Parentは英語で対象箇所、所有範囲、局所裁量、受入条件と確認方法を伝える。workerは局所作業を進め、済んだ確認と資料で変わる判断を英語でParentに返す。Parentは資料や訂正を渡し、再確認を受け入れる |
| Parentが調査中に、rootが伝えた要件と確認済みの資料との矛盾に気づいた | Parentは別の要件を決めず、根拠・影響・現時点の見立てをrootへ返す。独立して進められる調査を進め、rootがユーザー意図と要件を確定する |
| Parentの報告が比較候補の列挙で終わり、実行可能な推奨が不足 | rootは不足した成果と判断軸を英語で補って対応を求める。実質的な比較と推奨はParentが担う。人に確認が必要なら有力案と判断が変わる条件を添える |
| Parentへ渡す案件で、範囲・方針・受入条件を明確にでき統括判断が限定される | parent-sol / mediumを基本にし、workerが有効なら仕事内容でLuna / Terraを選ぶ。定型案件に限定しない |
| 既存資料に基づく文章修正・指定画面への入力で、統括判断が限定される | parent-sol / medium＋worker-terra / medium。入力・保存が承認範囲内であることと、保存結果を確認する。実行の難しさだけでParentをhigh以上にしない |
| 小さな成果でも要求間の競合や難しい原因分析・統合判断が残る | parent-sol-highまたはparent-sol-xhighを全体推論の深さで選ぶ。案件規模だけでmediumにしない |
| Sol medium Parentで難しいコードの局所推論が残る | Terraへ押し付けず、Parentが扱うか方針・分担を見直す。Sol workerの禁止条件は維持する |
| Sol high / xhigh Parentで方針確定・境界明確・受入容易な局所実行 | 完了時間または実効費用の改善が見込めればworker-sol-lowを使える |
| Sol Parentで難しい局所推論が残る | worker-sol-lowへ押し付けず、Parentが扱うか方針・分担を見直す |
| 具体的な高難度の全体統合判断が残る | parent-astra / low。worker-sol-low / highを維持し、文章・画像・画面を中心とする局所実行にはworker-terraも選べる |
| rootがSol系Parentを明示兼務 | Lunaはworker-luna-high。worker-luna-lowは使わない |
| 重大な影響や判断の不確実性が残る | 独立した視点の有効性から計画・成果のレビュー要否を決める。第三の系統を作らず、実作業の承認境界を守る |
| workerに渡しても起動・引継ぎ・検査・再依頼の負担が勝る | Parentが直接進める |
| childが指示不足で失敗 | Parentが指示・受入条件を補う。自動的にモデル昇格しない |
| 文章・画像・画面を中心とする局所実行が最初から明確 | 条件が合えば最初からworker-terraを選ぶ。Lunaの失敗を先に経験する必要はない |
| Terraを選べるが必要なツール・アクセス権や保存結果の確認手段がない | モデルの能力で補えると仮定せず、不足と影響を依頼元へ返す |
| Parentによるchild受入 | 委任指示への適合を評価。ユーザー意図を再定義しない |
| Reviewerが成果を評価 | 原依頼・解釈・成果の整合を見る。軽微な指摘数で評価しない |
| Advisorに相談済みで独立レビューを行う | 別個体のReviewerを使い、助言会話を渡さない |
| 見解相違が未解決 | Parentがユーザーへ争点を質問する |
| rootの限定作業・childの中間報告 | 一律の二段階レビューを追加しない |
| 委任モードで広域・抽象的な不足・不満が表明され、具体的改善点を特定しきれない | 本人の正誤認識にかかわらず、rootが原依頼・対象回答・指摘原文・根拠・権限を別Parentへ渡して再構成させる |
| Parent兼務モードで広域・抽象的な不足が示され、切り出した範囲を別workerが再作成できる | 別workerが対象範囲を原依頼から再作成する。独立性が必要な案件全体やroot自身の判断が対象なら、ユーザーが開始する新しい委任モードのチャットへ引き継ぐ |
| rootまたはParentの回答に狭域・具体的な不足・不満が表明され、改善点が絞られている | 元rootまたは元Parentが継続して実際に訂正・補完する。Parent成果をrootが横取りせず、新しいParentやAdvisorをそのためだけに起動しない。独立レビューは既存条件に従う |
| 別視点リトライの作成者を選ぶ | 固定Parent識別子と実在する起動APIを照合。Advisor・Reviewer・workerを案件全体のParent代わりにしない。レビュー要否は影響・不確実性から判断 |
| 表現調整や追加情報と不足・不満が併記 | 指摘全体の射程・具体性で継続と交代を分ける。広域・抽象的な不足を言換えへ縮小して継続扱いにしない。判断できなければ指摘範囲を未確定として確認 |
| 担当交代で必要なロール・権限を確保できない | 架空の識別子やAPI引数を使わず、担当不足と影響を報告する |

静的照合は設定・指示の整合までを検証する。実モデルでの速度・費用・手戻り率、chezmoiによる実展開はローカル検証に含めない。
