# 将棋ウォーズ統計の自動更新（GitHub Actions版）

将棋ウォーズの公開プロフィール9人分を実ブラウザ（Playwright）で読み取り、
スプレッドシート「将棋ウォーズ」の `shogi` シート（A2:F46）に書き戻します。
GASのWebアプリ表示はそのまま使えます。

## セットアップ

1. GitHubにリポジトリを作り、このフォルダの中身をpushする
2. Google Cloudでサービスアカウントを作り、鍵JSONをダウンロードする
   - Google Sheets APIを有効化しておく
3. スプレッドシート「将棋ウォーズ」を、サービスアカウントのメールアドレスに
   編集者として共有する
4. GitHubリポジトリの Settings → Secrets and variables → Actions に
   `GOOGLE_SERVICE_ACCOUNT_JSON` として鍵JSONの中身を登録する
5. Actionsタブから `update-shogi-stats` を手動実行して動作確認する

以降は毎日06:00 JSTに自動実行されます。

## 注意

- 既存GASの定期実行（時系列シートへの追記など）が `shogi` シートを
  上書きする場合は、GAS側のトリガーを止めるか、実行時刻をずらしてください。
- ページの表示形式が変わると読み取りに失敗します。その場合は
  `update_shogi.py` の正規表現を直してください。
