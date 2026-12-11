from django.core.cache import cache
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

# ---------------------------------------------------------------------------
# Shared building blocks
# ---------------------------------------------------------------------------

ICON_CHOICES = [
    ("globe", "Globe"),
    ("phone", "Basic phone"),
    ("signal", "Signal / network"),
    ("shield", "Shield / security"),
    ("link", "Link / interoperability"),
    ("chip", "Chip / technology"),
    ("book", "Book / education"),
    ("scale", "Scale / regulation"),
    ("users", "Users / people"),
    ("wallet", "Wallet / mobile money"),
    ("send", "Send / transfer"),
    ("coins", "Coins / payments"),
    ("blocks", "Blocks / blockchain"),
    ("id", "ID card / identity"),
    ("lock", "Lock"),
    ("bolt", "Lightning / fast"),
    ("chart", "Chart / growth"),
    ("handshake", "Handshake / partners"),
    ("bank", "Bank"),
    ("receipt", "Receipt / bills"),
]


class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Orderable(models.Model):
    order = models.PositiveIntegerField(default=0, db_index=True, help_text="Lower numbers show first.")
    is_active = models.BooleanField("Visible on site", default=True)

    class Meta:
        abstract = True
        ordering = ["order", "id"]


class SEOFields(models.Model):
    meta_title = models.CharField(
        max_length=70, blank=True,
        help_text="Shown in Google results and the browser tab. Aim for 50–60 characters. Leave blank to use the page title.",
    )
    meta_description = models.CharField(
        max_length=170, blank=True,
        help_text="Snippet shown under the title in search results. Aim for 120–160 characters.",
    )
    og_image = models.ImageField(
        "Social share image", upload_to="seo/", blank=True,
        help_text="Image shown when the page is shared on social media (ideal 1200×630).",
    )
    noindex = models.BooleanField(
        "Hide from search engines", default=False,
        help_text="Adds a noindex tag and removes the page from the sitemap.",
    )

    class Meta:
        abstract = True


# ---------------------------------------------------------------------------
# Global site settings (singleton)
# ---------------------------------------------------------------------------

class SiteSettings(TimeStamped):
    CACHE_KEY = "core.site_settings"

    # Brand
    site_name = models.CharField(max_length=80, default="Saleysan")
    tagline = models.CharField(max_length=160, default="Cross-border money, on any phone.")
    logo = models.ImageField(upload_to="brand/", blank=True, help_text="Main logo (transparent PNG or SVG works best).")
    favicon = models.ImageField(upload_to="brand/", blank=True, help_text="Square image, at least 256×256.")

    # Company statements
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    ussd_code = models.CharField("USSD short code", max_length=30, blank=True, default="*000#",
                                 help_text="Short code shown across the site, e.g. *123#.")

    # Contact details
    email = models.EmailField(blank=True, default="hello@saleysan.example")
    support_email = models.EmailField(blank=True, default="support@saleysan.example")
    partnerships_email = models.EmailField(blank=True, default="partners@saleysan.example")
    phone = models.CharField(max_length=40, blank=True, default="+000 000 000 000")
    whatsapp = models.CharField(max_length=40, blank=True, help_text="Number in international format, digits only, e.g. 254700000000.")
    address = models.TextField(blank=True, default="Head office address\nCity, Country")
    office_hours = models.CharField(max_length=120, blank=True, default="Mon – Fri, 9:00 – 17:00")
    map_embed_url = models.URLField(blank=True, max_length=800, help_text="Google Maps 'embed' URL (src of the iframe).")
    notification_email = models.EmailField(
        blank=True, help_text="New contact-form messages are emailed here (leave blank to disable).")

    # Social
    linkedin_url = models.URLField("LinkedIn", blank=True)
    x_url = models.URLField("X / Twitter", blank=True)
    facebook_url = models.URLField("Facebook", blank=True)
    instagram_url = models.URLField("Instagram", blank=True)
    youtube_url = models.URLField("YouTube", blank=True)

    # Header & footer
    header_cta_text = models.CharField("Header button text", max_length=40, default="Partner with us")
    header_cta_url = models.CharField("Header button link", max_length=200, default="/contact/")
    announcement_active = models.BooleanField("Show announcement bar", default=False)
    announcement_text = models.CharField(max_length=200, blank=True)
    announcement_url = models.CharField(max_length=200, blank=True)
    footer_about = models.TextField(blank=True)
    copyright_text = models.CharField(max_length=160, blank=True, default="Saleysan. All rights reserved.")
    newsletter_enabled = models.BooleanField("Show newsletter sign-up in footer", default=True)

    # SEO defaults
    default_meta_title_suffix = models.CharField(max_length=60, default=" | Saleysan",
                                                 help_text="Appended to every page title, e.g. ' | Saleysan'.")
    default_meta_description = models.CharField(max_length=170, blank=True)
    default_og_image = models.ImageField("Default social share image", upload_to="seo/", blank=True)
    twitter_handle = models.CharField(max_length=40, blank=True, help_text="Without @.")
    google_site_verification = models.CharField(max_length=120, blank=True)
    google_analytics_id = models.CharField("Google Analytics ID", max_length=40, blank=True, help_text="e.g. G-XXXXXXX")
    extra_head_html = models.TextField(
        blank=True, help_text="Advanced: raw HTML injected into <head> (tracking pixels, etc.). Use with care.")

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)
        cache.delete(self.CACHE_KEY)

    def delete(self, *args, **kwargs):
        pass  # never delete the singleton

    @classmethod
    def load(cls):
        obj = cache.get(cls.CACHE_KEY)
        if obj is None:
            obj, _ = cls.objects.get_or_create(pk=1)
            cache.set(cls.CACHE_KEY, obj, 300)
        return obj

    @property
    def social_links(self):
        links = [
            ("linkedin", "LinkedIn", self.linkedin_url),
            ("x", "X", self.x_url),
            ("facebook", "Facebook", self.facebook_url),
            ("instagram", "Instagram", self.instagram_url),
            ("youtube", "YouTube", self.youtube_url),
        ]
        return [(k, label, url) for k, label, url in links if url]


