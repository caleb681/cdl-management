# CDL Marketing website

The site at https://cdlmanagement.com/. Static pages built by a small Python generator. The Cloudflare Worker `cdl-management` publishes the `main` branch, so **a push to `main` goes live**. Work on a branch.

## Build

Python 3.9+ and Node 20.11+. No packages needed to build.

```sh
npm run build     # builds every page, then checks links, titles, headings and structured data
npm run preview   # http://127.0.0.1:8796, never sends a form
```

## Add or change a page

Pages live in `source/pages/<web address>/index.html`. Each starts with a JSON block in a comment (title, description, section, kind, h1, lead, dates) followed by the page body. The header, menu, form, footer, breadcrumbs and structured data are added by the build. Kinds:

- `hub`: the main page for a trade
- `service`: something we sell
- `guide`: an article, with "On this page" links and the author line

`{{tool:NAME}}` drops in a calculator. They are defined in `tools/widgets.py`, and the math is in `assets/tools.js`.

Articles in the older format still work: put the file at `source/articles/<slug>/index.html` and the build publishes it at `/blog/<slug>/` in the new design. Then run `npm run build` and commit everything it changed.

The menu for each trade is the `TRADES` list in `tools/build.py`. Colors, type and layout are in `assets/site.css`.

## House rules

- Never name the family's stores, gym, home, restoration company or contractor on a page, in code or in an image name.
- Only real numbers, with the source linked beside them. Label samples as samples.
- No ranking promises and no em dashes.

## Forms and tracking

Audit requests post to `/api/intake/audit`, homepage design requests to `/api/intake`. A request counts as received only when the answer has a valid receipt. Advertising measurement stays off until the visitor allows it in the footer.

`/api/*` and `/hq/*` belong to other systems. This build does not touch them. The old `/command/` app was retired in December 2026: every `/command` address now redirects to CDL HQ at `/hq/` (see `_redirects`).

## Tests

`npm test` needs the packages in `package.json` and the preview server running.
