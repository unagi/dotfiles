# WSL2 セットアップ・Ubuntu 26.04 移行ガイド

本ドキュメントはリポジトリ保守・環境構築用のリファレンスです（`.chezmoiignore` によりホームディレクトリへは配布されません）。

## 方針：`wslu` 非依存の薄い自前構成

Ubuntu 24.04 から 26.04 への移行を見据え、`wslu`（`wslview` 等）の外部パッケージに依存せず、WSL2 標準の `wslpath` と Windows Interop（`/mnt/c/Windows/...`）を直接呼び出す最小限の POSIX `sh` ラッパーを `~/.local/bin/` へ配布します。

- **非 WSL 環境への無影響**：`.chezmoiignore` のテンプレート条件により、macOS やネイティブ Linux へは WSL 専用コマンドを配布しません（macOS 標準の `open` / `pbcopy` / `pbpaste` と衝突しません）。
- **シェル起動の無遅延**：`dot_zshrc` 読み込み時に Windows 側 `.exe` は一切実行せず、すべてオンデマンドで呼び出します。

## 配布される WSL 向けコマンド・関数

| コマンド / 関数 | 役割 | 補足 |
| --- | --- | --- |
| `wsl-open [TARGET ...]` | URL・ファイル・ディレクトリを Windows 側で開く | URL は `rundll32.exe url.dll,FileProtocolHandler`（`&` 等のクエリ文字破損を防止）、ローカルパスは `wslpath -w` + `explorer.exe`。引数省略時は `.` |
| `open [TARGET ...]` | macOS 互換の `open` | `wsl-open` へ委譲 |
| `xdg-open [TARGET ...]` | `xdg-open` 互換ラッパー | `wsl-open` へ委譲。`BROWSER` を参照しない CLI ツールからも Windows 側で開ける |
| `pbcopy` | macOS 互換クリップボードコピー | PowerShell の UTF-8 入力経由で `Set-Clipboard`（`clip.exe` の日本語文字化けを回避） |
| `pbpaste` | macOS 互換クリップボードペースト | PowerShell の UTF-8 出力経由で `Get-Clipboard -Raw` し、CRLF を LF へ正規化 |
| `wcd [WIN_PATH]`（Zsh 関数） | Windows パスへ `cd` | エクスプローラーからコピーしたパス（クォート付き可）を `wslpath -u` で変換。引数省略時は Windows `%USERPROFILE%` へ移動 |
| `BROWSER` 環境変数 | 既定ブラウザ指定 | WSL 環境の `dot_zshrc` で `$HOME/.local/bin/wsl-open` を自動設定（`gh auth login` 等の OAuth / `--web` で自動利用） |

## 推奨システム設定（chezmoi 管理外）

以下は OS / Windows 側の設定であり、chezmoi では直接上書きせず各環境で反映します。

### WSL 側：`/etc/wsl.conf`

```ini
[boot]
systemd=true

[interop]
enabled=true
appendWindowsPath=true

[automount]
enabled=true
options="metadata,umask=22,fmask=11"
```

変更後は Windows 側 PowerShell から `wsl --shutdown` で再起動して反映します。

### Windows 側：`%USERPROFILE%\.wslconfig`

```ini
[wsl2]
networkingMode=mirrored
dnsTunneling=true
autoProxy=true

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
```

- `networkingMode=mirrored` + `dnsTunneling=true`：Windows 側との `localhost` 共有・VPN 越しの DNS 解決が安定します。
- `autoMemoryReclaim=gradual` + `sparseVhd=true`：未使用メモリと仮想ディスク容量の自動解放を有効にします。

## Ubuntu 24.04 → 26.04 移行チェックリスト

新規に Ubuntu 26.04 ディストリビューションを立ち上げる際の手順例です。

1. **基本パッケージと Zsh の導入**
   ```sh
   sudo apt-get update && sudo apt-get install -y build-essential curl git zsh
   chsh -s "$(which zsh)"
   ```
2. **Homebrew（Linuxbrew）の導入と CLI 一括インストール**
   - [Homebrew インストール手順](https://docs.brew.sh/Installation) に従い導入後、`dot_zshrc` が `/home/linuxbrew/.linuxbrew/bin/brew shellenv` を自動初期化します。
   ```sh
   eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"
   brew bundle install --file=~/dotfiles/packages/Brewfile
   ```
3. **chezmoi の導入と dotfiles 適用**
   ```sh
   sh -c "$(curl -fsLS get.chezmoi.io)" -- -b ~/.local/bin
   ~/.local/bin/chezmoi init --apply --source ~/dotfiles
   ```
4. **動作確認（新しい Zsh セッションで実行）**
   ```sh
   echo "$BROWSER"
   printf '日本語テスト 🎉' | pbcopy && pbpaste && echo
   open .
   open 'https://example.com/?a=1&b=2'
   wcd
   ```
