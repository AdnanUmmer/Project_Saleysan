"""
Load starter content (from the Saleysan mission/vision deck) into the database.

    python manage.py seed_content            # only fills empty tables
    python manage.py seed_content --reset    # wipes content tables first (keeps messages/subscribers/users)

Everything created here can be edited in the admin.
"""
from datetime import timedelta
from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core.models import (
    FAQ, Category, CustomPage, Market, Page, Partner, Phase, PhaseItem, Pillar, Post, Service, SiteSettings,
    Stat, Step, TeamMember,
)

ASSETS = Path(__file__).resolve().parents[2] / "seed_assets"


def attach(instance, field, filename):
    path = ASSETS / filename
    if path.exists() and not getattr(instance, field):
        with path.open("rb") as fh:
            getattr(instance, field).save(filename, File(fh), save=False)


MISSION = ("To democratize cross-border financial access by delivering simple, secure, and affordable USSD-based "
           "financial services to underserved populations—without the need for internet or smartphones.")
VISION = ("To be the leading FinTech bridge between traditional mobile networks and next-generation digital finance, "
          "by unifying USSD, mobile money, and blockchain into one seamless, borderless financial ecosystem.")

PAGES = [
    dict(key="home", nav_label="Home", show_in_menu=False, menu_order=0,
         hero_eyebrow="Cross-border fintech for everyone",
         hero_title="Cross-border money for *every* phone.",
         hero_subtitle="Saleysan lets people send and receive money between countries by dialing a short code. "
                       "No smartphone, no data bundle, no bank branch.",
         hero_image_alt="Young woman checking a message on her phone in a café doorway",
         hero_primary_text="Try the demo", hero_primary_url="#demo",
         hero_secondary_text="Partner with us", hero_secondary_url="/contact/?topic=partnership",
         intro_heading="Mobile money is everywhere. *Borders* still aren't.",
         intro_body="<p>Across Africa, South Asia and Latin America, people pay, save and get paid on their phones every "
                    "day. The moment money has to cross a border, that breaks: suddenly you need a smartphone, data, "
                    "a bank account and patience for high fees.</p><p>Saleysan rebuilds that journey on USSD, the menu "
                    "system already built into every GSM phone.</p>",
         cta_title="Bring cross-border USSD to *your* network.",
         cta_text="Mobile network operators, mobile money providers and financial institutions — we'd love to talk.",
         cta_button_text="Start a conversation", cta_button_url="/contact/?topic=partnership",
         meta_title="Saleysan – Cross-border money transfers via USSD, no internet needed",
         meta_description="Saleysan delivers simple, secure and affordable cross-border financial services over USSD — "
                          "for anyone with a mobile phone, no smartphone or internet required."),
    dict(key="about", nav_label="About", menu_order=1, hero_eyebrow="About Saleysan",
         hero_title="Bridging mobile networks and next-generation finance",
         hero_subtitle="We're building the rails that let anyone, anywhere, move money across borders — starting "
                       "with the most universal technology on earth: the basic mobile phone.",
         intro_heading="Who we are",
         intro_body="<p>Saleysan is a FinTech company focused on one problem: <strong>cross-border financial services are "
                    "out of reach for low-tech users</strong>. Mobile money is common across Africa, South Asia and Latin "
                    "America, but moving value between countries still requires internet access, smartphones or a bank "
                    "account.</p><p>We unify <strong>USSD, mobile money and blockchain</strong> into one seamless, borderless "
                    "ecosystem — working hand-in-hand with mobile network operators, financial companies and regulators.</p>",
         cta_title="Want to work with us?", cta_text="We're looking for partners, talent and investors who share our mission.",
         cta_button_text="Get in touch", cta_button_url="/contact/",
         meta_title="About Saleysan – Our mission, vision and strategy",
         meta_description="Learn about Saleysan's mission to democratize cross-border financial access through USSD, "
                          "mobile money and blockchain."),
    dict(key="how-it-works", nav_label="How it works", menu_order=2, hero_eyebrow="How it works",
         hero_title="Cross-border transfers in a few keypresses",
         hero_subtitle="No app to download. No data bundle. Just dial the Saleysan short code on any mobile phone.",
         hero_primary_text="Read the FAQ", hero_primary_url="/faq/",
         intro_heading="Designed for every phone",
         intro_body="<p>USSD is the menu system built into every GSM phone — the same one people use to check airtime. "
                    "Saleysan uses it to let users send and receive money across borders, with light KYC built into the "
                    "flow and confirmations by SMS.</p>",
         cta_title="Ready when you are", cta_text="Partner with Saleysan to bring cross-border USSD payments to your subscribers.",
         cta_button_text="Become a partner", cta_button_url="/contact/?topic=partnership",
         meta_title="How Saleysan works – USSD cross-border payments step by step",
         meta_description="See how Saleysan lets anyone send and receive money across borders by dialing a USSD short "
                          "code — no smartphone or internet needed."),
    dict(key="solutions", nav_label="Solutions", menu_order=3, hero_eyebrow="Solutions",
         hero_title="One platform for people, operators and partners",
         hero_subtitle="Saleysan connects users, mobile network operators, mobile money wallets and financial "
                       "institutions across borders.",
         hero_primary_text="For partners", hero_primary_url="#partners",
         hero_secondary_text="Focus markets", hero_secondary_url="#markets",
         cta_title="Bring Saleysan to your network",
         cta_text="Integrate directly with our USSD infrastructure and open cross-border corridors for your customers.",
         cta_button_text="Talk to our team", cta_button_url="/contact/?topic=partnership",
         meta_title="Solutions – Cross-border USSD payments for people & partners | Saleysan",
         meta_description="Cross-border transfers, mobile money interoperability and compliance-ready USSD "
                          "infrastructure for MNOs, wallets and financial institutions."),
    dict(key="roadmap", nav_label="Roadmap", menu_order=4, hero_eyebrow="Strategic framework",
         hero_title="Our roadmap to a borderless financial ecosystem",
         hero_subtitle="Three phases — from cross-border USSD infrastructure today to a blockchain-powered back-end tomorrow.",
         cta_title="Help shape what comes next",
         cta_text="Partners who join early help define corridors, integrations and standards.",
         cta_button_text="Join us", cta_button_url="/contact/?topic=partnership",
         meta_title="Saleysan roadmap – USSD, mobile money and blockchain",
         meta_description="Saleysan's three-phase strategy: cross-border USSD infrastructure, mobile money network "
                          "integration and a blockchain-powered back-end."),
    dict(key="news", nav_label="News", menu_order=5, hero_eyebrow="News & insights",
         hero_title="Insights on inclusive, borderless finance",
         hero_subtitle="Company updates, partnerships and perspectives on USSD, mobile money and digital finance.",
         meta_title="News & insights – Saleysan",
         meta_description="Company news, partnership announcements and insights on USSD, mobile money and "
                          "cross-border financial inclusion from Saleysan."),
    dict(key="faq", nav_label="FAQ", menu_order=6, hero_eyebrow="Help centre",
         hero_title="Frequently asked questions",
         hero_subtitle="Everything you need to know about using Saleysan and partnering with us.",
         meta_title="FAQ – Saleysan USSD cross-border payments",
         meta_description="Answers to common questions about Saleysan: how USSD transfers work, security, fees, "
                          "supported countries and partnerships."),
    dict(key="contact", nav_label="Contact", menu_order=7, hero_eyebrow="Contact",
         hero_title="Let's talk",
         hero_subtitle="Questions, partnerships, press or support — our team is here to help.",
         intro_heading="We'd love to hear from you",
         intro_body="<p>Whether you're a mobile network operator, a mobile money provider, a financial institution or "
                    "a regulator, reach out and we'll connect you with the right person.</p>",
         meta_title="Contact Saleysan – Partnerships, support & press",
         meta_description="Get in touch with Saleysan about partnerships, user support, media or investment."),
]

