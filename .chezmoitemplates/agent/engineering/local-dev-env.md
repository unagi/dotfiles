# ローカル開発環境・ツール実行

- 最終確認日: 2026-12-21
- ツール前提:
  - devcontainer CLI 0.82.0
  - mise 2026.10.12
  - uv 0.13.5
  - SDKMAN!（Java）

## 実行環境の優先順位
1. プロジェクトに devcontainer 設定（`.devcontainer/devcontainer.json` または `devcontainer.json`）がある場合は、devcontainer を最優先で使用する。
2. JavaScript/TypeScript は mise 管理を優先する（`mise exec -- ...`、ローカル導入済み CLI は `mise exec -- npx --no-install <cmd>`）。
3. Python は uv 管理を優先する（`uv run ...`、activate 不要。`uv.lock` があるプロジェクトでは暗黙の依存解決・ロック更新を防ぐため `--locked` を付ける）。
4. Java は SDKMAN! 管理を優先する（`sdk env` / `sdk use java <version>`）。
5. 上記よりもプロジェクト固有ルール（README / Makefile / CI 設定）を優先する。

## 実行例
```bash
# JS/TS
mise exec -- npm test
mise exec -- npx --no-install eslint --fix .
mise exec -- npx --no-install prettier --write .

# Python
uv run --locked ruff check --fix
uv run --locked ruff format
uv run --locked pytest
```

## 依存・ツール変更の承認境界と実行前チェック
- 依存パッケージやツール・ロック状態の追加・更新・削除・入替（`uv` / `npm` / `pnpm` / `yarn` / `mise` 等のパッケージ・ランタイム変更、`pyproject.toml`・`package.json`・`mise.toml` 等の定義やロックファイルの編集、`uv run --with` / `uvx` / `pnpm dlx` や未導入パッケージを取得する `npx` 等の一時実行）は、明示依頼がない限り無断で行わず、対象・理由・影響を示して事前承認を得る。
- 今の判断・実行に必要な最小限の確認で進める。既存手順・プロジェクト定義と有効な確認結果を再利用し、可能な限り CI と同じ標準コマンドを使う。
- ビルド・デプロイ等で繰り返す確認は、対象プロジェクトで保守する標準コマンド・ジョブへ組み込み、高速に自動実行できる形を優先する。必要な仕組みが不足している場合は、承認範囲内で実装し、範囲外なら対象・変更を依頼元へ返す。
