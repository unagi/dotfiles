# Python設計方針

- 最終確認日: 2026-12-21
- 前提バージョン: プロジェクト定義値（`pyproject.toml` / `.python-version`）を最優先。未定義の新規は **Python 3.14+（bugfix サポート中、最低でも 3.12 以上）** を前提とし、EOL 版（3.10 以下）向けの互換記法を書かない。

## データ構造と型安全
- 型ヒントを必須とし、mypy / pyright で検証可能なコードにする（組み込みジェネリクスや `T | None` 等のモダン記法は Ruff `UP` の自動修正で統一する）。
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
- **Ruff の利用を義務化する**。変更後は必ず `ruff check --fix` → `ruff format` の順に実行して自動修正・整形する（`--preview` は使わず、`--unsafe-fixes` も無断適用せず必要な場合のみ差分確認の上で使う）。
- プロジェクトに Ruff が未導入、または別フォーマッタ・リンタ（Black / Flake8 / isort 等）が使われている場合は、無断で導入・置換したり黙って旧ツールへ合わせたりせず、**技術負債の解消（Ruff 導入・統一）をしてから着手するか、対象リポジトリの例外として現行維持するか**をユーザーと協議する。
- 新規プロジェクトや Ruff 導入・設定見直しが承認された環境では、`pyright` / `mypy` の厳格チェックに加え、Ruff（stable のみ）で以下を推奨セットとして機械的に検証・自動修正する：
  - `select`（Autofix 主力）: `E4`, `E7`, `E9`, `F`, `I`, `UP`, `C4`, `SIM`, `PIE`, `RET`, `RUF`, `FURB`, `PYI019`
  - `select`（設計・バグ・品質ガード）: `B`, `BLE`, `DTZ`, `PTH`, `S`, `ANN`, `G`, `N`, `PGH`, `PL`（厳しすぎる場合は `PLC`, `PLE`, `PLW`, `PLR0402` へ調整）
  - `ignore`（競合回避）: `E711`, `E712`（SQLAlchemy / pandas 等の演算子オーバーロード競合回避）。また `ruff format` と競合する `E501`, `W`, `COM`, `Q`, `ISC001` や、`TID252` は有効化しない。
  - 任意（Google 準拠 Docstring 運用時）: `D` + `pydocstyle.convention = "google"`（`D206`, `D300` は除外）。テスト配下は `S101`, `ANN`, `PLR2004` 等を `per-file-ignores` で除外する。
- テスト・lint は `uv run` で実行し、`uv.lock` があるプロジェクトでは暗黙の依存解決・ロック更新を防ぐため `--locked` を付ける（例: `uv run --locked pytest`、`uv run --locked ruff check --fix`、`uv run --locked ruff format`）。
