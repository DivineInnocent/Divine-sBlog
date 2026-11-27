from django.test import TestCase
from django.urls import reverse

from .models import Post, Tag


class AllPostsSearchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        django_tag = Tag.objects.create(caption="Django")
        python_tag = Tag.objects.create(caption="Python")

        cls.title_match = Post.objects.create(
            title="Django Testing",
            excerpt="A framework overview",
            content="Testing patterns for web applications.",
            slug="django-testing",
            image="django-testing.jpg",
        )
        cls.title_match.tags.add(django_tag, python_tag)

        cls.excerpt_match = Post.objects.create(
            title="Garden Notes",
            excerpt="A guide to Django",
            content="Thoughts on growing herbs and vegetables.",
            slug="garden-notes",
            image="garden-notes.jpg",
        )
        cls.excerpt_match.tags.add(django_tag)

        cls.content_match = Post.objects.create(
            title="Other Notes",
            excerpt="A collection of ideas",
            content="Inside Django, templates connect data and presentation.",
            slug="other-notes",
            image="other-notes.jpg",
        )
        cls.content_match.tags.add(python_tag)

    def test_search_matches_title_excerpt_and_content_case_insensitively(self):
        response = self.client.get(reverse("posts-page"), {"q": "django"})

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            response.context["all_posts"],
            [self.title_match, self.excerpt_match, self.content_match],
        )
        self.assertContains(response, 'value="django"')

    def test_tag_filter_can_be_combined_with_search(self):
        response = self.client.get(
            reverse("posts-page"),
            {"q": "django", "tag": "Python"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertCountEqual(
            response.context["all_posts"],
            [self.title_match, self.content_match],
        )

    def test_no_matching_posts_shows_empty_state(self):
        response = self.client.get(
            reverse("posts-page"),
            {"q": "unmatched-search-term"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No posts match your search.")


class AllPostsPaginationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tag = Tag.objects.create(caption="Django")
        for post_number in range(7):
            post = Post.objects.create(
                title=f"Django Post {post_number}",
                excerpt="A post about Django",
                content="This post covers Django pagination and search.",
                slug=f"django-post-{post_number}",
                image=f"django-post-{post_number}.jpg",
            )
            post.tags.add(cls.tag)

    def test_posts_are_split_across_pages(self):
        first_page = self.client.get(reverse("posts-page"))
        second_page = self.client.get(reverse("posts-page"), {"page": 2})

        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(len(first_page.context["all_posts"]), 6)
        self.assertEqual(first_page.context["page_obj"].number, 1)
        self.assertEqual(second_page.status_code, 200)
        self.assertEqual(len(second_page.context["all_posts"]), 1)
        self.assertEqual(second_page.context["page_obj"].number, 2)

    def test_page_links_keep_search_and_tag_filters(self):
        response = self.client.get(
            reverse("posts-page"),
            {"q": "Django", "tag": "Django"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "?q=Django&amp;tag=Django&amp;page=2",
        )