STATS = [("0 MB", "Data needed to send money"), ("10+", "Countries targeted"), ("5M", "Unbanked users we aim to reach"),
         ("3", "Phase strategic roadmap")]

PILLARS = [
    ("Accessibility First", "Reach 5 million unbanked or underbanked users via USSD across 10+ countries.", "phone"),
    ("Platform Interoperability", "Enable seamless value flow across telco and mobile money platforms.", "link"),
    ("Future-Proof Tech", "Build a blockchain-ready infrastructure to onboard partners and scale globally.", "blocks"),
    ("Regulatory Alignment", "Proactively work with central banks and telecom regulators in each jurisdiction.", "scale"),
    ("Financial Literacy", "Educate users with interactive USSD-based guides and multilingual support.", "book"),
]

STEPS = [
    ("Dial the short code", "Open the dialer on any mobile phone and dial the Saleysan USSD code. The menu appears "
     "instantly — no app, no internet and no smartphone required.", "phone",
     "Saleysan {code}\n1. Send money abroad\n2. Receive money\n3. Wallet & bills\n4. Help"),
    ("Enter the recipient", "Choose who you're sending to and where. First-time users complete a short, light KYC "
     "step right inside the USSD menu.", "users",
     "Send money abroad\nRecipient number:\n+XXX XXX XXX XXX\n1. Confirm  0. Back"),
    ("Confirm amount & PIN", "See the amount and fees up front, then confirm with your secret PIN. Your money moves "
     "over secure, regulated rails.", "lock",
     "Amount: 50.00\nFee shown upfront\nEnter PIN: ****\n1. Send"),
    ("Money delivered", "The recipient gets their funds and both sides receive an SMS confirmation with a reference "
     "number.", "bolt",
     "Success!\nTransfer sent.\nRef: SY-000123\nSMS receipt sent"),
]

