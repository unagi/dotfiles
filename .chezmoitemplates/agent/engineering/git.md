## 手元作業ツリーでの Git 操作承認ゲート
- 明示依頼がなければ実装変更と検証までとし、読み取り専用（`status` / `diff` / `log` / `show` / `grep` 等）以外のGit状態変更操作（`add` / `commit` / `checkout` / `switch` / `reset` / `restore` / `stash` / `clean` / `rebase` / `merge` / `push` 等）およびPR・コメントは事前承認を得る。製品・プロジェクト固有の明示例外がある場合はその範囲だけ適用する。
