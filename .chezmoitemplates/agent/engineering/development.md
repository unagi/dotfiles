# 開発共通ガイド

- 最終確認日: 2026-12-10
- ツール前提:
  - devcontainer CLI 0.82.0
  - mise 2026.10.12
  - uv 0.13.5
  - SDKMAN!（Java）

## 優先順位
1. プロジェクトに devcontainer 設定（`.devcontainer/devcontainer.json` または `devcontainer.json`）がある場合は、devcontainer を最優先で使用する。
2. JavaScript/TypeScript は mise 管理を優先する（`mise exec -- ...`）。
3. Python は uv 管理を優先する（`uv run ...`、activate不要）。
4. Java は SDKMAN! 管理を優先する（`sdk env` / `sdk use java <version>`）。
5. 上記よりもプロジェクト固有ルール（README/Makefile/CI設定）を優先する。

## 実行例
```bash
# JS/TS
mise exec -- npm test

# Python
uv run --locked pytest  # uv.lock がある場合
```

## 実行前チェック
- 今の判断・実行に必要な最小限の確認で進める。既存手順・プロジェクト定義と有効な確認結果を再利用し、可能な限り CI と同じ標準コマンドを使う。単発の調査は目的に応じて確認範囲を絞る。
- ビルド・デプロイ等で繰り返す確認は、対象プロジェクトで保守する標準コマンド・ジョブへ組み込み、高速に自動実行できる形を優先する。必要な仕組みが不足している場合は、承認範囲内で実装し、範囲外なら対象・変更を依頼元へ返す。
- 必要なコマンドラインツールや依存パッケージが不足している場合は、一時取得実行（`uv run --with` / `uvx` / `pnpm dlx` / 未導入の `npx` 等）や無断追加・代替実装で進めず、導入の承認を求める。
