# -*- coding: utf-8 -*-
import re

from markupsafe import Markup, escape

from odoo import api, fields, models

_YOUTUBE = re.compile(
    r"(?:youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})"
)
_VIMEO = re.compile(r"vimeo\.com/(?:video/)?(\d+)")
_FILE = re.compile(r"\.(mp4|webm|ogv)(\?.*)?$", re.I)


class TectoraKnowledgeCategory(models.Model):
    _name = "tectora.knowledge.category"
    _description = "Kennisplatform: categorie"
    _order = "sequence, id"

    name = fields.Char(string="Categorie", required=True)
    description = fields.Char(string="Omschrijving")
    sequence = fields.Integer(string="Volgorde", default=10)
    article_ids = fields.One2many("tectora.knowledge.article", "category_id", string="Artikels")


class TectoraKnowledgeAudience(models.Model):
    _name = "tectora.knowledge.audience"
    _description = "Kennisplatform: doelgroep"
    _order = "sequence, id"

    name = fields.Char(string="Doelgroep", required=True)
    sequence = fields.Integer(string="Volgorde", default=10)
    color = fields.Integer(string="Kleur")


class TectoraKnowledgeArticle(models.Model):
    """An article of the knowledge base: the text with its screenshots, the
    instruction video (a link, or a file under static/) and the video's
    script."""

    _name = "tectora.knowledge.article"
    _description = "Kennisplatform: artikel"
    _order = "category_sequence, sequence, id"

    name = fields.Char(string="Titel", required=True)
    active = fields.Boolean(default=True)
    sequence = fields.Integer(string="Volgorde", default=10)
    category_id = fields.Many2one(
        "tectora.knowledge.category", string="Categorie", required=True,
        ondelete="restrict", index=True, group_expand="_group_expand_categories",
    )
    category_sequence = fields.Integer(
        string="Volgorde categorie", related="category_id.sequence", store=True
    )
    audience_ids = fields.Many2many("tectora.knowledge.audience", string="Voor wie")
    summary = fields.Char(string="In het kort")
    body = fields.Html(string="Inhoud", sanitize_attributes=False)

    video_url = fields.Char(
        string="Video",
        help="Link naar de video: YouTube, Vimeo, of een mp4/webm-bestand "
        "(ook een bestand van deze module, /tectora_knowledge/static/video/...).",
    )
    video_state = fields.Selection(
        [
            ("none", "Geen video"),
            ("script", "Script klaar, nog op te nemen"),
            ("recording", "Schermopname zonder stem"),
            ("final", "Definitieve video"),
        ],
        string="Status video", default="none", required=True,
    )
    video_duration = fields.Char(string="Duur")
    video_embed = fields.Html(compute="_compute_video_embed", sanitize=False)
    video_script = fields.Html(
        string="Videoscript", sanitize_attributes=False,
        help="Beeld, voice-over en tekst in beeld, per shot.",
    )

    portal_published = fields.Boolean(
        string="Op het medewerkersportaal",
        help="Leesbaar voor de portaalgebruikers (dakwerkers) onder Kennisplatform.",
    )
    read_user_ids = fields.Many2many(
        "res.users", "tectora_knowledge_article_read_rel", "article_id", "user_id",
        string="Gelezen door", copy=False,
    )
    read_count = fields.Integer(string="Aantal lezers", compute="_compute_read_count")
    is_read = fields.Boolean(
        string="Gelezen", compute="_compute_is_read", search="_search_is_read"
    )

    @api.model
    def _group_expand_categories(self, categories, domain):
        return categories.search([])

    @api.depends("video_url")
    def _compute_video_embed(self):
        for article in self:
            article.video_embed = article._video_embed_html()

    def _video_embed_html(self):
        """The player for the video link: an iframe for YouTube and Vimeo, a
        video element for a file; a plain link for anything else."""
        self.ensure_one()
        url = (self.video_url or "").strip()
        if not url:
            return False
        frame = None
        if match := _YOUTUBE.search(url):
            frame = "https://www.youtube-nocookie.com/embed/%s" % match.group(1)
        elif match := _VIMEO.search(url):
            frame = "https://player.vimeo.com/video/%s" % match.group(1)
        if frame:
            return Markup(
                '<div class="o_tectora_knowledge_video"><iframe src="%s" '
                'allowfullscreen="allowfullscreen" frameborder="0"></iframe></div>'
            ) % frame
        if _FILE.search(url) and url.startswith(("/", "https://")):
            return Markup(
                '<div class="o_tectora_knowledge_video"><video controls="controls" '
                'preload="metadata" src="%s"></video></div>'
            ) % url
        if url.startswith(("https://", "http://")):
            return Markup('<a href="%s" target="_blank" rel="noopener">%s</a>') % (url, escape(url))
        return False

    @api.depends("read_user_ids")
    def _compute_read_count(self):
        for article in self:
            article.read_count = len(article.sudo().read_user_ids)

    @api.depends_context("uid")
    @api.depends("read_user_ids")
    def _compute_is_read(self):
        for article in self:
            article.is_read = self.env.user in article.sudo().read_user_ids

    def _search_is_read(self, operator, value):
        if operator != "in":
            return NotImplemented
        values = set(value)
        if values == {True}:
            return [("read_user_ids", "in", self.env.uid)]
        if values == {False}:
            return [("read_user_ids", "not in", self.env.uid)]
        return []

    # Every user ticks off for themself only, so this goes around the
    # read-only access of the articles.
    def action_mark_read(self):
        self.check_access("read")
        self.sudo().write({"read_user_ids": [(4, self.env.uid)]})
        return True

    def action_mark_unread(self):
        self.check_access("read")
        self.sudo().write({"read_user_ids": [(3, self.env.uid)]})
        return True
