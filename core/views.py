import logging

from django.contrib import messages
from django.core.cache import cache
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.html import strip_tags
from django.views.decorators.http import require_GET, require_POST

from .forms import ContactForm, SubscribeForm
from .models import (
    FAQ, Category, CustomPage, Market, Page, Partner, Phase, Pillar, Post, Service, SiteSettings, Stat, Step,
    Subscriber, TeamMember, Testimonial,
)

log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# SEO helpers
# ---------------------------------------------------------------------------

def build_seo(request, obj=None, title=None, description=None, image=None, og_type="website", noindex=False):
    site = SiteSettings.load()
    title = (getattr(obj, "meta_title", "") or title or site.site_name).strip()
    suffix = (site.default_meta_title_suffix or "").strip()
    full_title = f"{title} {suffix}" if suffix and not title.endswith(suffix) else title
    description = (getattr(obj, "meta_description", "") or description or site.default_meta_description or "")
    description = strip_tags(description).strip()[:170]
    img = getattr(obj, "og_image", None) or image or site.default_og_image
    image_url = ""
    if img:
        try:
            image_url = request.build_absolute_uri(img.url)
        except ValueError:
            image_url = ""
    return {
        "title": full_title,
        "og_title": title,
        "description": description,
        "image": image_url,
        "canonical": request.build_absolute_uri(request.path),
        "type": og_type,
        "noindex": noindex or getattr(obj, "noindex", False),
    }


def get_page(key):
    page = Page.objects.filter(key=key).first()
    if page is None:
        raise Http404("Page not configured. Run `python manage.py seed_content`.")
    return page


def page_ctx(request, key, **extra):
    page = get_page(key)
    ctx = {
        "page": page,
        "seo": build_seo(request, page, title=page.hero_title, description=page.hero_subtitle, image=page.hero_image),
        "breadcrumbs": [] if key == Page.HOME else [{"label": page.nav_label, "url": page.get_absolute_url()}],
    }
    ctx.update(extra)
    return ctx


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def simulator_data(steps, site):
    return {
        "code": site.ussd_code or "*000#",
        "steps": [{"title": s.title, "screen": [l for l in s.phone_screen.splitlines() if l.strip()] or [s.title]}
                  for s in steps],
    }


def home(request):
    steps = list(Step.objects.filter(is_active=True))
    services = list(Service.objects.filter(is_active=True))
    return render(request, "core/home.html", page_ctx(
        request, Page.HOME,
        stats=Stat.objects.filter(is_active=True),
        pillars=Pillar.objects.filter(is_active=True, show_on_home=True),
        steps=steps,
        sim=simulator_data(steps, SiteSettings.load()),
        people_services=[s for s in services if s.audience == "people"][:5],
        business_services=[s for s in services if s.audience == "business"][:5],
        phases=Phase.objects.filter(is_active=True),
        markets=Market.objects.filter(is_active=True),
        partners=Partner.objects.filter(is_active=True),
        testimonials=Testimonial.objects.filter(is_active=True)[:3],
        faqs=FAQ.objects.filter(is_active=True, show_on_home=True)[:5],
        posts=Post.published.select_related("category")[:3],
    ))


def about(request):
    return render(request, "core/about.html", page_ctx(
        request, Page.ABOUT,
        pillars=Pillar.objects.filter(is_active=True),
        team=TeamMember.objects.filter(is_active=True),
        stats=Stat.objects.filter(is_active=True),
    ))


def how_it_works(request):
    steps = list(Step.objects.filter(is_active=True))
    return render(request, "core/how_it_works.html", page_ctx(
        request, Page.HOW,
        steps=steps,
        sim=simulator_data(steps, SiteSettings.load()),
        faqs=FAQ.objects.filter(is_active=True, category="users")[:6],
    ))


def solutions(request):
    services = Service.objects.filter(is_active=True)
    return render(request, "core/solutions.html", page_ctx(
        request, Page.SOLUTIONS,
        people_services=[s for s in services if s.audience == "people"],
        business_services=[s for s in services if s.audience == "business"],
        markets=Market.objects.filter(is_active=True),
        partners=Partner.objects.filter(is_active=True),
        testimonials=Testimonial.objects.filter(is_active=True),
    ))


def roadmap(request):
    return render(request, "core/roadmap.html", page_ctx(
        request, Page.ROADMAP,
        phases=Phase.objects.filter(is_active=True).prefetch_related("items"),
        pillars=Pillar.objects.filter(is_active=True),
    ))


def faq(request):
    faqs = FAQ.objects.filter(is_active=True)
    groups = []
    for key, label in FAQ.CATEGORY_CHOICES:
        items = [f for f in faqs if f.category == key]
        if items:
            groups.append({"key": key, "label": label, "items": items})
    return render(request, "core/faq.html", page_ctx(request, Page.FAQ, faq_groups=groups, all_faqs=faqs))


