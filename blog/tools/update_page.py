#!/usr/bin/env python3
"""固定ページの本文を差し替える（例：pages/request_page.wp.json → ページID 12）。

差し替え前に現在の本文を pages/backup_<id>_<日時>.html に保存し、
差し替え後にフォームURLがページに入ったかを確認する。
使い方: update_page.py pages/request_page.wp.json
"""
import json, sys, time
from pathlib import Path
from post_wp import call

src = json.load(open(sys.argv[1], encoding="utf-8"))
pid = src["page_id"]
cur = call("GET", f"/pages/{pid}?_fields=id,title,content")
bk = Path(sys.argv[1]).parent / f"backup_{pid}_{time.strftime('%Y%m%d%H%M%S')}.html"
bk.write_text(cur["content"]["rendered"], encoding="utf-8")
res = call("POST", f"/pages/{pid}", {"content": src["content"]})
print(json.dumps({"id": res["id"], "link": res["link"], "backup": str(bk),
                  "フォームURL反映": src["form_url"] in res["content"]["rendered"]}, ensure_ascii=False))
