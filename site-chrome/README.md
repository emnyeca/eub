# EUB site chrome

EUBのプロダクトページとWebAppに共通で置く、emnyeca.comのナビゲーションバー、フッター、Patreonの案内の正本。

`sync.py` に部品のHTMLとCSSがあり、隣にある各プロダクトのリポジトリへ静的にコピーする。
プロダクトのページは、印のコメントで囲んだ場所に部品を受け取る。各リポジトリは受け取った結果をそのままコミットするので、
ローカルのプレビューや配布物はemnyeca.comに依存しない。

```text
<!--emn:bar product=seno mode=app--><!--/emn:bar-->
<!--emn:foot product=seno extra="Licenses|vendor/LICENSE-MPL"--><!--/emn:foot-->
<!--emn:support--><!--/emn:support-->
```

* `mode=app` はWebApp（SENOのルーム、EUB Changes、エミュレーター）。セッションや作業を切らないよう、バーのリンクを別タブで開く。
  プロダクトページは同じタブで移動する。
* 部品を変えたら `python sync.py` を実行し、変更された各リポジトリでそれぞれのビルドと公開手順を通す。
  `python sync.py --check` は古いコピーがあれば失敗する。
* 配色はemnyeca.comのメインサイト（`emnyeca-site/src/styles/global.css` の `:root`）に合わせる。
  EUBメニューの順と色は `PRODUCTS` にある。
