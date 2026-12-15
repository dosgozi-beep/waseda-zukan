# 建物の写真の差し替え方

届いた写真は、Googleフォーム「早稲田キャンパス 今の写真を送る」の回答（Googleドライブのフォルダ）に入ります。

1. 回答を開き、確認の3つすべてにチェックがあり、人の顔がはっきり写っていない写真を選ぶ
2. 横1000px程度の WebP にして `img/ph/<場所のid>.webp` に置く
   - 場所のid：ono / okumahall / aizu / history / okumazo / sugihara / enpaku / library
3. 音声ツアーは「早稲田ツアーポケット」（リポジトリ waseda-tour-pocket）に移りました。写真の差し替えは、そちらの `index.html` の `PH` の該当行を書きかえる
   - `by`：掲載名（フォームの「掲載するときのお名前」）
   - `year`：撮った年
   - `lic`：「投稿写真」など。`link` と `licUrl` は空にし、`old` は消す
4. 画像のキャッシュを避けるため、`src` に `?v=2` を付ける
