# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

from odoo.addons.portal.controllers.portal import CustomerPortal


class TectoraKnowledgePortal(CustomerPortal):
    """The articles marked "Op het medewerkersportaal", for the roofers."""

    def _tectora_knowledge_domain(self):
        return [("portal_published", "=", True)]

    def _prepare_portal_counter_values(self, counter):
        if counter == "tectora_knowledge_count":
            return "tectora.knowledge.article", self._tectora_knowledge_domain(), "sudo"
        return super()._prepare_portal_counter_values(counter)

    @http.route("/my/kennis", type="http", auth="user", website=True)
    def portal_knowledge(self, **kw):
        values = self._prepare_portal_layout_values()
        articles = request.env["tectora.knowledge.article"].sudo().search(
            self._tectora_knowledge_domain()
        )
        values.update({
            "page_name": "tectora_knowledge",
            "articles": articles,
            "categories": articles.category_id.sorted("sequence"),
            "read_articles": articles.filtered(lambda a: request.env.user in a.read_user_ids),
        })
        return request.render("tectora_knowledge.portal_knowledge", values)

    def _tectora_knowledge_article(self, article_id):
        return request.env["tectora.knowledge.article"].sudo().search(
            [("id", "=", article_id)] + self._tectora_knowledge_domain(), limit=1
        )

    @http.route("/my/kennis/<int:article_id>", type="http", auth="user", website=True)
    def portal_knowledge_article(self, article_id, **kw):
        article = self._tectora_knowledge_article(article_id)
        if not article:
            return request.redirect("/my/kennis")
        values = self._prepare_portal_layout_values()
        values.update({
            "page_name": "tectora_knowledge_article",
            "article": article,
            "is_read": request.env.user in article.read_user_ids,
        })
        return request.render("tectora_knowledge.portal_knowledge_article", values)

    @http.route("/my/kennis/<int:article_id>/gelezen", type="http", auth="user",
                methods=["POST"], website=True)
    def portal_knowledge_read(self, article_id, **kw):
        article = self._tectora_knowledge_article(article_id)
        if article:
            article.write({"read_user_ids": [(4, request.env.uid)]})
        return request.redirect("/my/kennis")
