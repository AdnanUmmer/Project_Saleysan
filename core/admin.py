from django.contrib import admin, messages
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.utils import timezone
from django.utils.html import format_html
from unfold.admin import ModelAdmin, StackedInline, TabularInline
from unfold.contrib.forms.widgets import WysiwygWidget
from unfold.decorators import action, display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import (
    FAQ, Category, ContactMessage, CustomPage, Market, Page, Partner, Phase, PhaseItem, Pillar, Post,
    Service, SiteSettings, Stat, Step, Subscriber, TeamMember, Testimonial,
)

admin.site.site_header = "Saleysan admin"
admin.site.site_title = "Saleysan admin"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def thumb(image, size=48, rounded="8px"):
    if image:
        try:
            return format_html(
                '<img src="{}" alt="" style="width:{}px;height:{}px;object-fit:cover;border-radius:{};'
                'background:#f1f5f9" loading="lazy">', image.url, size, size, rounded)
        except ValueError:
            pass
    return format_html('<span style="color:#94a3b8">—</span>')


def preview(image, max_h=180):
    if image:
        try:
            return format_html('<img src="{}" alt="" style="max-height:{}px;border-radius:10px">', image.url, max_h)
        except ValueError:
            pass
    return "No image uploaded yet."


SEO_FIELDSET = (
    "SEO & sharing",
    {
        "classes": ["tab"],
        "fields": ("meta_title", "meta_description", "og_image", "noindex"),
        "description": "Controls how this page looks in Google and when shared on social media.",
    },
)


class BaseAdmin(ModelAdmin):
    """Unfold admin with rich-text editing for selected TextFields."""
    rich_fields = ()
    warn_unsaved_form = True
    compressed_fields = True

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name in self.rich_fields:
            kwargs["widget"] = WysiwygWidget
        return super().formfield_for_dbfield(db_field, request, **kwargs)


class OrderableAdmin(BaseAdmin):
    list_editable = ("order", "is_active")
    list_filter = ("is_active",)
    list_per_page = 50


# ---------------------------------------------------------------------------
# Users (Unfold-styled auth admin)
# ---------------------------------------------------------------------------

admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


# ---------------------------------------------------------------------------
# Site settings (singleton)
# ---------------------------------------------------------------------------

@admin.register(SiteSettings)
class SiteSettingsAdmin(BaseAdmin):
    readonly_fields = ("updated_at",)
    fieldsets = (
        ("Brand", {
            "classes": ["tab"],
            "fields": ("site_name", "tagline", "logo", "favicon",
                       "ussd_code", "mission", "vision"),
        }),
        ("Contact details", {
            "classes": ["tab"],
            "fields": ("email", "support_email", "partnerships_email", "phone", "whatsapp", "address",
                       "office_hours", "map_embed_url", "notification_email"),
            "description": "Shown in the header, footer and Contact page. Placeholders can be replaced any time.",
        }),
        ("Social media", {
            "classes": ["tab"],
            "fields": ("linkedin_url", "x_url", "facebook_url", "instagram_url", "youtube_url"),
        }),
        ("Header & footer", {
            "classes": ["tab"],
            "fields": ("header_cta_text", "header_cta_url", "announcement_active", "announcement_text",
                       "announcement_url", "footer_about", "copyright_text", "newsletter_enabled"),
        }),
        ("SEO defaults", {
            "classes": ["tab"],
            "fields": ("default_meta_title_suffix", "default_meta_description", "default_og_image",
                       "twitter_handle", "google_site_verification", "google_analytics_id", "extra_head_html"),
        }),
    )

    @display(description="Current logo")
    def logo_preview(self, obj):
        return preview(obj.logo, 70)

    @display(description="Current favicon")
    def favicon_preview(self, obj):
        return preview(obj.favicon, 48)

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = SiteSettings.load()
        return HttpResponseRedirect(reverse("admin:core_sitesettings_change", args=[obj.pk]))

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        messages.success(request, "Site settings saved — changes are live on the website.")


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@admin.register(Page)
class PageAdmin(BaseAdmin):
    list_display = ("page_name", "nav_label", "show_in_menu", "menu_order", "seo_status", "updated_at")
    list_editable = ("nav_label", "show_in_menu", "menu_order")
    search_fields = ("hero_title", "intro_heading", "meta_title")
    readonly_fields = ("key", "view_link")
    rich_fields = ("intro_body",)
    fieldsets = (
        ("Hero", {
            "classes": ["tab"],
            "fields": ("view_link", "key", ("nav_label", "show_in_menu", "menu_order"), "hero_eyebrow", "hero_title",
                       "hero_subtitle", "hero_image", "hero_image_alt",
                       ("hero_primary_text", "hero_primary_url"), ("hero_secondary_text", "hero_secondary_url")),
        }),
        ("Introduction", {
            "classes": ["tab"],
            "fields": ("intro_heading", "intro_body", "intro_image", "intro_image_alt"),
        }),
        ("Call to action", {
            "classes": ["tab"],
            "fields": ("cta_title", "cta_text", ("cta_button_text", "cta_button_url")),
        }),
        SEO_FIELDSET,
    )

    @display(description="Page", header=True)
    def page_name(self, obj):
        return obj.get_key_display(), obj.get_absolute_url()

    @display(description="SEO", label={"Ready": "success", "Needs work": "warning", "Hidden": "danger"})
    def seo_status(self, obj):
        if obj.noindex:
            return "Hidden"
        return "Ready" if obj.meta_title and obj.meta_description else "Needs work"

    @display(description="Hero image")
    def hero_preview(self, obj):
        return preview(obj.hero_image)

    @display(description="Intro image")
    def intro_preview(self, obj):
        return preview(obj.intro_image)

    @display(description="Live page")
    def view_link(self, obj):
        return format_html('<a href="{0}" target="_blank" style="color:#1c56eb">{0} ↗</a>', obj.get_absolute_url())

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CustomPage)
class CustomPageAdmin(BaseAdmin):
    list_display = ("title", "slug", "is_published", "show_in_footer", "order", "updated_at")
    list_editable = ("is_published", "show_in_footer", "order")
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}
    rich_fields = ("body",)
    fieldsets = (
        ("Content", {"classes": ["tab"], "fields": ("title", "slug", "subtitle", "hero_image", "body",
                                                    ("is_published", "show_in_footer", "order"))}),
        SEO_FIELDSET,
    )