# ---------------------------------------------------------------------------
# Fixed site pages (hero + intro + CTA + SEO)
# ---------------------------------------------------------------------------

class Page(SEOFields, TimeStamped):
    HOME, ABOUT, HOW, SOLUTIONS, ROADMAP, NEWS, FAQ, CONTACT = (
        "home", "about", "how-it-works", "solutions", "roadmap", "news", "faq", "contact")
    KEY_CHOICES = [
        (HOME, "Home"), (ABOUT, "About"), (HOW, "How it works"), (SOLUTIONS, "Solutions"),
        (ROADMAP, "Roadmap"), (NEWS, "News"), (FAQ, "FAQ"), (CONTACT, "Contact"),
    ]
    URL_NAMES = {
        HOME: "core:home", ABOUT: "core:about", HOW: "core:how_it_works", SOLUTIONS: "core:solutions",
        ROADMAP: "core:roadmap", NEWS: "core:news", FAQ: "core:faq", CONTACT: "core:contact",
    }

    key = models.CharField(max_length=30, choices=KEY_CHOICES, unique=True)
    nav_label = models.CharField("Menu label", max_length=40)
    show_in_menu = models.BooleanField(default=True)
    menu_order = models.PositiveIntegerField(default=0)

    hero_eyebrow = models.CharField("Hero small label", max_length=80, blank=True)
    hero_title = models.CharField(max_length=160)
    hero_subtitle = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="pages/", blank=True)
    hero_image_alt = models.CharField(max_length=160, blank=True, help_text="Describe the image for accessibility & SEO.")
    hero_primary_text = models.CharField("Hero button 1 text", max_length=40, blank=True)
    hero_primary_url = models.CharField("Hero button 1 link", max_length=200, blank=True)
    hero_secondary_text = models.CharField("Hero button 2 text", max_length=40, blank=True)
    hero_secondary_url = models.CharField("Hero button 2 link", max_length=200, blank=True)

    intro_heading = models.CharField(max_length=160, blank=True)
    intro_body = models.TextField(blank=True, help_text="Rich text introduction shown below the hero.")
    intro_image = models.ImageField(upload_to="pages/", blank=True)
    intro_image_alt = models.CharField(max_length=160, blank=True)

    cta_title = models.CharField("Call-to-action title", max_length=160, blank=True)
    cta_text = models.TextField("Call-to-action text", blank=True)
    cta_button_text = models.CharField(max_length=40, blank=True)
    cta_button_url = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["menu_order", "id"]
        verbose_name = "Page"
        verbose_name_plural = "Pages & SEO"

    def __str__(self):
        return self.get_key_display()

    def get_absolute_url(self):
        return reverse(self.URL_NAMES[self.key])


class CustomPage(SEOFields, TimeStamped):
    """Free-form pages (privacy policy, terms, careers...). Served at /p/<slug>/."""
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    subtitle = models.CharField(max_length=240, blank=True)
    body = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="pages/", blank=True)
    is_published = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Custom page"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:160]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:custom_page", kwargs={"slug": self.slug})


# ---------------------------------------------------------------------------
# Repeatable content blocks
# ---------------------------------------------------------------------------

class Stat(Orderable):
    value = models.CharField(max_length=30, help_text="e.g. 5M+")
    label = models.CharField(max_length=80)

    class Meta(Orderable.Meta):
        verbose_name = "Hero stat"

    def __str__(self):
        return f"{self.value} – {self.label}"


class Pillar(Orderable):
    title = models.CharField(max_length=80)
    objective = models.TextField()
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="globe")
    show_on_home = models.BooleanField(default=True)

    class Meta(Orderable.Meta):
        verbose_name = "Strategic pillar"

    def __str__(self):
        return self.title


class Step(Orderable):
    title = models.CharField(max_length=80)
    description = models.TextField()
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="phone")
    phone_screen = models.TextField(
        "Phone screen text", blank=True,
        help_text="Text shown on the mock phone for this step (one line per row).")

    class Meta(Orderable.Meta):
        verbose_name = "How-it-works step"

    def __str__(self):
        return self.title


