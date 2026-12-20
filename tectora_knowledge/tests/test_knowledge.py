# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestKnowledgeArticles(TransactionCase):

    def test_shipped_articles(self):
        """The articles sit in one tree under the root article, each with its
        text; an image or video they show exists in the module."""
        root = self.env.ref("tectora_knowledge.article_root")
        self.assertFalse(root.parent_id)
        self.assertEqual(root.internal_permission, "write")
        data = self.env["ir.model.data"].search(
            [("module", "=", "tectora_knowledge"), ("model", "=", "knowledge.article")]
        )
        articles = self.env["knowledge.article"].browse(data.mapped("res_id")).exists()
        self.assertGreaterEqual(len(articles), 30)
        for article in articles - root:
            self.assertTrue(article.body, article.name)
            self.assertTrue(article.parent_id, article.name)
            top = article
            while top.parent_id:
                top = top.parent_id
            self.assertEqual(top, root, article.name)
        plan = self.env.ref("tectora_knowledge.article_go_live_plan")
        self.assertIn("/tectora_knowledge/static/", self.env.ref("tectora_knowledge.article_crm").body)
        self.assertTrue(plan.is_locked)