SERVICES = [
    ("Cross-border transfers", "Send money to family and business contacts in other countries, straight from a USSD menu.", "send", "people"),
    ("Receive from abroad", "Get money from relatives and customers abroad, with SMS confirmation the moment it lands.", "wallet", "people"),
    ("Cash in & cash out", "Move funds between Saleysan and your local mobile money wallet across borders.", "coins", "people"),
    ("Bills & top-ups", "Pay bills and top up wallets or airtime in other countries without leaving the menu.", "receipt", "people"),
    ("Light, safe onboarding", "Simple KYC steps built into USSD, so getting started takes minutes — not a branch visit.", "id", "people"),
    ("Learn as you go", "Interactive USSD guides with multilingual support to build financial confidence.", "book", "people"),
    ("MNO integration", "Integrate Saleysan directly into your network infrastructure and open new cross-border revenue for your subscribers.", "signal", "business"),
    ("Mobile money connectivity", "Connect wallets across borders through one integration and increase liquidity and local access.", "link", "business"),
    ("Compliance by design", "Embedded KYC/AML steps and proactive work with central banks and telecom regulators.", "shield", "business"),
    ("Blockchain-ready settlement", "A roadmap to transparent ledgers, programmable remittances and stablecoin settlement.", "blocks", "business"),
]

PHASES = [
    (1, "Cross-Border USSD Infrastructure", "Now", "now",
     "Solve the immediate problem of inaccessible cross-border financial services for low-tech users.",
     "",
     ["Build a USSD platform enabling users to send and receive money across borders, with and without internet.",
      "Partner with mobile network operators (MNOs) and financial companies to integrate directly into their infrastructure for wide coverage.",
      "Focus markets: African, South Asian and Latin American countries where mobile money is common but cross-border access is limited.",
      "KYC/AML compliance: embed light KYC steps via USSD and establish regulatory partnerships."]),
    (2, "Integration of Mobile Money Networks", "Mid-term", "next",
     "Enhance liquidity and local access by connecting to existing mobile wallets.",
     "",
     ["Integrate APIs of major mobile money providers (e.g. M-Pesa, MTN, Airtel, EcoCash).",
      "Allow users to cash in/out, pay bills and top up wallets across borders via the USSD platform.",
      "Expand partnerships."]),
    (3, "Blockchain-Powered Back-End", "Long-term", "future",
     "Achieve transparency, security and interoperability at scale.",
     "",
     ["Implement a blockchain ledger for transaction auditing, reducing fraud and enabling programmable remittances (smart contracts).",
      "Introduce tokenized credit systems or stablecoins for cross-border settlements between countries with volatile currencies.",
      "Explore identity management on blockchain (decentralized ID) for users without formal identification."]),
]

MARKETS = [
    ("Africa", "High mobile money adoption, but sending value between neighbouring countries is still costly and fragmented.", "market-africa.jpg"),
    ("South Asia", "Large remittance flows and a huge feature-phone population that deserves simpler cross-border access.", "market-south-asia.jpg"),
    ("Latin America", "Growing mobile wallets and strong cross-border family ties across the region.", "market-latin-america.jpg"),
]

PARTNERS = [
    ("M-Pesa", "mobile_money"), ("MTN Mobile Money", "mobile_money"), ("Airtel Money", "mobile_money"), ("EcoCash", "mobile_money"),
]

