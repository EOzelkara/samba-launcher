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
  <img src="docs/launcher.png" alt="Samba Launcher のメインウィンドウ" width="800">
</p>

Samba Launcher は SambaSMP の公式サイトのアカウントでログインし、対応する Minecraft をインストールしてそのままサーバーに接続します。ウィンドウは PyQt5 製で、浮遊する Minecraft の島から切り出したブロックのような形をしています。

## 主な機能

- **サーバー状態:** 稼働中（人数表示）、停止中、インターネット未接続を表示します。停止中はゲームを起動しません。
- **サーバーアドレス欄:** アドレスが変わったら `名前` または `名前:ポート` を入力します。ボタン一つで初期値に戻せます。
- **サイトのアカウント:** プレイヤー名はアカウントから取得します。パスワードはアカウントサーバーにだけ送られ、保存されません。
- **先にログイン、開いたらプレイ:** サーバー停止中でもログインできます。その後は緑の **HAZIR**（準備完了）ボタンが表示され、サーバーが稼働中ならゲームを起動します。「Hesap değiştir」でアカウントを切り替えられます。ログイン状態はランチャーを閉じると終了します。
- **接続監視:** 接続が切れた、シングルプレイが始まった、150 秒以内に参加しなかった場合はゲームを閉じ、ランチャーに戻って理由を表示します。
- **島ブロック型ウィンドウ:** 凹凸のある透過した縁、ブロックが集まって完成するロゴ、背景動画、オリジナルのループ音楽。
- **専用のゲームフォルダー:** `.sambasmp` を使うため、通常の Minecraft には影響しません。
- **単一ファイル:** `build.bat` が PyInstaller で `.exe` を作成します。

## インストール

Windows と Python 3 が必要です。Minecraft: Java Edition を所有している必要があります。

```bash
git clone https://github.com/EOzelkara/samba-launcher.git
cd samba-launcher
python -m pip install -r requirements.txt
```

## 使い方

ランチャーを起動し、サイトのアカウントのユーザー名とパスワードでログイン（**GİRİŞ YAP**）してから、**HAZIR** を押してゲームを開始します。

```bash
python samba_launcher.py
```

`.exe` を作るには `build.bat` を実行します。背景動画を含める場合はパスを指定するか、複数のクリップを順番に指定します。ピクセル化の切り替えで継ぎ目のないループにつなぎ、音声なし 960x544 で再エンコードします。元のファイルは変わりません。

```bash
build.bat "C:\path\to\backroundvideo.mp4"
build.bat "C:\path\a.mp4" "C:\path\b.mp4" "C:\path\c.mp4"
```

## プロジェクト構成

```text
samba_launcher.py
sunucu.py
hesap.py
oyun.py
ayar.py
tema.py
video.py
video_hazirla.py
SambaLauncher.spec
build.bat
requirements.txt
samba.png
samba.ico
muzik.wav
yazi/
docs/
```

## 既知の制限

- アカウントの確認はランチャー内だけです。サーバーを保護するものではありません。ゲーム内の `/login` のパスワードは別です。
- Microsoft ログインや所有確認はありません。オフライン名で起動するため、オフラインモードのサーバーでのみ動作します。
- 接続監視はプレイヤーの PC 上で動くもので、セキュリティ対策ではありません。
- アドレス欄に IPv6 アドレスは入力できません。
- `.exe` は署名されていないため、Windows SmartScreen が警告することがあります。
- Windows 専用です。画面表示はトルコ語です。

## クレジット

制作: Efe。コード、デザイン、音楽、ドキュメントの作成に AI ツールを使用しました。音楽はこのランチャーのためにコードで作曲したものです。フォント: [Jersey 15](yazi/OFL-Jersey15.txt)、[Hanken Grotesk](yazi/OFL-HankenGrotesk.txt)（SIL OFL）。ブロックの模様はコードで描いており、Mojang のテクスチャは使っていません。Mojang および Microsoft とは無関係です。

## ライセンス

[MIT ライセンス](LICENSE)で公開しています。

---

<sub>この翻訳は機械翻訳です。</sub>
