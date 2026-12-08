## Codex固有のCLI・Web参照手順

### ファイル操作の高速化
- テキスト検索は `rg`（なければ `grep -R`）、ファイル探索は `fdfind`（なければ `find`）、閲覧は `batcat`（なければ `cat`）を使う。
- 差分確認は `git status -sb` の後に `git diff` を使う。`delta` がなければ通常のdiffを使う。
- 絞り込みに迷ったら `fzf` を組み合わせる（例: `rg ... | fzf`、`fdfind ... | fzf`）。

### Web参照
- Webページを読む必要がある場合は `lynx -dump` を優先し、利用できなければ `w3m -dump` を使う。`curl` と `wget` は最終手段とする。
- 同じURLの取得は原則1回にし、取得した出力を再利用する。

### GitHub CLI
- `gh pr create` の本文は改行保持のため `--body-file` または `-F` を使い、エスケープした改行を `--body` に渡さない。
