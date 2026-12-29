---
name: zamn-website
description: Zamn (زامن) website redesign - brand identity, approved content facts, data sources, code structure and git workflow for this repository. Use for any work on Zamn pages here - homepage, pricing, educational platforms, solution pages, or their copy, styles and scripts. Not for other clients or projects.
---

# Zamn website

Facts for this repository only. For method, use the general skills when available: `page-planning` before code, `search-ai-visibility` for SEO and GEO, `arabic-apple-design` while building, `pricing-page` for plans, `page-qa` before delivery.

## Identity

- Tokens live in `site/assets/css/style.css`. Brand blue `--zamn #0787ff` is for graphics only; use `--action #0068d6` for buttons and `--link #0066cc` for links. Dark values are defined beside them.
- Font: self-hosted IBM Plex Sans Arabic (400, 500, 700). Logo: `site/assets/img/zamn-logo.webp`.
- Style reference: `design/apple-style-reference.md`. Agreed direction: `design/zamn-design-plan.md`.
- Creative touches required on every page: data drawn as a picture, one `.is-inverted` item per group, `.btn-tonal` with `.cta-arrow`, choices as cards, large numbers.

## Content facts

- Free trial: 14 days, all features.
- Never say data is hosted or stored inside Saudi Arabia: the owner said it is wrong.
- Support is through WhatsApp in every plan (confirmed by the owner; the live table still says email).
- Customers: more than 800 (confirmed 2026-12-22). Do not use the 6,500 platforms figure from the old live `llms.txt`.
- Keep current product names: المواقع الإلكترونية، الفصول الافتراضية، المركز الوطني للتعليم الإلكتروني.
- Page copy is Modern Standard Arabic. Conversation and plan files are in Egyptian Arabic.
- Sample academy: أكاديمية المهارات. Sample domain: `example.sa`, never a real one.
- Prices come from `design/pricing-data.md`; items marked ⚠️ there still need Zamn's confirmation.
- Dollar prices are converted at 3.75, not published by Zamn. Keep the note on the page until official prices exist.
- Live-site content and known mistakes: `zamn-site-map.md`. No invented policies, numbers or testimonials.

## Comparisons

- Compare Zamn only with global products (Teachable, Kajabi, Moodle, Zoom), custom development, separate ready-made tools and coding with AI. Never name, compare with or cite an Arab or local competitor, anywhere on the site.
- Prices and features need an official source and a review date on the page. Unknown means "لم نجده موثّقًا". Every comparison says when the alternative is the better choice.
- Sources and open questions: `design/site-pages-plan.md`.

## Code

Static HTML, CSS and vanilla JS in `site/`. Preview with the `zamn-site` configuration in `.claude/launch.json`.

| Pages | Source | CSS after `style.css` | JS |
|---|---|---|---|
| `index.html` | the HTML file | `home.css` | `main.js` (homepage only, fails elsewhere) |
| `pricing.html` | the HTML file | `pricing.css` | `pricing.js` |
| `educational-platforms.html` | the HTML file | `solution.css` | `solution.js` |
| Blog posts | `content/blog/*.md` | same as below | same as below |
| The other 42 pages | `tools/pages_*.py` | `solution.css`, `pages.css` | `pages.js` |