FAQS = [
    ("What is Saleysan?", "<p>Saleysan is a FinTech platform that lets people send and receive money across borders "
     "using USSD — the menu you reach by dialing a short code — on any mobile phone, without internet or a smartphone.</p>",
     "general", True),
    ("What is USSD?", "<p>USSD (Unstructured Supplementary Service Data) is a menu system built into every GSM phone. It "
     "works over the mobile network itself, so it doesn't need data, Wi-Fi or an app.</p>", "general", True),
    ("Do I need a smartphone or internet?", "<p>No. Any basic mobile phone works. Just dial the Saleysan short code and "
     "follow the menu.</p>", "users", True),
    ("Which countries are supported?", "<p>We're launching first in selected African, South Asian and Latin American "
     "markets. The list of live corridors will be published here as they open.</p>", "users", False),
    ("How much does it cost?", "<p>Fees are always shown on screen before you confirm a transfer, so there are no "
     "surprises. Pricing depends on the corridor and partner network.</p>", "users", True),
    ("How do I verify my identity?", "<p>First-time users complete a short, light KYC step directly in the USSD menu. "
     "Higher limits may require additional verification in line with local regulations.</p>", "security", False),
    ("Is my money safe?", "<p>Every transaction is protected by your secret PIN and confirmed by SMS. We work with "
     "licensed partners and regulators in each market, and embed KYC/AML checks into the flow.</p>", "security", True),
    ("I'm a mobile network operator — how can we partner?", "<p>We integrate directly into MNO infrastructure. Use the "
     "contact form and choose <em>Partnership</em>, and our team will reach out.</p>", "partners", False),
    ("Can mobile money providers integrate with Saleysan?", "<p>Yes. Connecting mobile money networks is a core part of "
     "our roadmap, enabling cash in/out, bill payments and wallet top-ups across borders.</p>", "partners", False),
    ("What role does blockchain play?", "<p>In our long-term phase we plan a blockchain-powered back-end for transparent "
     "auditing, programmable remittances, stablecoin settlement and decentralized identity.</p>", "partners", False),
]

POSTS = [
    ("Introducing Saleysan: cross-border money for every phone", "Company news",
     "Why we're building cross-border financial services on USSD — and who we're building them for.",
     "<p>Across Africa, South Asia and Latin America, mobile money has changed how people pay, save and get paid. "
     "But the moment money needs to cross a border, the experience breaks: smartphones, data, bank accounts and high "
     "fees suddenly become requirements.</p><h2>Our mission</h2><p>" + MISSION + "</p><h2>What's next</h2>"
     "<p>We're partnering with mobile network operators and financial companies to bring cross-border USSD transfers "
     "to market. Follow this page for updates as new corridors open.</p>", "market-africa.jpg", True),
    ("Why USSD still matters in a smartphone world", "Insights",
     "Feature phones and patchy coverage are still reality for millions. USSD meets people where they are.",
     "<p>Smartphone adoption is rising, but hundreds of millions of people still rely on basic phones, prepaid "
     "airtime and intermittent coverage. USSD works on every GSM handset and doesn't need data.</p><h2>Built-in, "
     "familiar, instant</h2><ul><li>No app download or storage needed</li><li>Works on the cheapest handsets</li>"
     "<li>Session-based and fast — ideal for financial menus</li></ul><p>That's why Saleysan starts with USSD.</p>",
     "hero-woman-phone.jpg", False),
    ("Our roadmap: from USSD rails to a blockchain back-end", "Insights",
     "A look at Saleysan's three-phase strategy for borderless, interoperable finance.",
     "<p>Our strategy runs in three phases.</p><h3>Phase 1 — Cross-border USSD infrastructure</h3><p>Send and receive "
     "money across borders, with light KYC built in, through direct MNO integrations.</p><h3>Phase 2 — Mobile money "
     "integration</h3><p>Connect to major wallets so users can cash in/out, pay bills and top up across borders.</p>"
     "<h3>Phase 3 — Blockchain-powered back-end</h3><p>Transparent auditing, programmable remittances, stablecoin "
     "settlement and decentralized identity.</p>", "market-south-asia.jpg", False),
]

LEGAL = [
    ("Privacy policy", "privacy-policy", "How Saleysan collects, uses and protects your information."),
    ("Terms of use", "terms-of-use", "The terms that apply when you use the Saleysan website and services."),
]


