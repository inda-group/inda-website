"""Builds portal-light/: five plain HTML pages of the INDA Customer Portal template.

The output is the deliverable (plain HTML + assets/portal.css, no build step for Stefana).
This script only keeps the shared shell (sidebar, top bar) identical on every page.
Run from the repo root:  python3 scripts/gen/portal_light.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "portal-light"
LOGO = (OUT / "assets/inda-logo.svg").read_text().strip()

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title} | INDA Customer Portal</title>
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Host+Grotesk:wght@300;400;500&amp;family=IBM+Plex+Sans:wght@400;500;600&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap">
<link rel="stylesheet" href="assets/portal.css">
</head>
"""

NAV = [("overview.html", "Overview"), ("project.html", "Projects"), ("requests.html", "Requests"), ("account.html", "Account")]

def shell(active, title, eyebrow, body, action=""):
    links = "\n".join(
        f'      <a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{n}</a>' for h, n in NAV)
    return HEAD.format(title=title) + f"""<body>
<div class="app" id="app">

  <!-- Sidebar: the same on every page. PHP: include 'partials/sidebar.php' and set aria-current on the active link. -->
  <aside class="side">
    <a href="overview.html">{LOGO}</a>
    <nav aria-label="Portal">
{links}
    </nav>
    <div class="side__foot">
      <p>Your INDA contact<br><strong style="color:var(--on-dark)">Dragana Nerandžić</strong><br><a href="mailto:dnerandzic@inda-group.com">dnerandzic@inda-group.com</a></p>
      <p><a href="https://inda-group.com/">inda-group.com</a></p>
    </div>
  </aside>

  <div class="main">
    <!-- Top bar. PHP: client name and user initials from the session. -->
    <header class="top">
      <button class="btn btn--ghost menu-btn" type="button" onclick="document.getElementById('app').classList.toggle('nav-open')" aria-label="Menu">Menu</button>
      <span class="top__client">Client: Sample Bank AG</span>
      <div class="top__user">
        <span>Anna Keller</span>
        <span class="avatar" aria-hidden="true">AK</span>
        <a href="index.html">Log out</a> <!-- PHP: logout.php -->
      </div>
    </header>

    <main class="page">
      <div class="page__head">
        <div>
          <p class="eyebrow">{eyebrow}</p>
          <h1>{title}</h1>
        </div>
        {action}
      </div>
{body}
      <p class="foot-note">INDA Group d.o.o. · Miloja Đaka 35, 11040 Belgrade, Serbia · +381 11 2406 864</p>
    </main>
  </div>
</div>
</body>
</html>
"""

LOGIN = HEAD.format(title="Log in") + f"""<body>
<div class="auth">
  <section class="auth__brand">
    {LOGO}
    <div>
      <p class="eyebrow">Customer Portal</p>
      <h1>Your projects with INDA, in one place.</h1>
      <p class="auth__note">Project status, documents and requests for INDA clients. Access is personal; ask your INDA contact for an account.</p>
    </div>
    <div class="auth__tiles" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
  </section>

  <section class="auth__form">
    <div class="auth__card">
      <p class="eyebrow">Log in</p>
      <h2>Welcome back</h2>

      <!-- PHP: show only after a failed login. Keep the message general (do not say which field was wrong). -->
      <div class="alert" hidden>Username or password is not correct.</div>

      <!-- PHP: method="post" to login.php; keep the existing csrf_token field. -->
      <form method="post" action="overview.html" autocomplete="on">
        <input type="hidden" name="csrf_token" value="">
        <div class="field">
          <label for="username">Username</label>
          <input id="username" name="username" type="text" maxlength="50" autocomplete="username" required autofocus>
        </div>
        <div class="field">
          <label for="password">Password</label>
          <input id="password" name="password" type="password" autocomplete="current-password" required>
        </div>
        <button class="btn btn--full" type="submit">Log in</button>
      </form>
      <div class="auth__links">
        <a href="mailto:info@inda-group.com?subject=Customer%20Portal%20password">Forgot password?</a>
        <a href="https://inda-group.com/">Back to inda-group.com</a>
      </div>
    </div>
  </section>
</div>
</body>
</html>
"""

