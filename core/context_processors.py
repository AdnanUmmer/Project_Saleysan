from django.core.cache import cache

from .models import CustomPage, Page, SiteSettings

NAV_CACHE_KEY = "core.nav"


def site_context(request):
    if request.path.startswith("/admin"):
        return {}
    nav = cache.get(NAV_CACHE_KEY)
    if nav is None:
        pages = Page.objects.filter(show_in_menu=True).exclude(key=Page.HOME).order_by("menu_order")
        nav = {
            "main": [{"label": p.nav_label, "url": p.get_absolute_url(), "key": p.key} for p in pages],
            "footer_pages": [{"label": c.title, "url": c.get_absolute_url()}
                             for c in CustomPage.objects.filter(is_published=True, show_in_footer=True)],
        }
        cache.set(NAV_CACHE_KEY, nav, 300)
    path = request.path
    nav = {
        **nav,
        "main": [{**item, "active": path.startswith(item["url"])} for item in nav["main"]],
    }
    return {"site": SiteSettings.load(), "nav": nav}
