#!/usr/bin/env python3
"""ポートフォリオ（index.html）の制作サンプル3本をブログに投稿する。

- 本文：各サンプル（iframe srcdoc）の <body> の中身をそのまま使う
- 画像：data URI の画像をメディアライブラリにアップロードし、img の src だけを差し替える
- タイトル：サンプル本文の h1 見出し（タグを除いた文字列）
- カテゴリー：制作サンプル（なければ作成）
使い方: post_samples.py [draft|publish]
投稿後、公開ページの本文テキストがサンプル本文と一致するかを確認する。
"""
import base64, hashlib, html, json, re, sys, urllib.request
from pathlib import Path
from post_wp import API, TOKEN, call, plain

ROOT = Path(__file__).resolve().parents[2]
MAP = Path(__file__).resolve().parents[1] / "samples" / "media_map.json"
DATES = {"sample1": "2026-11-30T12:00:00", "sample2": "2026-11-30T11:00:00", "sample3": "2026-11-30T10:00:00"}
CAT = "制作サンプル"


def samples():
    s = (ROOT / "index.html").read_text(encoding="utf-8")
    for m in re.finditer(r'<section class="article-block" id="(sample\d)" aria-label="[^"]*">.*?srcdoc="(.*?)"></iframe>', s, re.S):
        doc = html.unescape(m.group(2))
        body = re.search(r"<body[^>]*>(.*)</body>", doc, re.S).group(1).strip()
        title = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S).group(1)).strip()
        yield m.group(1), title, body


def upload(data_uri, name, media_map):
    key = hashlib.sha256(data_uri.encode()).hexdigest()[:16]
    if key not in media_map:
        mime, b64 = re.match(r"data:([^;]+);base64,(.*)", data_uri, re.S).groups()
        req = urllib.request.Request(API + "/media", method="POST", data=base64.b64decode(b64), headers={
            "Authorization": f"Bearer {TOKEN}", "Content-Type": mime,
            "Content-Disposition": f'attachment; filename="{name}-{key}.webp"'})
        with urllib.request.urlopen(req, timeout=120) as r:
            media_map[key] = json.load(r)["source_url"]
        MAP.parent.mkdir(exist_ok=True)
        MAP.write_text(json.dumps(media_map, indent=1), encoding="utf-8")
    return media_map[key]


def main(status="draft"):
    media_map = json.loads(MAP.read_text()) if MAP.exists() else {}
    cats = call("GET", "/categories?per_page=100&_fields=id,name")
    cat = next((c["id"] for c in cats if html.unescape(c["name"]) == CAT), None) or call("POST", "/categories", {"name": CAT})["id"]
    for sid, title, body in samples():
        content = re.sub(r'src="(data:image/[^"]+)"', lambda m: f'src="{upload(m.group(1), sid, media_map)}"', body)
        content = f"<!-- wp:html -->\n{content}\n<!-- /wp:html -->"
        q = urllib.parse.quote(title[:20])
        ex = [p for p in call("GET", f"/posts?status=draft,publish&search={q}&_fields=id,title")
              if html.unescape(p["title"]["rendered"]) == title]
        post = call("POST", f"/posts/{ex[0]['id']}" if ex else "/posts",
                    {"title": title, "content": content, "categories": [cat], "status": status, "date": DATES[sid]})
        print(json.dumps({"sample": sid, "id": post["id"], "status": post["status"], "date": post["date"],
                          "categories": post["categories"], "link": post["link"],
                          "本文一致": plain(post["content"]["rendered"]) == plain(body)}, ensure_ascii=False))


if __name__ == "__main__":
    import urllib.parse
    main(*sys.argv[1:])
