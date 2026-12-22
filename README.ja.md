<h1 align="center">Samba Launcher</h1>

<p align="center">SambaSMP サーバー専用の Minecraft ランチャー。</p>

<p align="center">
  <a href="README.md">🇺🇸 English</a> |
  <a href="README.tr.md">🇹🇷 Türkçe</a> |
  <a href="README.de.md">🇩🇪 Deutsch</a> |
  <a href="README.es.md">🇪🇸 Español</a> |
  <a href="README.ja.md">🇯🇵 日本語</a> |
  <a href="README.ar.md">🇸🇦 العربية</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-yellow?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.x">
  <img src="https://img.shields.io/badge/PyQt5-desktop-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PyQt5">
  <img src="https://img.shields.io/badge/Minecraft-1.21.11-blue?style=for-the-badge" alt="Minecraft 1.21.11">
  <img src="https://img.shields.io/badge/platform-Windows-purple?style=for-the-badge" alt="Platform: Windows">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=for-the-badge" alt="MIT License"></a>
</p>

<p align="center">
  <img src="docs/launcher.png" alt="Samba Launcher main window" width="800">
</p>

Samba Launcher は適切な Minecraft のバージョンをダウンロードして起動し、プレイヤーを SambaSMP サーバーへ直接接続します。画面は PyQt5 で作られています。

## 機能

- **ワンクリック起動：** Minecraft 1.21.11 をインストールしてサーバーに参加します。
- **専用フォルダー：** `.sambasmp` を使うため、通常の Minecraft には影響しません。
- **接続ガード：** 接続が切れたとき、シングルプレイのワールドが始まったとき、150 秒以内に参加しなかったときにゲームを閉じます。
- **独自の読み込み画面：** 元のファイルではなく、コピーしたバージョンのロゴを変更します。
- **動画背景：** 任意の動画を音声付きで再生します。
- **単一ファイル化：** `build.bat` が PyInstaller で `.exe` を作成します。

## インストール

Windows と Python 3 が必要です。Minecraft: Java Edition を所有している必要があります。

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## 使い方

ランチャーを起動し、プレイヤー名を入力して開始ボタンを押します。

```bash
python samba_launcher.py
```

動画背景を使うには、自分の `backroundvideo.mp4` をスクリプトの隣に置きます。サーバーアドレスは `samba_launcher.py` の先頭にある `SERVER_IP` で設定します。

## プロジェクト構成

```text
samba_launcher.py
build.bat
requirements.txt
samba.png
docs/
```

## 既知の制限

- **パスワード欄はまだ使われていません：** 確認も保存も送信もされません。本物のパスワードを入力しないでください。
- Microsoft サインインと所有確認はありません。オフライン名で起動するため、オフラインモードのサーバーでのみ動作します。
- BAN の確認はローカルファイルを読むだけで、セキュリティ対策ではありません。
- ゲームには常に 4 GB のメモリが割り当てられます。
- 画面はトルコ語です。

## クレジット

制作：Efe。プロジェクトとドキュメントの準備に AI ツールを使用しました。 Mojang および Microsoft とは関係ありません。

## ライセンス

[MIT ライセンス](LICENSE)で公開しています。

---

<sub>この翻訳は機械翻訳です。</sub>
