# 米国マクロ指標チャート

TradingView風に、米国マクロ指標6系列を1枚のチャートに重ねて表示する静的Webアプリです。GitHub Pagesで公開され、ブラウザ（スマホ含む）で開けます。

## 表示内容

- S&P 500（ローソク足）
- 米国10年債金利（赤）
- 米国政策金利（誘導目標上限、白）
- 原油（WTI先物、緑）
- CPI（前年同月比、黄）※季節調整済みCPI-U指数から計算
- 失業率（水色）

機能: 期間切替（1年/3年/5年/10年/全期間）、表示モード（連動表示=系列ごと自動スケール／指数化／実数値）、系列の表示/非表示、ズーム（ホイール/ピンチ/ボタン）・パン・リセット、全画面、十字カーソル＋交点マーカー、数値は上部固定情報バー、最新値カード。

## データと自動更新

- 取得元: Yahoo Finance（S&P 500・10年債・原油）、BLS（CPI・失業率）、NY連銀（政策金利）
- `scripts/fetch_data.py` が `data.json` を生成します（依存ライブラリなし、Python標準ライブラリのみ）
- GitHub Actions（`.github/workflows/update-data.yml`）が毎日08:20 JSTにデータを取得し、`data.json` を更新コミットします。手動実行も可能です（Actionsタブ → Update data → Run workflow）
- ローカルで更新する場合: `python3 scripts/fetch_data.py`

注意: CPI（前年同月比）は季節調整済み指数からの計算値で、BLS公表値（季節調整なし）とわずかに異なる場合があります。原油（WTI先物）は限月ロールで価格に段差が生じる場合があります。数値の正確さは保証しません。

## 構成

- `index.html` — アプリ本体（Canvas描画、外部ライブラリなし）
- `data.json` — 初期データ（Actionsが毎日更新）
- `scripts/fetch_data.py` — データ取得スクリプト
- `.github/workflows/update-data.yml` — 日次更新ワークフロー

## Museでの保守

このリポジトリをClaude Codeで開けば、コードを読んで修正・改善できます。表示確認はGitHub PagesのURLをブラウザで開いてください。