- Run `python3 -B tools/build_pages.py` after any change in `tools/`. Never edit a generated page: the next build overwrites it.
- The same command rewrites the header, footer and page links in the three hand-written pages. Change navigation in `tools/build_pages.py`. The template is `educational-platforms.html`.
- `tools/kit.py` holds the shared blocks (hero, bento, picks, table, faq, final). `tools/pages_solutions.py`, `pages_product.py`, `pages_compare.py` and `pages_company.py` hold the content.
- `tools/pages_trust.py` holds moving to Zamn, security and contact. A security or data claim needs a line in the policy, the help centre or the plan table. Never add one from general knowledge.
- Plan availability ("من خطة النمو", "في كل الخطط") appears on `pricing.html` only. No other page, answer or feature list says which plan holds a feature. Prices and the suggested starting plan on use-case and comparison pages stay.
- `demo.html` names no plan or plan price: licence packages have their own unpublished prices. `contact.html` does not advertise reply times.
- Sources: folded in comparisons through `sources()`, on no other page. Links removed from pages are in `design/sources.md`. Blog posts keep theirs.
- A tool or payment method named in a table, card or step gets its logo: `logos()`, `cell()` or `mark()` in `kit.py`, files in `site/assets/logos/color/`. Not inside FAQ answers or running text.
- `features.html` reads `tools/features.py`. New features, integrations, plan rows and prices: the `zamn-product-update` skill.
- `stamp()` in `build_pages.py` adds a fingerprint to CSS and JS addresses. Run the build after every CSS or JS edit, or returning visitors get old files.
- Free tools: texts and questions in `tools/pages_free_tools.py` (hub, certificate, evaluation, attendance) and `tools/pages_free_prep.py` (pricing, course plan, training needs), the calculator in `site/assets/js/pricing-tool.js`, papers and print in `site/assets/js/paper.js` and `site/assets/css/paper.css` (every size on a paper is a multiple of `--u`), Word and Excel files in `tools/office_files.py`. Trainee names, signatures and pricing numbers are never stored or sent; the plan and the skill list stay on the visitor's device. No Zamn credit on certificates. Plans: `design/free-tools-plan.md`, `design/free-tools-plan-2.md`.
- Interactive parts start from `data-w="name"` and live in the `W` object in `pages.js`.
- `tools/legal/` keeps the original legal text. Do not reword it.
- First section of a page: `hero()` in `kit.py` has three shapes (centred, `split`, `tool`). A tool goes there only when it answers the visitor's own question (calculator, search). Never open with tabs that hide content: the owner rejected that as repetitive and dull on phones. Neighbouring pages must not share a scene.
- Links to a choice (comparisons, use cases) are whole-card links with `doors()`, not a chooser that needs a second click.
- Each page has its own signature element, listed in `design/site-pages-plan.md`. Do not repeat one.

## Blog

Writing and publishing a post: the `zamn-blog-post` skill. For the code:

- `tools/blog.py` builds every `published` file in `content/blog/` with one template. `.pages.yml` sets up the Pages CMS editor, and its category values must match `CATS` there.
- Seven posts that name local platforms were published as they are on 2026-12-23, by Zamn's decision; they are listed in `AS_IS` in `tools/audit.py`.
- `tools/import_blog.py` was the one-time import from Framer (2026-12-22). It never overwrites a file.

## Quality checks

- The standard is `design/quality-checklist.md` (SEO, GEO, UI, UX, writing, accessibility). Past findings and open decisions: `design/quality-audit.md`.
- Before delivery run `python3 -B tools/build_pages.py`, then `python3 -B tools/audit.py` until it prints `TOTAL 0`, then `python3 -B tools/scan.py` until `TOTAL 0` (security, old addresses, speed; add `--links` for outside links), then `tools/audit.js` in the browser and `tools/safari.swift` for the Safari engine (how to run them is at the top of each file).
- The build also writes `site/*.md`, `llms.txt`, `llms-full.txt`, `sitemap.xml` and `robots.txt`. Never edit them by hand. Run the build after changing a hand-written page too, or its Markdown copy goes out of date.
- The header is `MENUS` in `tools/build_pages.py`: product, use cases and resources open as menus, pricing is a direct link. Comparisons stay inside resources and in the footer, never in the bar itself.
- A new page needs an entry in `ABOUT`, `RELATED` and `SECTIONS` in `tools/ai_files.py`. After a price review, update `PRICES` there.
- Key figures and widget results must be in the HTML before JavaScript runs.
- If a drawn example should not reach AI tools as fact, add its class to `DRAWN` in `tools/markdown.py`.
- The share image is `site/assets/img/og.png`, drawn from `tools/og.html`.

## Git

- Work on `design-updates`, a long-lived branch. Never push to `main`: it deploys the public site. The user merges.
- Commit or push only when the user asks («احفظ وارفع») or has approved it for the task. The repository is public: no private information in any file.
- Before pushing, fetch. If the remote branch is ahead because the user merged on GitHub, read those commits, merge them and push normally. Never force-push.
- After pushing, say that visitors see the change only once the user merges, and that a browser may keep the old page for about 10 minutes.