OVERVIEW = """      <!-- PHP: numbers come from the client's projects and requests. -->
      <div class="grid grid--3">
        <div class="card stat"><p class="label">Active projects</p><b>2</b><span>1 in testing, 1 in delivery</span></div>
        <div class="card stat"><p class="label">Open requests</p><b>3</b><span>1 waiting for your reply</span></div>
        <div class="card stat"><p class="label">New documents</p><b>4</b><span>Since your last visit</span></div>
      </div>

      <div class="grid grid--2" style="margin-top:16px">
        <section class="card">
          <div class="card__head"><h2>Projects</h2><a href="project.html">All projects</a></div>
          <!-- PHP: loop over projects -->
          <div class="table-wrap"><table class="table">
            <thead><tr><th>Project</th><th>Phase</th><th>Progress</th><th>Status</th></tr></thead>
            <tbody>
              <tr><td><a href="project.html">T24 to Transact upgrade</a><br><span class="num">PRJ-2041</span></td><td>UAT, cycle 2</td><td style="min-width:120px"><div class="progress"><i style="width:68%"></i></div><span class="num">68%</span></td><td><span class="badge badge--progress">In progress</span></td></tr>
              <tr><td><a href="project.html">Temenos Data Hub reports</a><br><span class="num">PRJ-2057</span></td><td>Delivery</td><td><div class="progress"><i style="width:35%"></i></div><span class="num">35%</span></td><td><span class="badge badge--open">On track</span></td></tr>
            </tbody>
          </table></div>
        </section>

        <section class="card">
          <h2>Latest activity</h2>
          <!-- PHP: last 5 events (documents, request replies, phase changes) -->
          <ul class="list">
            <li><span>UAT cycle 2 report uploaded</span><span class="meta">Today</span></li>
            <li><span>Reply on REQ-318</span><span class="meta">Yesterday</span></li>
            <li><span>Data Hub sprint 3 closed</span><span class="meta">5 Dec</span></li>
            <li><span>Steering committee minutes</span><span class="meta">2 Dec</span></li>
          </ul>
        </section>
      </div>
"""

PROJECT = """      <div class="tabs"><a href="#" aria-current="true">Summary</a><a href="#documents">Documents</a><a href="#team">Team</a></div>

      <div class="grid grid--2">
        <section class="card">
          <div class="card__head"><h2>Status</h2><span class="badge badge--progress">In progress</span></div>
          <p>UAT cycle 2 is running: 1,140 of 1,680 test cases executed, 23 open defects (2 high). Cut-over rehearsal planned for 19 January.</p>
          <div class="progress" style="margin:16px 0 4px"><i style="width:68%"></i></div>
          <p class="num" style="font-family:var(--font-mono);font-size:13px;color:var(--muted)">68% complete · planned go-live 9 February 2027</p>

          <h3 style="margin:24px 0 12px">Phases</h3>
          <!-- PHP: phases with state done / now / next -->
          <ol class="timeline">
            <li class="done"><strong>Analysis and design</strong><br><span class="meta">Done · Jun–Aug 2026</span></li>
            <li class="done"><strong>Build and migration runs</strong><br><span class="meta">Done · Sep–Nov 2026</span></li>
            <li class="now"><strong>UAT</strong><br><span class="meta">Now · cycle 2 of 3</span></li>
            <li><strong>Cut-over and go-live</strong><br><span class="meta">Planned · Feb 2027</span></li>
            <li><strong>Hypercare</strong><br><span class="meta">Planned · 4 weeks</span></li>
          </ol>
        </section>

        <section class="card" id="team">
          <h2>Team</h2>
          <!-- PHP: INDA people on this project -->
          <ul class="list">
            <li><div class="person"><span class="avatar">MP</span><div>Marko Petrović<br><span class="meta">Project manager</span></div></div></li>
            <li><div class="person"><span class="avatar">JS</span><div>Jelena Simić<br><span class="meta">UAT lead</span></div></div></li>
            <li><div class="person"><span class="avatar">NI</span><div>Nikola Ilić<br><span class="meta">Technical consultant</span></div></div></li>
          </ul>
        </section>
      </div>

      <section class="card" id="documents" style="margin-top:16px">
        <div class="card__head"><h2>Documents</h2><span class="label">PDF · DOCX · XLSX</span></div>
        <!-- PHP: files from storage. Serve through a download.php that checks the session; do not link to the storage folder directly. -->
        <div class="table-wrap"><table class="table">
          <thead><tr><th>Document</th><th>Type</th><th>Date</th><th></th></tr></thead>
          <tbody>
            <tr><td>UAT cycle 2 status report</td><td class="num">PDF · 1.2 MB</td><td class="num">09.12.2026</td><td><a href="#">Download</a></td></tr>
            <tr><td>Steering committee minutes</td><td class="num">DOCX · 180 KB</td><td class="num">02.12.2026</td><td><a href="#">Download</a></td></tr>
            <tr><td>Defect log</td><td class="num">XLSX · 96 KB</td><td class="num">01.12.2026</td><td><a href="#">Download</a></td></tr>
            <tr><td>Project plan v3</td><td class="num">PDF · 640 KB</td><td class="num">14.11.2026</td><td><a href="#">Download</a></td></tr>
          </tbody>
        </table></div>
      </section>
"""

