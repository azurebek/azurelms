from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost, BlogPostVersion


class PublicationHistoryTests(TestCase):
    def setUp(self):
        self.author = get_user_model().objects.create_user(
            username="history-author", email="history-author@example.test", is_staff=True,
        )
        self.post = BlogPost.objects.create(
            author=self.author, title="Birinchi nashr", body="<p>Birinchi matn</p>",
            status=BlogPost.STATUS_PUBLISHED,
        )
        self.edit_url = reverse("blog:studio_edit", args=[self.post.slug])
        self.client.force_login(self.author)

    def payload(self, revision, action):
        return {
            "edit_revision": revision, "editorial_action": action, "title": "Ikkinchi nashr",
            "status": BlogPost.STATUS_PUBLISHED, "body": "<p>Ikkinchi matn</p>", "tag_names": "turk tili",
        }

    def test_draft_publish_and_restore_preserve_publication_evidence(self):
        self.assertEqual(self.client.post(self.edit_url, self.payload(0, "stage")).status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Birinchi nashr")
        self.assertEqual(self.post.working_draft["title"], "Ikkinchi nashr")
        self.assertContains(self.client.get(self.post.get_absolute_url()), "Birinchi matn")
        self.assertContains(self.client.get(self.edit_url), "Qoralama saqlandi")
        self.assertEqual(self.client.post(self.edit_url, self.payload(0, "apply")).status_code, 409)

        self.assertEqual(self.client.post(self.edit_url, self.payload(1, "apply")).status_code, 302)
        self.assertContains(self.client.get(self.post.get_absolute_url()), "Ikkinchi matn")
        publish = self.post.versions.get(event=BlogPostVersion.Event.PUBLISHED)
        self.assertEqual(publish.snapshot["tag_names"], ["turk tili"])
        self.assertEqual(publish.actor, self.author)
        self.assertEqual(self.client.post(self.edit_url, {
            "editorial_action": "restore", "version_number": 0, "edit_revision": 2,
        }).status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Ikkinchi nashr")
        self.assertEqual(self.post.working_draft["title"], "Birinchi nashr")
        self.assertEqual(self.post.versions.get(number=0).snapshot["body"], "<p>Birinchi matn</p>")
        self.assertEqual(self.post.versions.count(), 4)

    def test_other_staff_cannot_view_or_change_history(self):
        other = get_user_model().objects.create_user(username="other-staff", email="other@example.test", is_staff=True)
        self.client.force_login(other)
        self.assertEqual(self.client.get(self.edit_url).status_code, 404)
        self.assertEqual(self.client.post(self.edit_url, self.payload(0, "stage")).status_code, 404)
        self.assertFalse(BlogPostVersion.objects.exists())
