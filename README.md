# Saleysan website

A multi-page Django site for Saleysan (cross-border USSD fintech). Nearly every piece of content (text, images, contacts, SEO) is edited in a modern admin dashboard built with [Unfold](https://unfoldadmin.com).

## Pages

| URL | Page | Main content edited in |
|---|---|---|
| `/` | Home | Pages & SEO → Home, plus stats, services, steps, pillars, phases, markets, partners, FAQs, articles |
| `/about/` | About | Pages → About, Site settings (mission/vision), Pillars, Team members |
| `/how-it-works/` | How it works | Pages → How it works, How-it-works steps (incl. phone-screen text) |
| `/solutions/` | Solutions | Pages → Solutions, Services, Markets, Partners, Testimonials |
| `/roadmap/` | Roadmap | Pages → Roadmap, Roadmap phases (+ deliverables), Pillars |
| `/news/` and `/news/<slug>/` | News & articles | Articles, Categories |
| `/faq/` | FAQ | FAQs (grouped by category) |
| `/contact/` | Contact + form | Pages → Contact, Site settings (contacts); form submissions → Contact messages |
| `/p/<slug>/` | Custom/legal pages | Custom / legal pages (Privacy, Terms, anything else) |

## Admin dashboard (`/admin/`)

* **Dashboard**: unread messages, articles, subscribers, SEO readiness, a 14-day message chart, recent activity and quick actions.
* **Site settings & contacts**: logo, favicon, USSD code, mission/vision, emails, phone, WhatsApp, address, map, social links, header button, announcement bar, footer text, newsletter toggle, default SEO, Google Analytics and Search Console verification.
* **Pages & SEO**: hero text, images and buttons, intro (rich text), call-to-action, menu label/order/visibility, meta title, description, share image and noindex for each page.
* **Content blocks**: stats, pillars, steps, services, roadmap phases, markets, partners, team, testimonials and FAQs, all with order and visibility toggles editable from the list.
* **Articles**: rich-text editor, cover image, categories, draft/published/scheduled, featured, per-article SEO, bulk publish/unpublish.
* **Inbox**: contact messages with status tracking, internal notes, reply link and CSV export. Newsletter subscribers can also be exported to CSV.
* Light and dark mode, global search (Ctrl+K), change history on every record.

Changes go live as soon as you save.

## SEO features

* Per-page `<title>`, meta description, canonical URL, robots (noindex) and Open Graph/Twitter cards, all editable in the admin
* `sitemap.xml` (pages, articles, categories, legal pages) and `robots.txt`
* JSON-LD structured data: Organization + WebSite on every page, BreadcrumbList, FAQPage, HowTo, NewsArticle, ContactPage
* Semantic HTML, alt-text fields on images, lazy-loaded images, clean URLs, gzip, fast static serving via WhiteNoise

## Run locally (Windows / PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py seed_content
.venv\Scripts\python manage.py createsuperuser
.venv\Scripts\python manage.py runserver
```

Open http://127.0.0.1:8000 and http://127.0.0.1:8000/admin/.

`seed_content` loads the content from the mission/vision deck and placeholder contacts. Running it again only fills empty tables. `--reset` wipes the content and reseeds it (messages, subscribers and users are kept).

## Deploying to a Hostinger VPS

Hostinger only runs Python/Django on its **VPS** plans (not Web or Cloud hosting). The `deploy/` folder sets up
nginx + gunicorn + free HTTPS (Let's Encrypt) on a fresh Ubuntu VPS with one script.

1. **Get a VPS** in hPanel. Choose the **Ubuntu 24.04** template (plain OS, no control panel). KVM 1 is enough to start.
   Note the server's IP address and root password.
2. **Point your domain** at the VPS: in hPanel → Domains → DNS, set an `A` record for `@` and one for `www` to the VPS IP.
   DNS can take from a few minutes to a few hours to update.
3. **Connect** from PowerShell (or the browser terminal in hPanel): `ssh root@YOUR_SERVER_IP`
4. **Run the setup script** (replace the domain and email):
   ```
   curl -fsSL https://raw.githubusercontent.com/AdnanUmmer/Project_Saleysan/main/deploy/setup.sh -o setup.sh
   bash setup.sh yourdomain.com you@example.com
   ```
   No domain yet? Run `bash setup.sh` and the site is served on `http://YOUR_SERVER_IP`; run it again with the domain later.
   The script installs everything, creates `/srv/saleysan/app/.env` with a random secret key, loads the starter content,
   and gets the HTTPS certificate.
5. **Create your admin login** (the command is printed at the end of the script):
   ```
   sudo -u saleysan -H bash -c 'cd /srv/saleysan/app && .venv/bin/python manage.py createsuperuser'
   ```

**Updating the live site** after you push changes to GitHub:
```
bash /srv/saleysan/app/deploy/update.sh
```

**Useful commands on the server**
- Logs: `journalctl -u saleysan -f`
- Restart: `systemctl restart saleysan`
- Settings (email, domains): edit `/srv/saleysan/app/.env` (see `.env.example`), then restart.
- Back up: the database is `/srv/saleysan/app/db.sqlite3`, uploads are in `/srv/saleysan/app/media/`.
  Hostinger VPS also has snapshots and weekly backups in hPanel.

If the GitHub repository is **private**, the server can't download it anonymously: either make the repo public, or
clone with a GitHub personal access token: `REPO=https://<token>@github.com/AdnanUmmer/Project_Saleysan.git bash setup.sh ...`.

After going live, submit `https://<domain>/sitemap.xml` in Google Search Console and fill in the verification code and
Analytics ID under **Site settings → SEO defaults**.

## Placeholders to replace

All of these are in the admin:

* Contacts: emails (`*.example`), phone, address and USSD code (`*000#`) under **Site settings**
* Social links (empty, so the icons are hidden)
* Team members (seeded as hidden placeholders; add photos and bios, then tick **Visible on site**)
* Privacy policy and Terms of use text under **Custom / legal pages**
* The 3 starter articles, which are based on the deck; edit or replace them
* Partners list: M-Pesa, MTN, Airtel and EcoCash appear as *integration targets* from the roadmap, not confirmed partners. Adjust before launch.

## Image credits

Starter photos are from [Unsplash](https://unsplash.com/license) (free for commercial use). Replace them any time in the admin.

| File | Source |
|---|---|
| hero-woman-phone.jpg | https://unsplash.com/photos/woman-standing-while-holding-black-phone (photo-1530698060343) |
| market-africa.jpg | images.unsplash.com/photo-1734255026082 |
| market-south-asia.jpg | images.unsplash.com/photo-1728364283053 |
| market-latin-america.jpg | images.unsplash.com/photo-1674290843805 |
