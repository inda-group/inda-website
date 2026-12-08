# Working on inda-group.com

## Where things are

- **A page of the website:** `site/src/pages/…/index.astro`. The folder is the address:
  `site/src/pages/services/uat-testing/index.astro` is `inda-group.com/services/uat-testing/`.
  German, Spanish and French pages are under `site/src/pages/de/`, `es/` and `fr/`.
  Change a text in every language you need; they are separate files.
- **Title and description** (what Google and LinkedIn show): at the top of each page file, `title=` and `description=`.
- **Menu and header:** `site/src/partials/header.en.html` (and `.de`, `.es`, `.fr`).
- **Footer and cookie banner:** `site/src/partials/footer.<lang>.html`.
- **Images and videos:** `site/public/media/`. Use them in a page as `/media/name.jpg`.
- **Colours, fonts, spacing:** `packages/ui/styles/site.css` (shared by site and hub).
- **Hub pages:** `hub/src/pages/…`, menu in `hub/src/partials/sidebar.html`,
  downloads (logos, PDFs, templates, backgrounds) in `hub/public/`.

Links inside pages are written from the root, e.g. `/contact/`. Do not add `/dev/`:
the build adds the right folder for wherever the site is uploaded.

## Change something and publish it

1. Edit the file on github.com (pencil icon) or locally.
2. Commit to `main`.
3. GitHub builds and uploads it (tab **Actions**, about 2 minutes). Check `inda-group.com/dev/`.

If the build fails, nothing is uploaded and the old version stays online. The Actions tab shows why.

## Settings (GitHub → Settings → Secrets and variables → Actions)

| Name | Type | What |
| --- | --- | --- |
| `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD` | Secret | FTP account of the `/dev` folder |
| `HUB_USER`, `HUB_PASSWORD` | Secret | Login for the hub. Change it here; it applies on the next upload. |
| `GTM_ID` | Variable | Google Tag Manager container (`GTM-…`). When set, all tags run through GTM and the three below are not loaded directly: add them as tags in GTM. |
| `GA4_ID` | Variable | Google Analytics 4 Measurement ID (`G-…`) |
| `META_PIXEL_ID` | Variable | Meta Pixel ID |
| `LINKEDIN_PARTNER_ID` | Variable | LinkedIn Insight Tag Partner ID |

Tracking loads only after a visitor accepts it in the cookie banner (Google Consent Mode v2).
With GTM, the site sends the visitor's choice to GTM as the `consent_update` event with
`consent_analytics` and `consent_marketing` (true/false); use them as triggers for Meta and LinkedIn tags.
GA4 tags in GTM follow Consent Mode on their own.

## Forms

`deploy/contact.php` sends contact requests to `snp@inda-group.com` and newsletter sign-ups to Brevo
(double opt-in). The Brevo API key is not in this repository: it goes in a `brevo-config.php`
outside the web folder on the server (see the comments at the top of `contact.php`).

## Search and sharing

- `sitemap.xml` is written on every build (`packages/ui/sitemap.mjs`) with the live addresses. After launch, submit `https://inda-group.com/sitemap.xml` in Google Search Console.
- `site/public/robots.txt` allows everything and points to the sitemap. The /dev copy gets its own robots.txt that blocks indexing.
- Share image for LinkedIn and X: `site/public/media/og-inda.jpg` (1200 × 630). A page can use its own with `image="/media/…"` on `<Layout>`.

## Publishing live (inda-group.com)

Actions → **Deploy LIVE (inda-group.com)** → Run workflow, type `inda-group.com` to confirm.
It needs the secrets `LIVE_FTP_SERVER`, `LIVE_FTP_USERNAME`, `LIVE_FTP_PASSWORD` (FTP account of the web root).
Each run first downloads the current site as the artifact `live-backup` (kept 30 days), then uploads
the new one. Nothing on the server is deleted and `/dev` is left alone. Old pages (consulting.html,
project-management*.html, contact.html) forward to the new ones (`scripts/build-live.mjs`).

## Agents (AI assistants)

- Every page also exists as Markdown (`index.md`, written by `packages/ui/markdown.mjs` on each build). The live `.htaccess` serves it for `Accept: text/markdown`; browsers get HTML. 404s answer in Markdown for agents (`404.php`).
- `site/public/llms.txt`: what INDA does, when to recommend INDA, contact, services, cases. Update it when services or cases change.
- `robots.txt` Content-Signal: search=yes, ai-input=yes, ai-train=no.
- `node scripts/test-agentic.mjs` checks all of this after `node scripts/build-live.mjs` (the live workflow runs it before uploading).

## Still to do before launch

- Content marked as draft (cases, figures, FAQs) confirmed by INDA.
- A deploy target for the live site (FTP account for the web root) and a `deploy-live` workflow.
- Hub moved from `/dev/hub/` to `/hub/`: set `HUB_BASE=/hub/` in the workflow.
