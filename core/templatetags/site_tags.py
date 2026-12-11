import json

from django import template
from django.templatetags.static import static
from django.utils.html import format_html, mark_safe

register = template.Library()

# 24×24 stroke icons (MIT-style simple line icons)
ICONS = {
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    "phone": '<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M9 6h6"/><path d="M9 10h1M12 10h1M15 10h0M9 13h1M12 13h1M15 13h0M9 16h1M12 16h1"/><path d="M11 19h2"/>',
    "signal": '<path d="M2 20h.01"/><path d="M7 20v-4"/><path d="M12 20v-8"/><path d="M17 20V8"/><path d="M22 4v16"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "link": '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    "chip": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/><path d="M9 7h7M9 11h5"/>',
    "scale": '<path d="M12 3v18"/><path d="M5 21h14"/><path d="M3 7h18"/><path d="m6 7-3 7a3 3 0 0 0 6 0z"/><path d="m18 7-3 7a3 3 0 0 0 6 0z"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "wallet": '<path d="M20 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-4a2 2 0 0 0 0 4h4v3a1 1 0 0 1-1 1H5a2 2 0 0 1-2-2V5"/><circle cx="17" cy="14" r=".5"/>',
    "send": '<path d="m22 2-7 20-4-9-9-4z"/><path d="M22 2 11 13"/>',
    "coins": '<circle cx="8" cy="8" r="6"/><path d="M18.09 10.37A6 6 0 1 1 10.34 18"/><path d="M7 6h1v4"/><path d="m16.71 13.88.7.71-2.82 2.82"/>',
    "blocks": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><path d="M10 6.5h4M17.5 10v4M14 17.5h-4M6.5 14v-4"/>',
    "id": '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="8" cy="12" r="2.5"/><path d="M14 10h4M14 14h3"/>',
    "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "chart": '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    "handshake": '<path d="m11 17 2 2a1 1 0 1 0 3-3"/><path d="m14 14 2.5 2.5a1 1 0 1 0 3-3l-3.88-3.88a3 3 0 0 0-4.24 0l-.88.88a1 1 0 1 1-3-3l2.81-2.81a5.79 5.79 0 0 1 7.06-.87l.47.28a2 2 0 0 0 1.42.25L21 4"/><path d="m21 3 1 11h-2"/><path d="M3 3 2 14l6.5 6.5a1 1 0 1 0 3-3"/><path d="M3 4h8"/>',
    "bank": '<path d="M3 21h18"/><path d="M3 10h18"/><path d="m12 3 9 7H3z"/><path d="M5 10v11M9 10v11M15 10v11M19 10v11"/>',
    "receipt": '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1z"/><path d="M8 7h8M8 11h8M8 15h5"/>',
    # UI icons
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "tel": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "menu": '<path d="M4 6h16M4 12h16M4 18h16"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "quote": '<path d="M3 21c3 0 7-1 7-8V5c0-1.25-.756-2.017-2-2H4c-1.25 0-2 .75-2 1.972V11c0 1.25.75 2 2 2 1 0 1 0 1 1v1c0 1-1 2-2 2s-1 .008-1 1.031V20c0 1 0 1 1 1z"/><path d="M15 21c3 0 7-1 7-8V5c0-1.25-.757-2.017-2-2h-4c-1.25 0-2 .75-2 1.972V11c0 1.25.75 2 2 2h.75c0 2.25.25 4-2.75 4v3c0 1 0 1 1 1z"/>',
    "whatsapp": '<path d="M3 21l1.65-3.8a9 9 0 1 1 3.4 2.9z"/><path d="M9 10a.5.5 0 0 0 1 0V9a.5.5 0 0 0-1 0v1a5 5 0 0 0 5 5h1a.5.5 0 0 0 0-1h-1a.5.5 0 0 0 0 1"/>',
}