# ---------------------------------------------------------------------------
# Content blocks
# ---------------------------------------------------------------------------

@admin.register(Stat)
class StatAdmin(OrderableAdmin):
    list_display = ("value", "label", "order", "is_active")


@admin.register(Pillar)
class PillarAdmin(OrderableAdmin):
    list_display = ("title", "icon", "show_on_home", "order", "is_active")
    list_editable = ("show_on_home", "order", "is_active")
    search_fields = ("title", "objective")


@admin.register(Step)
class StepAdmin(OrderableAdmin):
    list_display = ("title", "icon", "order", "is_active")
    search_fields = ("title", "description")


@admin.register(Service)
class ServiceAdmin(OrderableAdmin):
    list_display = ("title", "audience", "icon", "show_on_home", "order", "is_active")
    list_editable = ("show_on_home", "order", "is_active")
    list_filter = ("audience", "is_active")
    search_fields = ("title", "summary")


class PhaseItemInline(TabularInline):
    model = PhaseItem
    extra = 0
    fields = ("text", "order")
    tab = True


@admin.register(Phase)
class PhaseAdmin(OrderableAdmin):
    list_display = ("__str__", "timeframe", "status_badge", "deliverables", "order", "is_active")
    list_filter = ("status", "is_active")
    inlines = [PhaseItemInline]
    fields = (("number", "timeframe", "status"), "title", "goal", "image", ("order", "is_active"))

    @display(description="Status", label={"In progress": "success", "Up next": "info", "Future": "warning"})
    def status_badge(self, obj):
        return obj.get_status_display()

    @display(description="Deliverables")
    def deliverables(self, obj):
        return obj.items.count()

    @display(description="Preview")
    def image_preview(self, obj):
        return preview(obj.image)


@admin.register(Market)
class MarketAdmin(OrderableAdmin):
    list_display = ("image_thumb", "name", "countries", "order", "is_active")
    list_display_links = ("name",)
    search_fields = ("name", "countries")

    @display(description="")
    def image_thumb(self, obj):
        return thumb(obj.image)


@admin.register(Partner)
class PartnerAdmin(OrderableAdmin):
    list_display = ("logo_thumb", "name", "category", "website", "order", "is_active")
    list_display_links = ("name",)
    list_filter = ("category", "is_active")
    search_fields = ("name",)

    @display(description="")
    def logo_thumb(self, obj):
        return thumb(obj.logo)


@admin.register(TeamMember)
class TeamMemberAdmin(OrderableAdmin):
    list_display = ("photo_thumb", "name", "role", "order", "is_active")
    list_display_links = ("name",)
    search_fields = ("name", "role")

    @display(description="")
    def photo_thumb(self, obj):
        return thumb(obj.photo, 40, "50%")


@admin.register(Testimonial)
class TestimonialAdmin(OrderableAdmin):
    list_display = ("name", "role", "short_quote", "order", "is_active")
    search_fields = ("name", "quote")

    @display(description="Quote")
    def short_quote(self, obj):
        return (obj.quote[:80] + "…") if len(obj.quote) > 80 else obj.quote


@admin.register(FAQ)
class FAQAdmin(OrderableAdmin):
    list_display = ("question", "category", "show_on_home", "order", "is_active")
    list_editable = ("category", "show_on_home", "order", "is_active")
    list_filter = ("category", "show_on_home", "is_active")
    search_fields = ("question", "answer")
    rich_fields = ("answer",)