def news(request, slug=None):
    posts = Post.published.select_related("category")
    category = None
    if slug:
        category = get_object_or_404(Category, slug=slug)
        posts = posts.filter(category=category)
    q = request.GET.get("q", "").strip()
    if q:
        posts = posts.filter(title__icontains=q) | posts.filter(excerpt__icontains=q)
    paginator = Paginator(posts, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    ctx = page_ctx(
        request, Page.NEWS,
        page_obj=page_obj,
        categories=Category.objects.filter(posts__status=Post.PUBLISHED).distinct(),
        active_category=category,
        q=q,
        featured=None if (slug or q or page_obj.number > 1) else Post.published.filter(is_featured=True).first(),
    )
    if category:
        ctx["seo"] = build_seo(request, title=f"{category.name} – News",
                               description=category.description or ctx["page"].meta_description)
        ctx["breadcrumbs"].append({"label": category.name, "url": category.get_absolute_url()})
    if q or page_obj.number > 1:
        ctx["seo"]["noindex"] = bool(q)
    return render(request, "core/news_list.html", ctx)


def news_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("category"), slug=slug)
    if not post.is_live and not request.user.is_staff:
        raise Http404
    news_page = get_page(Page.NEWS)
    related = Post.published.exclude(pk=post.pk)
    if post.category_id:
        related = related.filter(category_id=post.category_id)
    return render(request, "core/news_detail.html", {
        "post": post,
        "related": related[:3],
        "seo": build_seo(request, post, title=post.title, description=post.excerpt or post.body,
                         image=post.cover_image, og_type="article", noindex=not post.is_live),
        "breadcrumbs": [{"label": news_page.nav_label, "url": news_page.get_absolute_url()},
                        {"label": post.title, "url": post.get_absolute_url()}],
    })


def custom_page(request, slug):
    cp = get_object_or_404(CustomPage, slug=slug)
    if not cp.is_published and not request.user.is_staff:
        raise Http404
    return render(request, "core/custom_page.html", {
        "cp": cp,
        "seo": build_seo(request, cp, title=cp.title, description=cp.subtitle or cp.body, image=cp.hero_image),
        "breadcrumbs": [{"label": cp.title, "url": cp.get_absolute_url()}],
    })


def contact(request):
    site = SiteSettings.load()
    if request.method == "POST":
        form = ContactForm(request.POST)
        # X-Real-IP is set by our nginx config to the real client address (can't be faked by visitors).
        ip = request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR") or "unknown"
        rate_key = f"contact-rate:{ip}"
        attempts = cache.get(rate_key, 0)
        if attempts >= 5:
            messages.error(request, "You've sent several messages recently. Please try again in an hour.")
        elif form.is_valid():
            msg = form.save(commit=False)
            msg.ip_address = ip or None
            msg.save()
            cache.set(rate_key, attempts + 1, 3600)
            if site.notification_email:
                try:
                    send_mail(
                        subject=f"[Website] {msg.get_topic_display()} from {msg.name}",
                        message=f"{msg.message}\n\n— {msg.name} <{msg.email}> {msg.phone}\n"
                                f"{msg.organization} {msg.country}\n\n"
                                f"Admin: {request.build_absolute_uri(reverse('admin:core_contactmessage_change', args=[msg.pk]))}",
                        from_email=None,
                        recipient_list=[site.notification_email],
                        fail_silently=False,
                    )
                except Exception:  # never break the form because email failed
                    log.exception("Contact notification email failed")
            messages.success(request, "Thank you! Your message has been received — our team will get back to you soon.")
            return redirect(reverse("core:contact") + "#contact-form")
    else:
        initial = {}
        if request.GET.get("topic") in dict(ContactForm.base_fields["topic"].choices):
            initial["topic"] = request.GET["topic"]
        form = ContactForm(initial=initial)
    return render(request, "core/contact.html", page_ctx(
        request, Page.CONTACT, form=form, faqs=FAQ.objects.filter(is_active=True, category="partners")[:4]))


@require_POST
def subscribe(request):
    form = SubscribeForm(request.POST)
    if form.is_valid():
        email = form.cleaned_data["email"].lower()
        Subscriber.objects.update_or_create(email=email, defaults={"is_active": True})
        messages.success(request, "You're subscribed — thanks for following Saleysan!")
    else:
        messages.error(request, "Please enter a valid email address.")
    nxt = request.POST.get("next") or "/"
    if not nxt.startswith("/") or nxt.startswith("//"):
        nxt = "/"
    return redirect(nxt + "#footer")


# ---------------------------------------------------------------------------
# SEO endpoints
# ---------------------------------------------------------------------------

@require_GET
def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /subscribe/",
        "Disallow: /news/?q=",
        "Allow: /",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('django.contrib.sitemaps.views.sitemap'))}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def page_not_found(request, exception=None):
    return render(request, "404.html", {"seo": build_seo(request, title="Page not found", noindex=True)}, status=404)
