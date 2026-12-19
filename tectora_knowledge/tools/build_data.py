#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/knowledge_article_data.xml from the Markdown articles in
content/: articles of Odoo's Knowledge app (``knowledge.article``).

    pip install markdown
    python3 tectora_knowledge/tools/build_data.py

The tree: one root article (workspace), an article per category under it and
the articles of content/ under their category.

Every article is one ``content/NN_name.md`` file: a header between two
``---`` lines, then the text.

    ---
    id: article_crm                      (xml id, unique)
    title: CRM: van lead tot opportuniteit
    category: category_sales             (a key of CATEGORIES below)
    audience: audience_sales, audience_all   (keys of AUDIENCES below)
    summary: one line
    video: video/crm.mp4                 (file under static/, or a full link)
    video_state: recording               (none | script | recording | final)
    duration: 1:30
    script: docs/video_scripts/01_crm.md (the video's script, from the repo root)
    locked: 1                            (locked against edits by accident)
    ---

Images are written relative to the Markdown file (``../static/img/x.png``),
so the articles read on GitHub too; they become ``/tectora_knowledge/static/…``
in Odoo. The file order is the order of the articles. ``{{video_table}}`` in
a text becomes the table of all videos with their status.

Only fields the Knowledge app has had for years are written (name, body,
icon, sequence, parent_id, internal_permission, is_locked), and the body is
plain HTML that survives Odoo's sanitizer.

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


ROOT = "article_root"
ROOT_BODY = """
<p>De handleidingen, werkwijzen en instructievideo's van het Tectora-platform.</p>
<ul>
%s
</ul>
<p>Nieuw op het platform? Begin bij <strong>Go-live</strong> en
<strong>Werkwijze</strong>, lees daarna de artikels van je eigen rol. Bovenaan
elk artikel staat voor wie het bedoeld is.</p>
"""

# key: (title, icon, what is in it)
CATEGORIES = {
    "category_golive": ("Go-live", "🚀", "het plan naar de go-live, eerste stappen en de instructievideo's"),
    "category_workflow": ("Werkwijze", "🔄", "de operationele workflow van aanvraag tot factuur"),
    "category_sales": ("Verkoop", "🤝", "CRM, afspraken en offertes"),
    "category_roof": ("Dakmeting en calculatie", "📐", "opmeten, producten toewijzen, van meting naar offerte, stuklijst"),
    "category_project": ("Project en planning", "📅", "projectdashboard, taken en planning"),
    "category_material": ("Materiaal en inkoop", "📦", "materiaallijst, bestellen en leveren"),
    "category_site": ("Werf en portaal", "👷", "het medewerkersportaal, uren en uitvoeringsverslag"),
    "category_admin": ("Beheer", "⚙️", "instellingen, import, facturatie en deze kennisbank"),
}

AUDIENCES = {
    "audience_all": "Iedereen",
    "audience_sales": "Verkoop",
    "audience_calc": "Calculatie",
    "audience_pm": "Projectleiding",
    "audience_planning": "Planning",
    "audience_purchase": "Aankoop en magazijn",
    "audience_roofer": "Dakwerkers",
    "audience_admin": "Administratie",
    "audience_keyuser": "Key users en beheer",
}

VIDEO_STATES = {
    "script": "Script klaar, nog op te nemen",
    "recording": "Schermopname zonder stem",
    "final": "Definitieve video",
}


def video_state(meta):
    return meta.get("video_state") or ("script" if meta.get("script") else "none")


def video_html(meta):
    """The video on top of the article: a player for a file of the module, a
    link for anything else (the editor embeds YouTube and Vimeo itself)."""
    video = meta.get("video")
    if not video:
        return ""
    note = VIDEO_STATES[video_state(meta)]
    if meta.get("duration"):
        note += ", " + meta["duration"]
    if video.startswith(("http://", "https://")):
        return '<h2>Instructievideo</h2>\n<p><a href="%s">Bekijk de video</a> (%s)</p>\n' % (
            escape(video), escape(note))
    if not (MODULE / "static" / video).exists():
        sys.exit("%s: video %s does not exist" % (meta["id"], video))
    url = "/tectora_knowledge/static/" + video
    return (
        '<h2>Instructievideo</h2>\n'
        '<p><video controls="controls" preload="metadata" style="max-width:100%%" src="%s"></video></p>\n'
        '<p><a href="%s">Open de video in een nieuw venster</a> (%s)</p>\n' % (url, url, escape(note))
    )


def video_table(articles):
    rows = [
        "<tr><td>%s</td><td>%s</td><td>%s</td></tr>"
        % (escape(meta["title"]), escape(meta.get("duration", "")), VIDEO_STATES[video_state(meta)])
        for meta, _body in articles if video_state(meta) != "none"
    ]
    return (
        '<table class="table table-sm"><thead><tr><th>Artikel</th><th>Duur</th>'
        "<th>Status</th></tr></thead><tbody>\n%s\n</tbody></table>" % "\n".join(rows)
    )


def article_html(meta, body, articles):
    parts = []
    if meta.get("summary"):
        parts.append("<p><em>%s</em></p>" % escape(meta["summary"]))
    audience = [a.strip() for a in meta.get("audience", "").split(",") if a.strip()]
    for key in audience:
        if key not in AUDIENCES:
            sys.exit("%s: unknown audience %s" % (meta["id"], key))
    if audience:
        parts.append("<p><strong>Voor wie:</strong> %s</p>" % escape(", ".join(AUDIENCES[a] for a in audience)))
    parts.append(video_html(meta))
    html = to_html(body)
    if "{{video_table}}" in html:
        html = html.replace("<p>{{video_table}}</p>", video_table(articles))
    for image in re.findall(r'src="/tectora_knowledge/static/([^"]+)"', html):
        if not (MODULE / "static" / image).exists():
            sys.exit("%s: image %s does not exist" % (meta["id"], image))
    parts.append(html)
    if meta.get("script"):
        script = script_html(meta["script"])
        script = re.sub(r"<(/?)h3", r"<\1h4", script)
        script = re.sub(r"<(/?)h2", r"<\1h3", script)
        parts.append("<hr>\n<h2>Videoscript</h2>\n" + script)
    return "\n".join(part for part in parts if part)


def record(xmlid, name, body, sequence, parent=None, icon=None, locked=False):
    fields = [
        '<field name="name">%s</field>' % escape(name),
        '<field name="sequence">%d</field>' % sequence,
    ]
    if icon:
        fields.append('<field name="icon">%s</field>' % icon)
    if parent:
        fields.append('<field name="parent_id" ref="%s"/>' % parent)
    else:
        # A root article of the workspace: every internal user reads and writes.
        fields.append('<field name="internal_permission">write</field>')
    if locked:
        fields.append('<field name="is_locked" eval="True"/>')
    fields.append('<field name="body">%s</field>' % cdata(body))
    return '    <record id="%s" model="knowledge.article">\n        %s\n    </record>\n' % (
        xmlid, "\n        ".join(fields),
    )


def main():
    articles, seen = [], set()
    for path in sorted(CONTENT.glob("*.md")):
        meta, body = read_article(path)
        if meta["id"] in seen or meta["id"] == ROOT or meta["id"] in CATEGORIES:
            sys.exit("%s: id %s is used twice" % (path.name, meta["id"]))
        if meta["category"] not in CATEGORIES:
            sys.exit("%s: unknown category %s" % (path.name, meta["category"]))
        seen.add(meta["id"])
        articles.append((meta, body))

    records = [record(
        ROOT, "Tectora Kennisplatform",
        ROOT_BODY % "\n".join(
            "<li><strong>%s</strong>: %s</li>" % (escape(title), escape(about))
            for title, _icon, about in CATEGORIES.values()
        ),
        10, icon="📘",
    )]
    for number, (key, (title, icon, about)) in enumerate(CATEGORIES.items(), start=1):
        children = [meta["title"] for meta, _body in articles if meta["category"] == key]
        if not children:
            sys.exit("category %s has no article" % key)
        body = "<p>%s.</p>\n<ul>\n%s\n</ul>" % (
            escape(about[0].upper() + about[1:]),
            "\n".join("<li>%s</li>" % escape(child) for child in children),
        )
        records.append(record(key, title, body, number * 10, parent=ROOT, icon=icon))
    for number, (meta, body) in enumerate(articles, start=1):
        records.append(record(
            meta["id"], meta["title"], article_html(meta, body, articles), number * 10,
            parent=meta["category"], locked=bool(meta.get("locked")),
        ))
    TARGET.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!-- Generated by tools/build_data.py from content/*.md: edit those. -->\n"
        '<odoo noupdate="1">\n\n%s\n</odoo>\n' % "\n".join(records),
        encoding="utf-8",
    )
    print("%d articles -> %s" % (len(records), TARGET.relative_to(REPO)))


if __name__ == "__main__":
    main()