# ---------------------------------------------------------------------------
# News
# ---------------------------------------------------------------------------

@admin.register(Category)
class CategoryAdmin(BaseAdmin):
    list_display = ("name", "slug", "post_count")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)

    @display(description="Articles")
    def post_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(BaseAdmin):
    list_display = ("cover_thumb", "post_title", "category", "status_badge", "is_featured", "published_at")
    list_display_links = ("post_title",)
    list_filter = ("status", "category", "is_featured")
    list_filter_submit = True
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "published_at"
    list_select_related = ("category",)
    rich_fields = ("body",)
    actions = ["make_published", "make_draft"]
    fieldsets = (
        ("Article", {
            "classes": ["tab"],
            "fields": ("title", "slug", ("category", "author_name"), "excerpt", "body"),
        }),
        ("Image", {"classes": ["tab"], "fields": ("cover_image", "cover_image_alt")}),
        ("Publishing", {"classes": ["tab"], "fields": (("status", "is_featured"), "published_at")}),
        SEO_FIELDSET,
    )

    @display(description="")
    def cover_thumb(self, obj):
        return thumb(obj.cover_image, 56)

    @display(description="Title", header=True)
    def post_title(self, obj):
        return obj.title, obj.excerpt[:70] if obj.excerpt else ""

    @display(description="Status", label={"Published": "success", "Draft": "warning", "Scheduled": "info"})
    def status_badge(self, obj):
        if obj.status == Post.PUBLISHED and obj.published_at > timezone.now():
            return "Scheduled"
        return obj.get_status_display()

    @display(description="Preview")
    def cover_preview(self, obj):
        return preview(obj.cover_image)

    @action(description="Publish selected articles")
    def make_published(self, request, queryset):
        n = queryset.update(status=Post.PUBLISHED)
        messages.success(request, f"{n} article(s) published.")

    @action(description="Move selected to draft")
    def make_draft(self, request, queryset):
        n = queryset.update(status=Post.DRAFT)
        messages.success(request, f"{n} article(s) moved to draft.")


# ---------------------------------------------------------------------------
# Inbox
# ---------------------------------------------------------------------------

@admin.register(ContactMessage)
class ContactMessageAdmin(BaseAdmin):
    list_display = ("sender", "topic", "country", "status_badge", "created_at")
    list_filter = ("status", "topic", "created_at")
    list_filter_submit = True
    search_fields = ("name", "email", "organization", "message")
    date_hierarchy = "created_at"
    readonly_fields = ("name", "email", "phone", "organization", "country", "topic", "message", "ip_address",
                       "created_at", "reply_link")
    fieldsets = (
        ("Message", {"fields": (("name", "email"), ("phone", "organization", "country"), "topic", "message",
                                "reply_link", "created_at")}),
        ("Follow-up", {"fields": ("status", "internal_notes")}),
    )
    actions = ["mark_in_progress", "mark_closed", "export_csv"]

    @display(description="From", header=True)
    def sender(self, obj):
        return obj.name, obj.email

    @display(description="Status", label={"New": "danger", "In progress": "warning", "Closed": "success"})
    def status_badge(self, obj):
        return obj.get_status_display()

    @display(description="Reply")
    def reply_link(self, obj):
        return format_html('<a href="mailto:{}?subject=Re: your message to Saleysan" style="color:#1c56eb">'
                           'Reply by email ↗</a>', obj.email)

    def has_add_permission(self, request):
        return False

    @action(description="Mark as in progress")
    def mark_in_progress(self, request, queryset):
        queryset.update(status="in_progress")

    @action(description="Mark as closed")
    def mark_closed(self, request, queryset):
        queryset.update(status="closed")

    @action(description="Export selected to CSV")
    def export_csv(self, request, queryset):
        import csv
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="contact-messages.csv"'
        w = csv.writer(resp)
        w.writerow(["Date", "Name", "Email", "Phone", "Organization", "Country", "Topic", "Status", "Message"])
        for m in queryset:
            w.writerow([m.created_at.isoformat(), m.name, m.email, m.phone, m.organization, m.country,
                        m.get_topic_display(), m.get_status_display(), m.message])
        return resp


@admin.register(Subscriber)
class SubscriberAdmin(BaseAdmin):
    list_display = ("email", "is_active", "created_at")
    list_editable = ("is_active",)
    list_filter = ("is_active",)
    search_fields = ("email",)
    actions = ["export_csv"]

    @action(description="Export selected to CSV")
    def export_csv(self, request, queryset):
        import csv
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="subscribers.csv"'
        w = csv.writer(resp)
        w.writerow(["Email", "Active", "Subscribed"])
        for s in queryset:
            w.writerow([s.email, s.is_active, s.created_at.isoformat()])
        return resp
