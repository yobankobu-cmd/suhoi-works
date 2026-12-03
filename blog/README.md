# blog — ブログ「すほーい」の作業置き場

ブログ：https://suhoiworks.wordpress.com/ （WordPress.com 無料プラン、サイトID 259251951）

## ファイル
| ファイル | 内容 |
|---|---|
| article2_final.md | 記事2 完成稿（本文変更禁止）。カテゴリー「生成AI・AIツール活用」 |
| article3_final.md | 記事3 完成稿（本文変更禁止）。カテゴリー「薬学・医療」 |
| article*_final.wp.json | 完成稿をWordPressのブロック形式に変換したもの（title / excerpt / content） |
| blog_spec.md | ブログ仕様書 |
| design_proposal.md | デザインの現状確認と提案 |
| tools/md2wp.py | 完成稿 → ブロック形式の変換。本文テキストが完成稿と一致することを検証する |
| pages/request_page.wp.json | 固定ページ「お仕事のご依頼」の差し替え内容（Googleフォームへのボタンを追加） |
| tools/update_page.py | 固定ページの本文を差し替え（適用前の本文をバックアップ） |
| tools/post_samples.py | ポートフォリオ（index.html）の制作サンプル3本を投稿（画像はメディアライブラリへアップロード） |
| samples/media_map.json | アップロード済み画像の対応表（再実行時の重複アップロード防止） |
| tools/post_wp.py | WordPress.com REST API で投稿（同タイトルがあれば更新）。投稿後に本文一致を確認する |

## 変換のルール（体裁のみ）
- 「タイトル：」行 → 投稿タイトル、「メタディスクリプション：」行 → 抜粋
- `##` → 見出し2、`###` → 見出し3、`- ` → 箇条書き、それ以外 → 段落
- 文字は一字も変えない（md2wp.py が変換前後の本文テキスト一致を検証する）

## 投稿手段（メールリンクに頼らない方法）
WordPress.com の REST API（public-api.wordpress.com）を使う。読み取りは認証なしで可能（確認済み）。
投稿には OAuth2 のアクセストークン（Bearer）が必要（未認証の投稿は 401 で拒否されることを確認済み）。

### トークンの取り方（本人の操作。ブラウザでWordPress.comにログインした状態で行う）
1. https://developer.wordpress.com/apps/new/ でアプリを作る
   - Name：任意（例：suhoi-blog-post）／Website URL・Redirect URLs：`https://yobankobu-cmd.github.io/suhoi-works/`／Type：Web
2. 作成後に表示される「Client ID」（数字）を控える
3. 次のURLの `CLIENT_ID` を置き換えてブラウザで開き、「承認」を押す
   `https://public-api.wordpress.com/oauth2/authorize?client_id=CLIENT_ID&redirect_uri=https://yobankobu-cmd.github.io/suhoi-works/&response_type=token&blog=259251951`
4. 移動先のアドレスバーの `#access_token=` から `&` の手前までがトークン（有効期間は約2週間）
5. トークンはチャットに貼らず、Claude Code の安全な入力フォーム（ホスト public-api.wordpress.com / Bearer）に入れる

### 投稿
```bash
python3 tools/md2wp.py article2_final.md article3_final.md
python3 tools/post_wp.py article2_final.wp.json 生成AI・AIツール活用 publish
python3 tools/post_wp.py article3_final.wp.json 薬学・医療 publish
python3 tools/update_page.py pages/request_page.wp.json
```

## 投稿結果（2026-12-03）
下書きで投稿し、タイトル・抜粋・本文（raw）・カテゴリーが完成稿と一致することを確認してから公開した。

| 記事 | 投稿ID | カテゴリー | 公開URL（短縮） |
|---|---|---|---|
| 記事2 Claude・ChatGPT・Geminiは「役割分担」で使い分ける | 14 | 生成AI・AIツール活用 | https://suhoiworks.wordpress.com/?p=14 |
| 記事3 薬学生が解説｜市販薬の添付文書は… | 15 | 薬学・医療 | https://suhoiworks.wordpress.com/?p=15 |

### 変更（2026-12-03）
- 記事3（ID 15）の公開日時を 2026-12-01 12:00（日本時間）に変更。本文・タイトル・抜粋・カテゴリーは変更なし（変更前後で一致を確認）
- 一覧の表示順：記事2 → 記事1 → 記事3
- 記事3のURL内の日付が 2026/12/01 に変わった。旧URL（2026/12/03/…）と短縮URL（?p=15）は新URLへ転送される

## 制作サンプルの投稿（2026-12-03）
index.html 内の各サンプル（iframe srcdoc）の本文 HTML をそのまま「カスタムHTML」ブロックで投稿。
画像（data URI）13枚はメディアライブラリにアップロードし、img の src のみ差し替え。
下書きで「本文テキスト一致・保存HTMLが送信内容と一致（画像URL以外）・画像数一致・タグの欠落なし」を確認してから公開した。

| サンプル | 投稿ID | 公開日時 | カテゴリー | 短縮URL |
|---|---|---|---|---|
| サンプル1｜比較・解説記事 | 23 | 2026-11-30 12:00 | 制作サンプル | https://suhoiworks.wordpress.com/?p=23 |
| サンプル2｜インタビュー・事例記事 | 32 | 2026-11-30 11:00 | 制作サンプル | https://suhoiworks.wordpress.com/?p=32 |
| サンプル3｜LP・セールスライティング | 34 | 2026-11-30 10:00 | 制作サンプル | https://suhoiworks.wordpress.com/?p=34 |

## 記事2 最終稿への差し替え（2026-12-03・未完了）
- article2_final.md を改訂後の最終稿に更新し、article2_final.wp.json を再生成（本文2934字、変換前後の一致を確認）
- API での差し替えは未反映：書き込み要求が WordPress.com 側で止められている
  - wp/v2 の POST（下書き化・本文更新・空の更新とも）が「200・本文なし」で返り、何も変わらない
  - v1.1 の POST は「403 API calls to this endpoint have been disabled.」
  - 読み取りと /me（トークンの有効性）は正常
- 記事2は旧版のまま公開状態。公開日時・カテゴリーとも変更なし
- 手作業で差し替える場合：エディターの「コードエディター」に article2_final_paste.html の中身を貼り、抜粋欄にメタディスクリプションを入れる
