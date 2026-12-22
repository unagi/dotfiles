# Node.js/TypeScript設計方針

- 最終確認日: 2026-12-21
- 前提バージョン: プロジェクト定義値（`mise.toml` / `.tool-versions` / `.node-version` / `package.json` の `engines` 等）を最優先。未定義の新規は **Node.js 26 LTS（Active LTS、最低でも 24 LTS 以上）** を前提とし、EOL 版（20 以下）前提の互換コード・ポリフィルを書かない。

## 言語選択・データ構造と型安全
- 新規の実装・スクリプトは原則 TypeScript（`strict: true` 前提）で書く。素の `.js` / `.mjs` の許容は、既存プロジェクトが JS のみの場合とツール設定ファイル（`eslint.config.js` 等）に限る。
- 外部境界（API・JSON・フォーム・環境変数・DB行・CLI入力）は Zod / Valibot 等のスキーマ検証（未導入時は型ガード関数）で入口パースする。検証なしの型アサーション（`JSON.parse(...) as T` 等）を禁止する。
- `Record<string, unknown>`・`object`・素のタプル返却を乱用せず、名前付き `type` / `interface` を定義する（キーが動的なマップ・外部ライブラリ最外縁のみ例外）。`interface` 定義時は共通化可能な処理を先に検討する。
- 固定の種別・状態は素の `string` や TS `enum` を避け、文字列リテラルユニオン・`as const`・判別可能ユニオン（`never` による網羅チェック）で表す。
- Node 24.12+ / 26 のネイティブ TS 実行（type stripping）と両立する **erasable syntax**（実行時 `namespace`・`enum`・parameter properties 禁止、`import type` 徹底）を標準とし、`tsconfig`（`erasableSyntaxOnly` / `verbatimModuleSyntax`）と lint 自動修正で強制する。
- `any`・`as unknown as T`・非nullアサーション `!`・無根拠な `@ts-ignore` / `@ts-expect-error` を原則禁止する（未知データは `unknown` で受けて境界で絞り込み、やむを得ない抑制のみ `@ts-expect-error` に理由を明記）。

## 設計・イディオム
- ES Modules（`"type": "module"`）を前提とし、CommonJS（`require` / `module.exports`）は既存 CJS プロジェクト等やむを得ない場合のみ採用する（Node 組み込みモジュールの `node:` プレフィックスは lint 自動修正で統一する）。
- 標準組み込み API（`fetch` / `URL` / `AbortSignal.timeout` / `structuredClone` / `import.meta.dirname` / `util.parseArgs` 等）を優先し、基本用途のためだけに `node-fetch` / `axios` / `querystring` / `url.parse` / `fileURLToPath(import.meta.url)` ハックを持ち込まない。
- 開発共通ガイドの責務分離を TS/Node では次の手段で実装する：HTML・メール・長文SQL等はテンプレートリテラル埋め込みを避けて外部ファイル＋テンプレートエンジン（または自動エスケープ付きテンプレート）で扱い、設定は起動時にスキーマ検証済みオブジェクトへ読み込んで依存注入する（`process.env` の散発参照を禁止）。
- `catch (e) {}` や `catch { return null }` で例外を握りつぶさない（`unknown` で受けて具体処理・境界ログ・再送出または Result 型で表現）。浮遊 Promise（`await` / `catch` 漏れ）を禁止する。
- 副作用を分離し、引数オブジェクト・配列の暗黙の破壊を避け `readonly` / 新規生成を優先する。ファイルI/Oは非同期API（`node:fs/promises`）、ログは本番コードでの `console.log` 乱用を避けて既存ロガーを使う（CLI正規出力を除く）。

## 品質
- **Lint Autofix と Formatter の実行を義務化する**。変更後は必ず Lint 自動修正 → 整形の順に実行する（ESLint + Prettier 環境では `eslint --fix` → `prettier --write`、Biome 採用環境では `biome check --write`。`--unsafe` 系の自動修正は無断適用せず差分確認の上で使う）。
- プロジェクトに Formatter / Linter が未導入、または旧設定（`.eslintrc`・TSLint・フォーマット競合設定等）が残っている場合は、無断で導入・置換したり放置したりせず、**技術負債の解消（ESLint Flat Config + Prettier または Biome 等の導入・統一）をしてから着手するか、対象リポジトリの例外として現行維持するか**をユーザーと協議する。
- 新規プロジェクトや設定見直しが承認された環境では、以下を推奨セットとして機械的に検証・自動修正する（標準は型情報付き lint の網羅性が最も高い **ESLint Flat Config + `typescript-eslint` + Prettier**、軽量オールインワン構成で合意時は **Biome** 等を選択）：
  - `tsconfig.json`: `strict: true`, `noUncheckedIndexedAccess: true`, `erasableSyntaxOnly: true`, `verbatimModuleSyntax: true`, `noImplicitOverride: true`
  - ESLint ベース（Flat Config・`parserOptions.projectService: true`）: `@eslint/js` `recommended` + `typescript-eslint` `strictTypeChecked` + `stylisticTypeChecked`
  - ESLint Autofix 強化・ガード追加: `@typescript-eslint/consistent-type-imports`, `@typescript-eslint/consistent-type-exports`, `@typescript-eslint/prefer-readonly`, `@typescript-eslint/switch-exhaustiveness-check`, `unicorn/prefer-node-protocol`（または `n/prefer-node-protocol`）, `prefer-const`, `no-var`, `object-shorthand`, `eqeqeq`, `no-console`（CLI 除く）
  - 競合回避: `eslint-config-prettier` を設定配列の**末尾**に置き、`@stylistic` 等のフォーマット系 ESLint ルールを有効化しない。テスト配下は `no-unsafe-*` 等を必要最小限で緩和する。
- テスト・lint・format は mise 経由で既存環境のまま実行する（例: `mise exec -- npm test`、ローカル導入済みCLIは `mise exec -- npx --no-install eslint --fix .` / `prettier --write .`）。`node_modules` やロックファイルを更新する `install` / `update` 等を無断実行しない。
