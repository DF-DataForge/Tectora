# -*- coding: utf-8 -*-
from odoo.exceptions import AccessError
from odoo.tests import HttpCase, TransactionCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestKnowledgeArticle(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.category = cls.env["tectora.knowledge.category"].create({"name": "Test"})
        cls.article = cls.env["tectora.knowledge.article"].create(
            {"name": "Dak opmeten", "category_id": cls.category.id}
        )
        cls.user = new_test_user(cls.env, login="kennis_lezer", groups="base.group_user")

    def test_video_embed(self):
        article = self.article
        self.assertFalse(article.video_embed)
        article.video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        self.assertIn("youtube-nocookie.com/embed/dQw4w9WgXcQ", article.video_embed)
        article.video_url = "https://vimeo.com/123456789"
        self.assertIn("player.vimeo.com/video/123456789", article.video_embed)
        article.video_url = "/tectora_knowledge/static/video/crm.mp4"
        self.assertIn("<video", article.video_embed)
        article.video_url = "https://example.com/handleiding"
        self.assertIn('href="https://example.com/handleiding"', article.video_embed)
        # Nothing that is not a link becomes markup.
        article.video_url = 'javascript:alert(1)//.mp4'
        self.assertFalse(article.video_embed)
        article.video_url = '"><script>alert(1)</script>.mp4'
        self.assertFalse(article.video_embed)

    def test_read_by_user_without_write_access(self):
        article = self.article.with_user(self.user)
        with self.assertRaises(AccessError):
            article.name = "Anders"
        self.assertFalse(article.is_read)
        article.action_mark_read()
        article.invalidate_recordset()
        self.assertTrue(article.is_read)
        self.assertEqual(self.article.read_count, 1)
        # Read is per user.
        self.assertFalse(self.article.is_read)
        Article = self.env["tectora.knowledge.article"].with_user(self.user)
        self.assertIn(self.article, Article.search([("is_read", "=", True)]))
        self.assertNotIn(self.article, Article.search([("is_read", "=", False)]))
        article.action_mark_unread()
        article.invalidate_recordset()
        self.assertFalse(article.is_read)

    def test_shipped_articles(self):
        """Every shipped article has a text, and a script where it has a video."""
        data = self.env["ir.model.data"].search(
            [("module", "=", "tectora_knowledge"), ("model", "=", "tectora.knowledge.article")]
        )
        articles = self.env["tectora.knowledge.article"].browse(data.mapped("res_id"))
        self.assertGreaterEqual(len(articles), 20)
        for article in articles:
            self.assertTrue(article.body, article.name)
            if article.video_url:
                self.assertTrue(article.video_embed, article.name)
                self.assertTrue(article.video_script, article.name)
        self.assertTrue(articles.filtered("portal_published"))


@tagged("post_install", "-at_install")
class TestKnowledgePortal(HttpCase):

    def test_portal_reads_published_articles_only(self):
        category = self.env["tectora.knowledge.category"].create({"name": "Werf"})
        Article = self.env["tectora.knowledge.article"]
        published = Article.create({
            "name": "Uren op de werf ZICHTBAAR", "category_id": category.id,
            "body": "<p>Start en stop</p>", "portal_published": True,
        })
        internal = Article.create({
            "name": "Marges INTERN", "category_id": category.id, "body": "<p>Geheim</p>",
        })
        user = new_test_user(self.env, login="dakwerker_portaal", groups="base.group_portal")
        self.authenticate("dakwerker_portaal", "dakwerker_portaal")

        page = self.url_open("/my/kennis")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Uren op de werf ZICHTBAAR", page.text)
        self.assertNotIn("Marges INTERN", page.text)

        page = self.url_open("/my/kennis/%d" % published.id)
        self.assertIn("Start en stop", page.text)
        page = self.url_open("/my/kennis/%d" % internal.id)
        self.assertNotIn("Geheim", page.text)

        # The portal user cannot read the model itself.
        with self.assertRaises(AccessError):
            Article.with_user(user).search([])