SOCIAL = {
    "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/>',
    "x": '<path d="M4 4l16 16M20 4 4 20"/>',
    "facebook": '<path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    "instagram": '<rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/>',
    "youtube": '<path d="M2.5 17a24.12 24.12 0 0 1 0-10 2 2 0 0 1 1.4-1.4 49.56 49.56 0 0 1 16.2 0A2 2 0 0 1 21.5 7a24.12 24.12 0 0 1 0 10 2 2 0 0 1-1.4 1.4 49.55 49.55 0 0 1-16.2 0A2 2 0 0 1 2.5 17"/><path d="m10 15 5-3-5-3z"/>',
}


@register.simple_tag
def icon(name, size=24, cls=""):
    body = ICONS.get(name) or SOCIAL.get(name) or ICONS["globe"]
    return mark_safe(
        f'<svg class="icon {cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" '
        f'aria-hidden="true" focusable="false">{body}</svg>'
    )


@register.simple_tag
def img_url(image, fallback="img/hero-network.jpg"):
    """URL of an uploaded image, or a static fallback image."""
    if image:
        try:
            return image.url
        except ValueError:
            pass
    return static(fallback)


@register.simple_tag
def ussd_screens(steps, ussd_code=""):
    """JSON for the animated phone, built from how-it-works steps."""
    screens = []
    for s in steps:
        rows = [l for l in (s.phone_screen or "").splitlines() if l.strip()]
        if rows:
            screens.append({"title": rows[0], "lines": rows[1:]})
    if not screens:
        screens = [{"title": f"Dial {ussd_code or '*000#'}", "lines": ["1. Send money", "2. Receive", "3. My wallet"]}]
    return json.dumps(screens)


@register.filter
def mark(value):
    """Escape text, then turn *words* into a highlighted span (admin-friendly emphasis)."""
    import re
    from django.utils.html import escape
    return mark_safe(re.sub(r"\*(.+?)\*", r'<em class="hl">\1</em>', escape(value or "")))


@register.filter
def keycaps(value):
    """Render a USSD code like *000# as keyboard keys."""
    from django.utils.html import escape
    keys = "".join(f'<span class="key">{escape(ch)}</span>' for ch in (value or "") if ch.strip())
    return mark_safe(f'<span class="keys" aria-label="{escape(value)}">{keys}</span>')


@register.filter
def lines(value):
    return [l for l in (value or "").splitlines() if l.strip()]


@register.simple_tag(takes_context=True)
def jsonld(context, data):
    return format_html('<script type="application/ld+json">{}</script>',
                       mark_safe(json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))


@register.simple_tag(takes_context=True)
def org_schema(context):
    request = context["request"]
    site = context["site"]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": ["Organization", "FinancialService"],
                "@id": request.build_absolute_uri("/#organization"),
                "name": site.site_name,
                "url": request.build_absolute_uri("/"),
                "logo": request.build_absolute_uri(img_url(site.logo, "img/logo.png")),
                "description": site.default_meta_description or site.tagline,
                "email": site.email or None,
                "telephone": site.phone or None,
                "address": site.address.replace("\n", ", ") if site.address else None,
                "sameAs": [u for _, _, u in site.social_links] or None,
            },
            {
                "@type": "WebSite",
                "@id": request.build_absolute_uri("/#website"),
                "url": request.build_absolute_uri("/"),
                "name": site.site_name,
                "publisher": {"@id": request.build_absolute_uri("/#organization")},
            },
        ],
    }
    for node in data["@graph"]:
        for k in [k for k, v in node.items() if v is None]:
            node.pop(k)
    return jsonld(context, data)


@register.simple_tag(takes_context=True)
def breadcrumb_schema(context):
    crumbs = context.get("breadcrumbs") or []
    if not crumbs:
        return ""
    request = context["request"]
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": request.build_absolute_uri("/")}]
    for i, c in enumerate(crumbs, start=2):
        items.append({"@type": "ListItem", "position": i, "name": c["label"],
                      "item": request.build_absolute_uri(c["url"])})
    return jsonld(context, {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
