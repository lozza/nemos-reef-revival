# Maintaining the project website

The [project website](https://nemos-reef-revival.pages.dev/) is deployed by Cloudflare Pages from the `public` folder on `main`.

## Update the homepage

Edit `public/index.html` for the text, guide links and desktop downloads. When a release goes out, update its download there and in [the Windows guide](DESKTOP.md) or [the Linux guide](LINUX.md). The setup guides themselves are Markdown files on GitHub.

`public/styles.css` controls the layout, fonts and button animation. The reef backgrounds are `reef-hero-hd.jpg` and `reef-world.jpg`. The header uses `logo-clean.svg`, and the community section uses `discord-mascot.png`. The fonts and their licences are in `public/fonts`.

If the [Discord invite](https://discord.gg/2J3TqJn4jk) changes, update it in `public/index.html` and `public/launch.html`.

## Deploy and test

In Cloudflare Pages, set the production branch to `main`, leave the root at the repository root and set the build output directory to `public`. Leave the build command empty. After pushing a change, check the Pages deployment finished and open the site to check the affected links.

Run the site tests locally:

```sh
node --test tests/website-*.mjs
```

For a local preview that runs the Worker, use `npx wrangler pages dev public`. The Pages routes use `public/_worker.js` and `public/_routes.json`. The older Workers deployment uses `wrangler.jsonc`.

## Countdown and owner preview

The site went live at 10am UK time on 5 December 2026. The Worker still supports a countdown and password-protected preview if they're needed again. Set the Cloudflare `LAUNCH_AT` variable to an ISO 8601 timestamp with its timezone offset to override the date in the Worker. The countdown files are `public/launch.html`, `launch.css` and `launch.js`.

Use `/owner` to sign in for a preview and `/coming-soon` to check the countdown. Keep the preview password out of GitHub. The Worker stores hashes and expires sessions after eight hours. GitHub and these guides stay public while the countdown is active.

The homepage is the canonical URL in the site metadata and sitemap. The preview stays out of search. If you change the site's title, icon or URLs, run the website tests and check the homepage in Google Search Console after publishing.
