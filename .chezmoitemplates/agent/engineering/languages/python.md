# Python設計方針

- 最終確認日: 2026-12-21
- 前提バージョン: プロジェクト定義値（`pyproject.toml` / `.python-version`）を最優先。未定義の新規は **Python 3.14+（bugfix サポート中、最低でも 3.12 以上）** を前提とし、EOL 版（3.10 以下）向けの互換記法を書かない。

## データ構造と型安全
- 型ヒントを必須とし、mypy / pyright で検証可能なコードにする。組み込みジェネリクス（`list[T]` / `dict[K, V]`）と `T | None` を使い、旧 `typing.List` / `Dict` / `Optional` / `Union` 記法は書かない（対象プロジェクトが旧版固定の場合を除く）。
- 外部境界（API・JSON・設定・DB行・CLI入力）は Pydantic（導入済み時）等のスキーマ検証モデルで入口パースし、内部へ生 `dict` を持ち込まない。
- 内部ドメインや処理間のデータ受け渡しは `@dataclass(frozen=True, slots=True)` を基本とし、辞書互換が必要な境界のみ `TypedDict` を使う。
- 2値以上の意味ある返却・複合値に素の `tuple` や `dict` を使わず、名前付き構造体（`dataclass` / `NamedTuple`）を定義する。生 `dict` の許容はキーが動的なマッピング（集計・インデックス等）と外部ライブラリAPIの最外縁に限る。
- 固定の種別・状態・選択肢に生の `str` / `int` を使わず、`StrEnum` / `Enum` / `Literal` を使う。混同しやすいIDや単位等は `NewType` 等で型を分ける。
- `Any`・`dict[str, Any]` の安易な使用を原則禁止する（未知データは `object` で受けて境界で絞り込む）。`# type: ignore` や `cast` をやむを得ず使う場合は具体的なエラーコードと理由を明記する。

## 設計・イディオム
- DRY重視、共通処理は適切なモジュールに抽出し、クラス継承より合成を優先する。
- 開発共通ガイドの責務分離を Python では次の手段で実装する：HTML・メール・長文SQL等の外部ファイルは Jinja2（HTMLは autoescape 有効）や `importlib.resources` / `pathlib.Path` で読み込み、設定は起動時に `pydantic-settings` または frozen `dataclass` へ読み込んで依存注入する（`os.environ` の散発参照を避ける）。
- 例外を `except Exception: return None / {} / pass` 等で握りつぶさない。捕捉は具体的な例外型に限定し、フォールバックは最外層（CLI入口・ワーカー境界等）のみで行う。
- ミュータブルデフォルト引数（`def f(x=[])` 等）や、引数で受け取ったコレクションの暗黙なインプレース破壊を避ける。
- ファイルパスは `pathlib.Path`、日時は timezone-aware（`datetime.now(timezone.utc)` 等、naive 禁止）、ファイル・接続は `with`、ログ出力は `print()` ではなく `logging`（CLIの正規標準出力を除く）を使う。

## 品質
- Ruff/Black 準拠のフォーマットを維持する。新規プロジェクトや設定変更が承認された環境では、Ruff（`B`, `BLE`, `DTZ`, `PTH`, `S`, `SIM`, `ANN` 等）と pyright / mypy の厳格チェックで上記ルールを機械的に検証する。
- テスト・lint は `uv run` で実行し、`uv.lock` があるプロジェクトでは暗黙の依存解決・ロック更新を防ぐため `--locked` を付ける（例: `uv run --locked pytest`）。
