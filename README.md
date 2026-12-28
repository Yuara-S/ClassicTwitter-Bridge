# ClassicTwitter-Bridge

古いiPhone(iPhone 4/4s など、古いTwitterクライアントが入っている端末)から、今のX(旧Twitter)やBlueskyのタイムラインを見られるようにする中継プロキシです。

## これは何をしているのか

古いTwitterアプリは、今のX/Twitterのサーバーとはもう通信できません(昔のAPIがとっくに廃止されているため)。このツールは、Macを「中継地点」にして、

1. 古いiPhoneの通信を、MacのMitmproxy(プロキシソフト)経由に設定する(PACファイルで自動設定)
2. 古いTwitterアプリがAPIにリクエストを送ると、Macがそれを横取りする
3. 横取りしたリクエストの代わりに、Macが今のX / BlueskyのAPIに実際の最新データを取りに行く
4. 取ってきたデータを、古いアプリが理解できる昔のTwitter API形式に変換して返す

という仕組みで動いています。古いiPhone自体を改造(脱獄など)する必要はなく、Mac側のプロキシだけで完結します。

## 必要なもの

- Mac(mitmproxyが動く環境。Apple Silicon / Intelどちらでも可)
- Python 3(Macに標準で入っているものでOK)
- [mitmproxy](https://mitmproxy.org/)(`brew install mitmproxy` などで導入)
- 古いiPhoneと同じWi-Fiネットワーク(Macとルーターを挟んで同じLAN内にいること)
- 古いTwitterクライアントアプリ本体(例: Twitter 4.1.3 などのIPAファイル)。著作権保護のため本リポジトリでは配布していません。各自でご用意ください

## セットアップ

### 1. config.py を作る

`config.example.py` をコピーして `config.py` を作り、中身を自分の情報に書き換えてください。`config.py` は自分専用の設定ファイルで、Gitの管理対象外(`.gitignore`済み)になっています。

```bash
cp config.example.py config.py
```

`config.py` を開いて、使いたいモードに応じて書き換えます。

**Xモードの場合**

```python
MODE = "X"
X_AUTH_TOKEN = "ここに自分のauth_tokenを貼り付け"
X_CT0 = "ここに自分のct0を貼り付け"
```

`X_AUTH_TOKEN` と `X_CT0` の取得方法:

1. PCのブラウザ(Chrome推奨)で x.com にログインする
2. 開発者ツールを開く(Macなら `Option + Command + I`)
3. 「Application」タブ → 左側「Cookies」→ `https://x.com` を選択
4. 一覧から `auth_token` と `ct0` の値(Value列)をそれぞれコピーして `config.py` に貼り付け

⚠️ このトークンはあなたのXアカウントへのログイン情報そのものです。他人に教えると勝手にログインされてしまうので、絶対に公開・共有しないでください。

**Blueskyモードの場合**

```python
MODE = "BSKY"
BSKY_HANDLE = "自分のハンドル名(例: yourname.bsky.social)"
BSKY_APP_PASSWORD = "Blueskyで発行したアプリパスワード"
```

`BSKY_APP_PASSWORD` は、Blueskyの「設定 → プライバシーとセキュリティ → アプリパスワード」から発行できます。**普段ログインに使うパスワードそのものは絶対に入れないでください。**

### 2. 起動する

```bash
chmod +x boot.command
./boot.command
```

または Finderで `boot.command` をダブルクリックして起動してください。

初回だけ「開発元を確認できないため開けません」と出る場合は、Finderで `boot.command` を**右クリック(control+クリック) → 開く**を選ぶと起動できます。

起動すると、ターミナルにMacのIPアドレスとPAC用のURLが表示されます。このウィンドウは**起動中は閉じないでください**(閉じるとプロキシが止まります)。

### 3. iPhone側の設定

1. 起動時にターミナルへ表示されたMacのIPアドレスとポートを確認(例: `http://192.168.1.5:8081/proxy.pac`)
2. iPhoneの「設定」→「Wi-Fi」→ 接続中のネットワークの (i) マークをタップ
3. 一番下「HTTPプロキシ」→「自動」を選び、URLの欄に手順1のPAC URLを入力
4. iPhoneのSafariで `http://mitm.it` を開き、証明書をインストール(初回のみ・HTTPS通信に必要)
   - インストール後、「設定」→「一般」→「情報」→「証明書信頼設定」でもオンにする必要がある場合があります
5. 古いTwitterアプリを開いてタイムラインが表示されればOK

### うまくいかないとき

- **真っ白/読み込めない**: Mac側のターミナルでエラーが出ていないか確認。`config.py`のトークンが古くなっている(再ログインすると変わります)可能性があります。
- **iPhoneがネットに繋がらなくなった**: Wi-Fi設定のプロキシを「自動」から「オフ」に戻せば元通りです。
- **MacのIPアドレスが変わった**: ルーターの再起動やWi-Fi再接続でIPが変わることがあります。`boot.command`を再起動すれば新しいIPが表示されます。

## 動作確認(curl)

実機が手元にない場合、以下でも動作確認できます。

```bash
curl -k -x http://127.0.0.1:8081 "https://twitter.com/1/statuses/home_timeline.json"
```

`config.py` を正しく設定していればツイート一覧のJSONが返ります。未設定の場合は空配列 `[]` と警告ログが出ます。

## 注意事項(自己責任でお願いします)

- これは X / Bluesky の**非公式API**を利用しています。公式に提供されている手段ではないため、いつ仕様変更で動かなくなるかわかりません。
- X/Twitter・Blueskyそれぞれの利用規約の範囲内で、**自己責任で**使ってください。本プロジェクトの作者は、本ツールの利用によって生じたアカウントの制限・凍結やその他のトラブルについて一切の責任を負いません。
- `X_AUTH_TOKEN` / `X_CT0` / `BSKY_APP_PASSWORD` などの個人トークンは、あなたのアカウントに直接ログインできてしまう情報です。絶対に公開・共有・スクリーンショットへの写り込みに注意してください。
- 本プロジェクトのコードに含まれる `X_BEARER` は、多くのオープンソースTwitterツールで広く使われている公開済みの共通トークンであり、個人の秘密情報ではありません。
- 大量アクセスや短時間での連続アクセスは、アカウント制限の原因になる可能性があります。常識的な範囲でお使いください。

## ファイル構成

| ファイル | 説明 |
|---|---|
| `proxy.py` | mitmproxy用のメインスクリプト(リクエストの横取りと変換処理) |
| `config.example.py` | 設定ファイルのテンプレート(プレースホルダーのみ、個人情報なし) |
| `config.py` | 実際の設定ファイル(自分で作成するもの・Git管理対象外) |
| `boot.command` | ダブルクリックで起動できるランチャー(mitmproxyの起動とPAC配信を行う) |

## クレジット

Claude、Google AI、そして作者(Yuara_S)の共同制作です。

## 不具合・問い合わせ

何か問題があれば Bluesky ([@yuara-s2354.bsky.social](https://bsky.app/profile/yuara-s2354.bsky.social)) までご連絡ください。

## ライセンス

MIT License