class Command(BaseCommand):
    help = "Seed the database with Saleysan starter content (editable in the admin)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing content before seeding.")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            for m in (Page, Stat, Pillar, Step, Service, PhaseItem, Phase, Market, Partner, FAQ, Post, Category,
                      CustomPage, TeamMember):
                m.objects.all().delete()
            SiteSettings.objects.all().delete()

        # Site settings ------------------------------------------------------
        site = SiteSettings.load()
        if not site.mission:
            site.mission = MISSION
            site.vision = VISION
            site.footer_about = ("Simple, secure and affordable cross-border financial services over USSD — "
                                 "for anyone with a mobile phone.")
            site.default_meta_description = ("Saleysan delivers simple, secure and affordable cross-border financial "
                                             "services over USSD — no smartphone or internet needed.")
        attach(site, "logo", "logo.png")
        attach(site, "favicon", "favicon.png")
        attach(site, "default_og_image", "og-default.jpg")
        site.save()

        # Pages --------------------------------------------------------------
        hero_imgs = {"home": "hero-woman-phone.jpg", "about": "market-africa.jpg",
                     "solutions": "market-latin-america.jpg"}
        for data in PAGES:
            page, created = Page.objects.get_or_create(key=data["key"], defaults=data)
            if created:
                if page.key in hero_imgs:
                    attach(page, "hero_image", hero_imgs[page.key])
                page.save()

        if not Stat.objects.exists():
            Stat.objects.bulk_create([Stat(value=v, label=l, order=i) for i, (v, l) in enumerate(STATS)])
        if not Pillar.objects.exists():
            Pillar.objects.bulk_create([Pillar(title=t, objective=o, icon=ic, order=i) for i, (t, o, ic) in enumerate(PILLARS)])
        if not Step.objects.exists():
            Step.objects.bulk_create([
                Step(title=t, description=d, icon=ic, phone_screen=s.replace("{code}", site.ussd_code or "*000#"), order=i)
                for i, (t, d, ic, s) in enumerate(STEPS)])
        if not Service.objects.exists():
            Service.objects.bulk_create([
                Service(title=t, summary=s, icon=ic, audience=a, order=i, show_on_home=(a == "people"))
                for i, (t, s, ic, a) in enumerate(SERVICES)])
        if not Phase.objects.exists():
            for i, (num, title, tf, status, goal, img, items) in enumerate(PHASES):
                ph = Phase(number=num, title=title, timeframe=tf, status=status, goal=goal, order=i)
                if img:
                    attach(ph, "image", img)
                ph.save()
                PhaseItem.objects.bulk_create([PhaseItem(phase=ph, text=t, order=j) for j, t in enumerate(items)])
        if not Market.objects.exists():
            for i, (name, desc, img) in enumerate(MARKETS):
                m = Market(name=name, description=desc, order=i)
                attach(m, "image", img)
                m.save()
        if not Partner.objects.exists():
            Partner.objects.bulk_create([
                Partner(name=n, category=c, order=i, description="Integration target (roadmap phase 2)")
                for i, (n, c) in enumerate(PARTNERS)])
        if not FAQ.objects.exists():
            FAQ.objects.bulk_create([FAQ(question=q, answer=a, category=c, show_on_home=h, order=i)
                                     for i, (q, a, c, h) in enumerate(FAQS)])
        if not TeamMember.objects.exists():
            for i, role in enumerate(["Founder & CEO", "Chief Technology Officer", "Head of Partnerships", "Head of Compliance"]):
                TeamMember.objects.create(name="Team member name", role=role, order=i, is_active=False,
                                          bio="Placeholder — add a photo and short bio in the admin, then tick 'Visible on site'.")
        if not Post.objects.exists():
            now = timezone.now()
            for i, (title, cat, excerpt, body, img, featured) in enumerate(POSTS):
                category, _ = Category.objects.get_or_create(name=cat)
                p = Post(title=title, category=category, excerpt=excerpt, body=body, status=Post.PUBLISHED,
                         is_featured=featured, published_at=now - timedelta(days=i * 9),
                         cover_image_alt=title, meta_description=excerpt[:160])
                attach(p, "cover_image", img)
                p.save()
        if not CustomPage.objects.exists():
            for i, (title, slug, sub) in enumerate(LEGAL):
                CustomPage.objects.create(
                    title=title, slug=slug, subtitle=sub, order=i,
                    body="<p><strong>Placeholder.</strong> Replace this text with your final legal copy in the admin "
                         "(Custom / legal pages).</p>")

        self.stdout.write(self.style.SUCCESS("Saleysan starter content is ready."))
