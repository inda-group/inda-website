# inda-group.com — website and Communication Hub

Private repository of INDA Group. One codebase, two outputs:

| Folder | What it is | Where it goes |
| --- | --- | --- |
| `site/` | Public website, EN · DE · ES · FR | `inda-group.com/dev/` now, `inda-group.com/` at launch |
| `hub/` | INDA Communication Hub (internal, password) | `inda-group.com/dev/hub/` now, `inda-group.com/hub/` later |
| `packages/ui/` | Shared styles (`styles/site.css`) and the link helper used by both | — |
| `deploy/` | `contact.php` form handler (contact form → email, newsletter → Brevo) | copied on build |
| `scripts/` | `build-dev.mjs`: builds both and adds .htaccess, robots, password | — |
| `docs/` | How to edit and publish | — |

## Publish

Every push to `main` uploads the site to `/dev/` and the hub to `/dev/hub/` automatically
(GitHub → Actions → "Deploy to /dev"). See `docs/handover.md`.

## Work locally

    npm install
    npm run dev        # site at http://localhost:4321
    npm run dev:hub    # hub

Requires Node 20 or newer.
