from django.contrib.sitemaps import Sitemap

from .models import Category, CustomPage, Page, Post


class PageSitemap(Sitemap):
    changefreq = "weekly"

    def items(self):
        return Page.objects.filter(noindex=False)

    def priority(self, obj):
        return 1.0 if obj.key == Page.HOME else 0.8

    def lastmod(self, obj):
        return obj.updated_at


class PostSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.6

    def items(self):
        return Post.published.filter(noindex=False)

    def lastmod(self, obj):
        return obj.updated_at


class CategorySitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.4

    def items(self):
        return Category.objects.filter(posts__status=Post.PUBLISHED).distinct()


class CustomPageSitemap(Sitemap):
    changefreq = "yearly"
    priority = 0.3

    def items(self):
        return CustomPage.objects.filter(is_published=True, noindex=False)

    def lastmod(self, obj):
        return obj.updated_at


sitemaps = {
    "pages": PageSitemap,
    "news": PostSitemap,
    "categories": CategorySitemap,
    "legal": CustomPageSitemap,
}
