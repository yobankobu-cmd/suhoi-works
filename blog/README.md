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
