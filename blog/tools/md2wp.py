#!/usr/bin/env python3
"""完成稿（Markdown）を WordPress のブロック形式に変換する。

本文の文字は変えず、体裁（見出し・段落・箇条書き）だけをブロックに置き換える。
冒頭の「タイトル：」「メタディスクリプション：」行は投稿のタイトル・抜粋に回す。
出力: <name>.json（title / excerpt / content）。変換後に本文テキストの一致を検証する。
"""
import html, json, re, sys
from pathlib import Path


def parse(md_text):
    lines = md_text.splitlines()
    meta, body = {}, []
    for ln in lines:
        m = re.match(r"^(タイトル|メタディスクリプション)：(.*)$", ln)
        if m and not body:
            meta[m.group(1)] = m.group(2)
        elif ln.strip() or body:
            body.append(ln)
    return meta["タイトル"], meta["メタディスクリプション"], body


def to_blocks(body):
    out, para, items = [], [], []

    def flush_para():
        if para:
            t = html.escape("".join(para), quote=False)
            out.append(f'<!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph -->')
            para.clear()

    def flush_list():
        if items:
            lis = "\n".join(
                f'<!-- wp:list-item -->\n<li>{html.escape(i, quote=False)}</li>\n<!-- /wp:list-item -->'
                for i in items)
            out.append(f'<!-- wp:list -->\n<ul class="wp-block-list">{lis}</ul>\n<!-- /wp:list -->')
            items.clear()

    for ln in body:
        h = re.match(r"^(#{2,3}) (.*)$", ln)
        li = re.match(r"^- (.*)$", ln)
        if h:
            flush_para(); flush_list()
            lv = len(h.group(1))
            attr = "" if lv == 2 else ' {"level":3}'
            t = html.escape(h.group(2), quote=False)
            out.append(f'<!-- wp:heading{attr} -->\n<h{lv} class="wp-block-heading">{t}</h{lv}>\n<!-- /wp:heading -->')
        elif li:
            flush_para(); items.append(li.group(1))
        elif not ln.strip():
            flush_para(); flush_list()
        else:
            flush_list(); para.append(ln)
    flush_para(); flush_list()
    return "\n\n".join(out)


def plain_from_md(body):
    return "".join(re.sub(r"^(#{2,3} |- )", "", ln) for ln in body if ln.strip())


def plain_from_blocks(content):
    t = re.sub(r"<!--.*?-->", "", content, flags=re.S)
    t = re.sub(r"<[^>]+>", "", t)
    return html.unescape(t.replace("\n", ""))


if __name__ == "__main__":
    for src in sys.argv[1:]:
        p = Path(src)
        title, excerpt, body = parse(p.read_text(encoding="utf-8"))
        content = to_blocks(body)
        assert plain_from_md(body) == plain_from_blocks(content), f"本文不一致: {p}"
        out = p.with_suffix(".wp.json")
        out.write_text(json.dumps({"title": title, "excerpt": excerpt, "content": content},
                                  ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"OK {out}  本文{len(plain_from_md(body))}字 一致を確認")