class Service(Orderable):
    AUDIENCE_CHOICES = [
        ("people", "For people & families"),
        ("business", "For partners & businesses"),
    ]
    title = models.CharField(max_length=80)
    summary = models.TextField()
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default="send")
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default="people")
    show_on_home = models.BooleanField(default=True)

    class Meta(Orderable.Meta):
        verbose_name = "Service"

    def __str__(self):
        return self.title


class Phase(Orderable):
    STATUS_CHOICES = [("now", "In progress"), ("next", "Up next"), ("future", "Future")]
    number = models.PositiveSmallIntegerField(default=1)
    title = models.CharField(max_length=120)
    timeframe = models.CharField(max_length=40, help_text="e.g. Now, Mid-term, Long-term")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="future")
    goal = models.TextField()
    image = models.ImageField(upload_to="roadmap/", blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "Roadmap phase"

    def __str__(self):
        return f"Phase {self.number}: {self.title}"


class PhaseItem(models.Model):
    phase = models.ForeignKey(Phase, on_delete=models.CASCADE, related_name="items")
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Deliverable"

    def __str__(self):
        return self.text[:60]


class Market(Orderable):
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    countries = models.CharField(max_length=240, blank=True, help_text="Comma separated, e.g. Kenya, Nigeria, Ghana")
    image = models.ImageField(upload_to="markets/", blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "Market"

    def __str__(self):
        return self.name

    @property
    def country_list(self):
        return [c.strip() for c in self.countries.split(",") if c.strip()]


class Partner(Orderable):
    CATEGORY_CHOICES = [
        ("mno", "Mobile network operator"),
        ("mobile_money", "Mobile money provider"),
        ("financial", "Financial institution"),
        ("regulator", "Regulator / public sector"),
        ("technology", "Technology partner"),
    ]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="mno")
    logo = models.ImageField(upload_to="partners/", blank=True)
    website = models.URLField(blank=True)
    description = models.CharField(max_length=200, blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "Partner"

    def __str__(self):
        return self.name


class TeamMember(Orderable):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="team/", blank=True)
    linkedin_url = models.URLField(blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "Team member"

    def __str__(self):
        return self.name

    @property
    def initials(self):
        return "".join(p[0] for p in self.name.split()[:2]).upper()


class Testimonial(Orderable):
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=120, blank=True, help_text="e.g. Trader, Nairobi")
    quote = models.TextField()
    photo = models.ImageField(upload_to="testimonials/", blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "Testimonial"

    def __str__(self):
        return self.name


class FAQ(Orderable):
    CATEGORY_CHOICES = [
        ("general", "General"),
        ("users", "Using Saleysan"),
        ("security", "Security & compliance"),
        ("partners", "Partners"),
    ]
    question = models.CharField(max_length=240)
    answer = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="general")
    show_on_home = models.BooleanField(default=False)

    class Meta(Orderable.Meta):
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


# ---------------------------------------------------------------------------
# News / insights
# ---------------------------------------------------------------------------

class Category(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    description = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:news_category", kwargs={"slug": self.slug})


class PublishedPostManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status=Post.PUBLISHED, published_at__lte=timezone.now())


class Post(SEOFields, TimeStamped):
    DRAFT, PUBLISHED = "draft", "published"
    STATUS_CHOICES = [(DRAFT, "Draft"), (PUBLISHED, "Published")]

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="posts")
    author_name = models.CharField(max_length=100, blank=True, default="Saleysan Team")
    excerpt = models.TextField(max_length=400, blank=True, help_text="Short summary for cards and search results.")
    body = models.TextField()
    cover_image = models.ImageField(upload_to="news/", blank=True)
    cover_image_alt = models.CharField(max_length=160, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=DRAFT, db_index=True)
    is_featured = models.BooleanField(default=False)
    published_at = models.DateTimeField(default=timezone.now, db_index=True)

    objects = models.Manager()
    published = PublishedPostManager()

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "Article"

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:200]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:news_detail", kwargs={"slug": self.slug})

    @property
    def is_live(self):
        return self.status == self.PUBLISHED and self.published_at <= timezone.now()

    @property
    def reading_minutes(self):
        import re
        words = len(re.sub(r"<[^>]+>", " ", self.body).split())
        return max(1, round(words / 220))


# ---------------------------------------------------------------------------
# Inbound: contact messages & newsletter
# ---------------------------------------------------------------------------

class ContactMessage(models.Model):
    TOPIC_CHOICES = [
        ("general", "General enquiry"),
        ("partnership", "Partnership (MNO / mobile money / bank)"),
        ("support", "User support"),
        ("media", "Press & media"),
        ("investors", "Investors"),
    ]
    STATUS_CHOICES = [("new", "New"), ("in_progress", "In progress"), ("closed", "Closed")]

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    organization = models.CharField(max_length=160, blank=True)
    country = models.CharField(max_length=80, blank=True)
    topic = models.CharField(max_length=20, choices=TOPIC_CHOICES, default="general")
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new", db_index=True)
    internal_notes = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact message"

    def __str__(self):
        return f"{self.name} – {self.get_topic_display()}"


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Newsletter subscriber"

    def __str__(self):
        return self.email
