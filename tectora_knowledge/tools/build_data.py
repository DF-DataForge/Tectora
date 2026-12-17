#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/knowledge_article_data.xml from the Markdown articles in
content/.

    pip install markdown
    python3 tectora_knowledge/tools/build_data.py

Every article is one ``content/NN_name.md`` file: a header between two
``---`` lines, then the text.

    ---
    id: article_crm                      (xml id, unique)
    title: CRM: van lead tot opportuniteit
    category: category_sales             (xml id from knowledge_category_data.xml)
    audience: audience_sales, audience_all
    summary: one line
    video: video/crm.mp4                 (file under static/, or a full link)
    video_state: recording               (none | script | recording | final)
    duration: 1:30
    script: docs/video_scripts/01_crm.md (the video's script, from the repo root)
    portal: 1                            (readable on the employee portal)
    ---

Images are written relative to the Markdown file (``../static/img/x.png``),
so the articles read on GitHub too; they become ``/tectora_knowledge/static/…``
in Odoo. The file order is the order of the articles.

The data file loads once (noupdate): an existing database keeps its articles
as they were edited in Odoo.
"""
import pathlib
import re
import sys
from xml.sax.saxutils import escape

import markdown

MODULE = pathlib.Path(__file__).resolve().parents[1]
REPO = MODULE.parent
CONTENT = MODULE / "content"
TARGET = MODULE / "data" / "knowledge_article_data.xml"

_STATIC = re.compile(r'(src|href)="\.\./static/')


def to_html(text):
    html = markdown.markdown(text, extensions=["tables", "sane_lists"], output_format="html")
    html = _STATIC.sub(r'\1="/tectora_knowledge/static/', html)
    html = html.replace("<table>", '<table class="table table-sm">')
    html = html.replace("<img ", '<img class="img-fluid" ')
    return html


def read_article(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        sys.exit("%s: no header" % path.name)
    meta = {}
    for line in match.group(1).splitlines():
        if line.strip():
            key, _sep, value = line.partition(":")
            meta[key.strip()] = value.strip()
    for key in ("id", "title", "category"):
        if not meta.get(key):
            sys.exit("%s: '%s' is missing" % (path.name, key))
    return meta, match.group(2)


def script_html(path):
    """A video script (docs/video_scripts): without its title, the links to
    other scripts as plain text."""
    text = (REPO / path).read_text(encoding="utf-8")
    text = re.sub(r"\A# .*\n", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    return to_html(text)


def cdata(html):
    return "<![CDATA[%s]]>" % html.replace("]]>", "]]&gt;")


def record(meta, body, sequence):
    fields = [
        '<field name="name">%s</field>' % escape(meta["title"]),
        '<field name="sequence">%d</field>' % sequence,
        '<field name="category_id" ref="%s"/>' % meta["category"],
    ]
    audience = [a.strip() for a in meta.get("audience", "").split(",") if a.strip()]
    if audience:
        fields.append(
            '<field name="audience_ids" eval="[Command.set([%s])]"/>'
            % ", ".join("ref('%s')" % a for a in audience)
        )
    if meta.get("summary"):
        fields.append('<field name="summary">%s</field>' % escape(meta["summary"]))
    video = meta.get("video")
    if video:
        if not video.startswith(("http://", "https://", "/")):
            if not (MODULE / "static" / video).exists():
                sys.exit("%s: video %s does not exist" % (meta["id"], video))
            video = "/tectora_knowledge/static/" + video
        fields.append('<field name="video_url">%s</field>' % escape(video))
    state = meta.get("video_state") or ("script" if meta.get("script") else "none")
    fields.append('<field name="video_state">%s</field>' % state)
    if meta.get("duration"):
        fields.append('<field name="video_duration">%s</field>' % escape(meta["duration"]))
    if meta.get("portal"):
        fields.append('<field name="portal_published" eval="True"/>')
    html = to_html(body)
    for image in re.findall(r'src="/tectora_knowledge/static/([^"]+)"', html):
        if not (MODULE / "static" / image).exists():
            sys.exit("%s: image %s does not exist" % (meta["id"], image))
    fields.append('<field name="body">%s</field>' % cdata(html))
    if meta.get("script"):
        fields.append(
            '<field name="video_script">%s</field>' % cdata(script_html(meta["script"]))
        )
    return '    <record id="%s" model="tectora.knowledge.article">\n        %s\n    </record>\n' % (
        meta["id"], "\n        ".join(fields),
    )


def main():
    records, seen = [], set()
    for sequence, path in enumerate(sorted(CONTENT.glob("*.md")), start=1):
        meta, body = read_article(path)
        if meta["id"] in seen:
            sys.exit("%s: id %s is used twice" % (path.name, meta["id"]))
        seen.add(meta["id"])
        records.append(record(meta, body, sequence * 10))
    TARGET.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!-- Generated by tools/build_data.py from content/*.md: edit those. -->\n"
        '<odoo noupdate="1">\n\n%s\n</odoo>\n' % "\n".join(records),
        encoding="utf-8",
    )
    print("%d articles -> %s" % (len(records), TARGET.relative_to(REPO)))


if __name__ == "__main__":
    main()
