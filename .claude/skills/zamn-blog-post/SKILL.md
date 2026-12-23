---
name: zamn-blog-post
description: Write, edit, import or publish an article on the Zamn (زامن) blog in this repository - topic, sources, front matter, picture, build and checks. Use when the user asks for a new post, sends article text to publish, rewrites an old post or asks about blog order or pictures ("اكتب مقال", "انشر المقال", "مقال جديد", "عدّل المقال", "صورة المقال").
---

# Zamn blog post

One Markdown file in `content/blog/` is one post. All posts share one plain template: no custom design, cover or widget per post. The writer's guide is `content/README.md`; facts and the comparison rule are in the `zamn-website` skill.

## 1. Settle the topic

- Search `content/blog/` first. If a post already answers the question, update it instead of writing a second one.
- One question per post, worded the way a customer would ask it.
- Text the user sends is published as they wrote it apart from typing errors. List any claim that conflicts with the rules below and ask before changing the meaning.

## 2. Write

- Modern Standard Arabic, short sentences, no exclamation marks, digits 1 2 3.
- Order: two-line opening, then **الخلاصة** with three points, then sections that each answer one question. Use a table when comparing.
- Every number, law, price or product claim needs a source opened during this task. Link it in the text. Leave out what cannot be sourced.
- Never say data is hosted inside Saudi Arabia.
- Never name an Arab or local competitor. Compare only with global products, custom development, separate tools and AI coding.
- Link to at least two related pages or posts, with link text that says where it goes.

## 3. Front matter

Copy `content/post-template.md`. The file name is the address, with hyphens for spaces. Never rename a published file: its links break.

| Field | Rule |
|---|---|
| `title` | 30 to 65 characters |
| `description` | 105 to 165 characters, with the benefit |
| `date` | first publication day. It sets the order; the newest post is the large one |
| `updated` | only when an old post is rewritten. Leave `date` alone |
| `category` | one id from `CATS` in `tools/blog.py` |
| `image` | `https://zamn.app/assets/blog/<file>`, ideally 1200x630 JPEG |
| `status` | `draft` while writing, `published` when approved. `review` is for imported posts that name local platforms |

Pictures go in `site/assets/blog/`, 300 KB or less, each with alt text that says what it shows. To replace a picture, use a new file name. Without one, the blog shows a drawing for the category.

## 4. Build and check

1. `python3 -B tools/build_pages.py`
2. `python3 -B tools/audit.py` and `python3 -B tools/scan.py`, both to `TOTAL 0`
3. Open the post and `blog.html` in the preview, on phone and desktop: order, picture, tables, header menus.

## 5. Publish

Show the user the post before saving. Commit and push only when they ask, following the Git section of `zamn-website`. The post reaches visitors after the user merges, so never say it is live before that.
