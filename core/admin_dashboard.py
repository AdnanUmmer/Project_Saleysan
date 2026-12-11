from datetime import timedelta

from django.conf import settings
from django.urls import reverse
from django.utils import timezone

from .models import ContactMessage, Page, Post, Subscriber


def environment_callback(request):
    return ["Development", "warning"] if settings.DEBUG else ["Production", "success"]


def unread_messages_badge(request):
    n = ContactMessage.objects.filter(status="new").count()
    return str(n) if n else None


def dashboard_callback(request, context):
    now = timezone.now()
    week_ago = now - timedelta(days=7)

    pages = list(Page.objects.all())
    seo_ready = sum(1 for p in pages if p.meta_title and p.meta_description and not p.noindex)

    # messages per day, last 14 days (for the mini bar chart)
    days = []
    max_count = 1
    for i in range(13, -1, -1):
        day = (now - timedelta(days=i)).date()
        c = ContactMessage.objects.filter(created_at__date=day).count()
        max_count = max(max_count, c)
        days.append({"label": day.strftime("%d %b"), "count": c})
    for d in days:
        d["pct"] = int(d["count"] / max_count * 100) if d["count"] else 0

    context.update({
        "kpis": [
            {"title": "New messages", "value": ContactMessage.objects.filter(status="new").count(),
             "footer": f"{ContactMessage.objects.filter(created_at__gte=week_ago).count()} received this week",
             "link": reverse("admin:core_contactmessage_changelist") + "?status__exact=new", "icon": "mail"},
            {"title": "Published articles", "value": Post.published.count(),
             "footer": f"{Post.objects.filter(status=Post.DRAFT).count()} drafts waiting",
             "link": reverse("admin:core_post_changelist"), "icon": "article"},
            {"title": "Newsletter subscribers", "value": Subscriber.objects.filter(is_active=True).count(),
             "footer": f"+{Subscriber.objects.filter(created_at__gte=week_ago).count()} this week",
             "link": reverse("admin:core_subscriber_changelist"), "icon": "group_add"},
            {"title": "Pages SEO-ready", "value": f"{seo_ready}/{len(pages)}",
             "footer": "Meta title + description set",
             "link": reverse("admin:core_page_changelist"), "icon": "travel_explore"},
        ],
        "recent_messages": ContactMessage.objects.all()[:6],
        "recent_posts": Post.objects.select_related("category")[:5],
        "message_days": days,
        "quick_links": [
            {"title": "Edit contacts & logo", "icon": "settings", "link": reverse("admin:core_sitesettings_changelist")},
            {"title": "Edit home page", "icon": "home", "link": _page_link("home")},
            {"title": "Write an article", "icon": "edit_note", "link": reverse("admin:core_post_add")},
            {"title": "Manage FAQs", "icon": "help", "link": reverse("admin:core_faq_changelist")},
            {"title": "Roadmap phases", "icon": "route", "link": reverse("admin:core_phase_changelist")},
            {"title": "View website", "icon": "open_in_new", "link": "/", "external": True},
        ],
    })
    return context


def _page_link(key):
    p = Page.objects.filter(key=key).first()
    return reverse("admin:core_page_change", args=[p.pk]) if p else reverse("admin:core_page_changelist")
