#!/usr/bin/env python3
"""変換済みの記事（*.wp.json）を WordPress.com REST API で投稿する。

認証: public-api.wordpress.com 宛ての Authorization: Bearer <アクセストークン>。
このクラウド環境ではトークンをネットワーク側で差し込むため、WP_TOKEN 未設定時はダミー値を送る。
使い方: post_wp.py <記事.wp.json> <カテゴリー名> [draft|publish]
同じタイトルの投稿が既にあれば新規作成せず、その投稿を更新する。
投稿後、公開ページの本文テキストが完成稿と一致するかを確認する。
"""
import html, json, os, re, sys, urllib.parse, urllib.request

SITE = "suhoiworks.wordpress.com"
API = f"https://public-api.wordpress.com/wp/v2/sites/{SITE}"
TOKEN = os.environ.get("WP_TOKEN", "injected-by-proxy")


def call(method, path, data=None):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(data).encode() if data else None,
                                 headers={"Authorization": f"Bearer {TOKEN}",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def plain(s):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    return re.sub(r"\s", "", html.unescape(re.sub(r"<[^>]+>", "", s)))


def main(src, cat_name, status="draft"):
    art = json.load(open(src, encoding="utf-8"))
    cats = call("GET", "/categories?per_page=100&_fields=id,name")
    cat_id = next(c["id"] for c in cats if html.unescape(c["name"]) == cat_name)
    q = urllib.parse.quote(art["title"][:20])
    existing = [p for p in call("GET", f"/posts?status=draft,publish,pending,private&search={q}&_fields=id,title")
                if html.unescape(p["title"]["rendered"]) == art["title"]]
    body = {"title": art["title"], "excerpt": art["excerpt"], "content": art["content"],
            "categories": [cat_id], "status": status}
    post = call("POST", f"/posts/{existing[0]['id']}" if existing else "/posts", body)
    ok = plain(post["content"]["rendered"]) == plain(art["content"])
    print(json.dumps({"id": post["id"], "status": post["status"], "link": post["link"],
                      "updated_existing": bool(existing), "本文一致": ok}, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:])
