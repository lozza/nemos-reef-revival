# Project website

[All guides](README.md) · [Open the website](https://nemos-reef-revival.pages.dev/)

The website goes live from the `main` branch through Cloudflare Pages.
The homepage is public now. The countdown and `/owner` preview are still
available if a future launch needs them.

## Edit the website

- `public/index.html`: homepage text, guide links and the Discord invite.
- `public/styles.css`: layout, fonts, mobile layout and the wave buttons.
- `public/reef-hero-hd.jpg`: the 2048 × 768 desktop background, saved at high JPEG quality.
- `public/reef-world.jpg`: the tall mobile background, also used behind the Discord section.
- `public/discord-mascot.png`: the Discord artwork, also used as the browser tab icon.
- `public/logo.png`: the white and orange logo in the header and footer.
- `public/server-illustration.svg`, `public/pc-illustration.svg` and
  `public/phone-illustration.svg`: the setup pictures.
- `public/fonts/fredoka.woff2`: the heading font, hosted on the site itself.
  Its SIL Open Font License is in `public/fonts/OFL.txt`.

The design is based on the original game's look: blue pop-up frames,
parchment panels, cyan setup cards and shiny green buttons. The reef artwork
was made separately, and all the text and buttons are real HTML and CSS. The
Discord section uses the Discord mascot. Each screen size has one fixed
background behind the whole page, so there are no joins between sections.
The top section doesn't have its own image.

Only the `public` folder goes on the website. The homepage links to the
guides on GitHub, so to change a guide, edit its Markdown file.

The homepage puts Windows and Linux downloads first, with Android server
setup under **Play on Android instead**. When publishing a desktop release,
update its download link here as well as in `DESKTOP.md` or `LINUX.md`.
Keep the APK requirement, updater instructions and optional music note visible.

The wave buttons also work with the keyboard. Waves and hover movement switch
off for anyone who has reduced motion turned on.

## Cloudflare Pages build settings

For the Pages project `nemos-reef-revival`:

| Setting | Value |
|---|---|
| Production branch | `main` |
| Framework preset | None |
| Root directory | Repository root |
| Build command | Leave empty, there's no build step |
| Build output directory | `public` |

Every commit to `main` deploys the site. Check the Cloudflare Pages build
finished before sharing a new version.

`wrangler.jsonc` also covers the old Workers address, running the same Worker
before serving files. Pages runs in advanced mode through `public/_worker.js`,
so the dashboard settings above don't change.

## Launch countdown and owner preview

The launch is **5 December 2026 at 10:00 UK time (10:00 UTC)**.

- `public/launch.html`, `launch.css`, `launch.js`: the countdown page.
- `public/_worker.js`: the gate, password form, login and logout, and the launch time.
- `public/index.html`: the main website, shown after you log in or after launch.
- `public/_routes.json`: sends every request through the gate on Pages.
- `public/.assetsignore`: keeps the Worker code out of the public files.

To change the launch time, set `LAUNCH_AT` at the top of `public/_worker.js`
to an ISO 8601 date with its time zone offset, or set a Cloudflare variable
called `LAUNCH_AT`. For example, `2026-11-07T18:00:00+00:00` is 6pm UK time
on that day (just an example). `null` means no launch date yet. The
countdown uses the server's clock and shows UK time. When the time comes, the
main site goes public by itself, and anyone already on the countdown page
gets sent to it.

Go to `/owner` and enter the owner password. Logging in keeps you signed in
for eight hours (with a Secure, HttpOnly, SameSite=Strict cookie holding a
token made from the password). While signed in, `/coming-soon` shows you the
countdown, and the preview banner has a logout button. The main page is never
cached, so the preview can't leak out through a shared cache. Going straight
to `/index.html` is blocked too.

Only SHA-256 hashes of the password are in the repo. The password is random,
with 192 bits of entropy, so don't swap it for something short or easy to
guess. To change it, make a new one in Python with
`secrets.token_urlsafe(24)`. `PASSWORD_HASH` is SHA-256(password), and
`SESSION_HASH` is SHA-256(SHA-256("nrr-preview-session:" + password).hexdigest()).
Change both together. That logs out any old sessions. Never put the password
in a commit or an issue. You don't need a paid service or any extra account.

This only hides the website. The GitHub code and guides are already public.

## Testing locally

Run `node tests/website-launch.mjs` from the main folder. It tests visiting
without logging in, going straight to the main page, right and wrong
passwords, cookies, logging out, the exact launch time, blocking forms from
other sites, and HEAD requests. For a full local Cloudflare preview, use
`npx wrangler pages dev public`. A plain Python web server skips the login
completely, so don't use one to test it.

## Discord invite

The website uses [this Discord invite](https://discord.gg/2J3TqJn4jk).

To change it, update the Discord links in `public/index.html` and
`public/launch.html`. You can manage invites in Discord under
**Server Settings → Invites**.

## How it looks on Google

The countdown and the main page both tell Google the site's name is
**Nemo's Reef Revival** (using WebSite microdata and `og:site_name`).
Microdata works with the strict Content Security Policy, with no inline
scripts. Both point to the main pages.dev address, even when opened through
the old Workers address or another route.

The countdown's title mentions the 5 December launch, and its description
explains it's a fan revival for Windows and Linux. The note on the page says
the same. The main page has its own title and description that won't go out
of date.

`public/favicon-96.png` is the Discord mascot at 96x96, and
`public/apple-touch-icon.png` is the 180x180 version. Keep the favicon's
address the same so Google keeps linking it to the site. These, plus
`robots.txt` and `sitemap.xml`, can be seen before launch. The sitemap only
lists the public homepage. The owner preview stays behind the password and
hidden from search.

Run `node --test tests/website-*.mjs` after changing anything for search or
the routes. After publishing, check the homepage in Google Search Console and
request indexing. Google decides the final name, title, description and icon,
and changes can take days or weeks to show.
