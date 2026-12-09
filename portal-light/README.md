# INDA Customer Portal — light template

Five static HTML pages and one CSS file in the INDA V1 style. No framework, no build step.
All data on the pages is sample data. Every place where real data or a PHP action goes is marked with an `<!-- PHP: ... -->` comment.

## Files

| File | Page | Connects to |
|---|---|---|
| `index.html` | Login | `login.php` (keep the existing `csrf_token` and session logic) |
| `overview.html` | Overview: counts, projects, latest activity | client's projects, requests, documents |
| `project.html` | One project: status, phases, team, documents | project by id; documents through a `download.php` that checks the session |
| `requests.html` | Request list + new request form | requests table; form posts with `csrf_token` |
| `account.html` | Profile, notifications, password, users of the client company | user record; users card only for the client's admin |
| `assets/portal.css` | All styles | change colours only in `:root` |
| `assets/inda-logo.svg`, `assets/favicon.svg` | Logo and icon | — |

## Turning it into PHP

1. Rename the pages to `.php` and move the shared parts into includes: the `<head>`, the sidebar (`<aside class="side">`) and the top bar (`<header class="top">`). Set `aria-current="page"` on the active menu link.
2. Replace the sample rows with loops. Status badges: `badge--open`, `badge--progress`, `badge--done`, `badge--risk`.
3. Messages: `.alert` (error) and `.alert alert--ok` (success) are in the markup with `hidden`; show them from PHP.
4. Every page except the login needs the session check at the top; every form needs `csrf_token`.
5. Keep `<meta name="robots" content="noindex, nofollow">` on all pages.

## Building blocks (portal.css)

`card`, `grid grid--3`, `grid grid--2`, `stat`, `table` (inside `table-wrap` for mobile scrolling), `badge`, `progress`, `list`, `timeline` (`li.done`, `li.now`), `person` + `avatar`, `tabs`, `field`, `form-grid`, `btn`, `btn--ghost`, `btn--full`.

Fonts load from Google Fonts (Host Grotesk, IBM Plex Sans, IBM Plex Mono), the same as inda-group.com.
On screens under 900 px the sidebar becomes a slide-in menu (the "Menu" button in the top bar).

## Note on security

The current portal's `portal/storage/` folder has no `.htaccess` of its own. Files there may be downloadable without logging in. Serve documents only through a PHP script that checks the session, and deny direct access to the storage folder (`Require all denied`).