REQUESTS = """      <div class="grid grid--2">
        <section class="card">
          <h2>Your requests</h2>
          <!-- PHP: requests for this client, newest first -->
          <div class="table-wrap"><table class="table">
            <thead><tr><th>Request</th><th>Type</th><th>Updated</th><th>Status</th></tr></thead>
            <tbody>
              <tr><td>Extra tester for UAT cycle 3<br><span class="num">REQ-321</span></td><td>Change</td><td class="num">09.12.2026</td><td><span class="badge badge--open">Open</span></td></tr>
              <tr><td>Interest accrual differs after migration<br><span class="num">REQ-318</span></td><td>Issue</td><td class="num">08.12.2026</td><td><span class="badge badge--risk">Needs your reply</span></td></tr>
              <tr><td>Access for two new users<br><span class="num">REQ-312</span></td><td>Question</td><td class="num">01.12.2026</td><td><span class="badge badge--progress">In progress</span></td></tr>
              <tr><td>Report template for regulator<br><span class="num">REQ-297</span></td><td>Change</td><td class="num">18.11.2026</td><td><span class="badge badge--done">Closed</span></td></tr>
            </tbody>
          </table></div>
        </section>

        <section class="card" id="new">
          <h2>New request</h2>
          <!-- PHP: post to requests.php, add csrf_token, then show the alert--ok message. -->
          <div class="alert alert--ok" hidden>Thank you. Your request REQ-322 is registered; we reply within one working day.</div>
          <form method="post" action="requests.html">
            <input type="hidden" name="csrf_token" value="">
            <div class="field">
              <label for="r-project">Project</label>
              <select id="r-project" name="project"><option>T24 to Transact upgrade</option><option>Temenos Data Hub reports</option><option>Other</option></select>
            </div>
            <div class="field">
              <label for="r-type">Type</label>
              <select id="r-type" name="type"><option>Question</option><option>Issue</option><option>Change</option></select>
            </div>
            <div class="field">
              <label for="r-title">Subject</label>
              <input id="r-title" name="title" type="text" maxlength="120" required>
            </div>
            <div class="field">
              <label for="r-text">Description</label>
              <textarea id="r-text" name="description" required></textarea>
              <small>Steps, expected and actual result, screenshots if you have them.</small>
            </div>
            <div class="field">
              <label for="r-file">Attachment</label>
              <input id="r-file" name="attachment" type="file">
            </div>
            <button class="btn btn--full" type="submit">Send request</button>
          </form>
        </section>
      </div>
"""

ACCOUNT = """      <div class="grid grid--2">
        <section class="card">
          <h2>Profile</h2>
          <!-- PHP: post to account.php with csrf_token -->
          <form method="post" action="account.html" class="form-grid">
            <input type="hidden" name="csrf_token" value="">
            <div class="field"><label for="a-first">First name</label><input id="a-first" name="first" value="Anna"></div>
            <div class="field"><label for="a-last">Last name</label><input id="a-last" name="last" value="Keller"></div>
            <div class="field"><label for="a-mail">Email</label><input id="a-mail" name="email" type="email" value="anna.keller@samplebank.example"></div>
            <div class="field"><label for="a-phone">Phone</label><input id="a-phone" name="phone" type="tel" value="+41 44 000 00 00"></div>
            <div class="field full"><label for="a-notify">Email me when</label>
              <select id="a-notify" name="notify"><option>A request gets a reply or a new document is added</option><option>Only a request gets a reply</option><option>Never</option></select></div>
            <div class="full"><button class="btn" type="submit">Save</button></div>
          </form>

          <h2 style="margin:32px 0 12px">Password</h2>
          <form method="post" action="account.html">
            <input type="hidden" name="csrf_token" value="">
            <div class="field"><label for="p-old">Current password</label><input id="p-old" name="current_password" type="password" autocomplete="current-password"></div>
            <div class="field"><label for="p-new">New password</label><input id="p-new" name="new_password" type="password" autocomplete="new-password" minlength="12"><small>At least 12 characters.</small></div>
            <button class="btn btn--ghost" type="submit">Change password</button>
          </form>
        </section>

        <section class="card">
          <h2>Users at Sample Bank AG</h2>
          <!-- PHP: users of this client company; only an admin user sees this card -->
          <ul class="list">
            <li><div class="person"><span class="avatar">AK</span><div>Anna Keller<br><span class="meta">Admin · you</span></div></div></li>
            <li><div class="person"><span class="avatar">TB</span><div>Thomas Brunner<br><span class="meta">Viewer</span></div></div></li>
            <li><div class="person"><span class="avatar">LM</span><div>Laura Meier<br><span class="meta">Viewer</span></div></div></li>
          </ul>
          <p class="meta" style="margin-top:12px;color:var(--muted);font-size:13px">To add or remove a user, send a request.</p>
        </section>
      </div>
"""

pages = {
    "index.html": LOGIN,
    "overview.html": shell("overview.html", "Overview", "Customer Portal", OVERVIEW,
                           '<a class="btn" href="requests.html#new">New request</a>'),
    "project.html": shell("project.html", "T24 to Transact upgrade", "Project · PRJ-2041", PROJECT,
                          '<a class="btn btn--ghost" href="requests.html#new">Ask about this project</a>'),
    "requests.html": shell("requests.html", "Requests", "Support and changes", REQUESTS),
    "account.html": shell("account.html", "Account", "Your profile", ACCOUNT),
}
for name, html in pages.items():
    (OUT / name).write_text(html)
print("written:", ", ".join(pages))
