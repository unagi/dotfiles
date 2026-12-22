# Java設計方針

- 最終確認日: 2026-12-21
- 前提バージョン: プロジェクト定義値（`pom.xml` / `build.gradle` / toolchain設定）を最優先。未定義の新規は **Java 25 LTS（現行 LTS、最低でも Java 21 LTS 以上）** を前提とし、Java 8/11 時代の冗長なボイラープレートや非推奨 API を避ける。

## データ構造と型安全
- `Map<String, Object>`・`Object[]`・raw 型（ジェネリクスなし `List` 等）の使い回しを禁止し、不変の `record`（旧版プロジェクトでは `final` クラスまたは既存方針の Lombok `@Value`）で構造化する（キーが動的なマップ・外部ライブラリ最外縁のみ例外）。
- 外部境界（API・JSON・設定・DB行）は Jackson + Bean Validation（`@Valid` 等）で入口パースし、未検証データを内部へ持ち込まない。
- 固定の種別・状態・分岐は `String` / `int` 定数ではなく `enum` や `sealed interface` + `record`（網羅的なパターンマッチ `switch`）で表現する。混同しやすいIDや金額は専用値オブジェクト・`BigDecimal`（`float`/`double` 禁止）で型を分ける。
- Null 安全（新規は JSpecify の `@NullMarked` / `@Nullable`、既存はプロジェクト標準のアノテーションで明示）を徹底する。`Optional` は戻り値に限定し、フィールドやメソッド引数に使わない。コレクションの戻り値は `null` ではなく空コレクション（`List.of()` 等）を返す。

## 設計・イディオム
- SOLID原則を遵守する。`interface` 定義時は共通ロジックを抽象クラスまたはデフォルトメソッドに抽出し、個別実装は差分のみを持たせる。Lombok は既存プロジェクトの方針に従う。
- 開発共通ガイドの責務分離を Java では次の手段で実装する：テキストブロック（`"""..."""`）での HTML・メール・長文SQL の直書きを避け、`resources/` 配下のテンプレート（Thymeleaf / Mustache 等、HTMLは autoescape 有効）や外部 `.sql` / ORM（JPA / jOOQ / MyBatis 等）へ分離する。設定は起動時に型付き設定クラス（`@ConfigurationProperties` 等）へバインドしてコンストラクタ注入する（`System.getenv` の散発参照・フィールド注入の乱用を避ける）。
- `catch (Exception e) {}` や `e.printStackTrace()` で例外を握りつぶさない。具体的な例外型で捕捉し、ロガー（SLF4J 等）でコンテキスト付き記録するか、原因例外（cause）を保持してドメイン例外へ変換する。
- リソース（Connection / Stream / Reader 等）は必ず `try-with-resources` で閉じる。日時は旧 `Date` / `Calendar` 禁止で `java.time`（`Instant` / `ZonedDateTime` / `OffsetDateTime`）、ファイルパスは `java.nio.file.Path`、ログ出力は `System.out.println` ではなくロガーを使う（CLI正規出力を除く）。

## 品質
- **Spotless による自動整形・import 整理を義務化する**。変更後は既存のビルドツール（Gradle `./gradlew spotlessApply` / Maven `./mvnw spotless:apply` 等）で必ずフォーマット・自動修正を実行する。
- プロジェクトに Spotless 等の自動フォーマッタが未導入、または Checkstyle のみ・旧フォーマッタ構成の場合は、無断で導入・置換したり手動整形で凌いだりせず、**技術負債の解消（Spotless 導入・統一）をしてから着手するか、対象リポジトリの例外として現行維持するか**をユーザーと協議する。
- 新規プロジェクトや設定見直しが承認された環境では、以下を推奨セットとして機械的に自動整形・静的検証する：
  - **Spotless（自動整形・import 整理）**: フォーマッタは標準 4 スペースの **`palantirJavaFormat`**（Google 2 スペース準拠を明示採用する場合のみ `googleJavaFormat`、4 スペース版なら `googleJavaFormat().aosp()`）を推奨し、`removeUnusedImports`・`forbidWildcardImports`・`forbidModuleImports`（Java 25）・`formatAnnotations`・`trimTrailingWhitespace`・`endWithNewline` を有効化する。
  - **コンパイル時静的解析**: `javac` の `-Xlint:all,-processing`（`rawtypes`, `unchecked`, `deprecation`, `removal`, `fallthrough`, `try` 等）に加え、**Error Prone**（`MissingOverride`, `MustBeClosedChecker`, `BigDecimalEquals`, `DefaultCharset`, `FutureReturnValueIgnored` 等。大規模修正時は `-XepPatchChecks` による差分確認つき自動パッチも活用可）と **NullAway**（JSpecify モード）を組み合わせる。
  - **競合回避**: Checkstyle や SpotBugs を併用する場合は、インデント・行長・空白・import 順などのフォーマット系ルールを Checkstyle 側から外し、Spotless と競合させない。
- テスト・検証は既存のビルドツール（Maven/Gradle）と CI に合わせたコマンドを優先する。
