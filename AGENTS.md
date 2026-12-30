# Data Playground website

Jekyll site (Minimal Mistakes theme 4.24.0, customised) published by GitHub Pages at https://data-playground.github.io. Every commit on `main` goes live a minute or two later: GitHub builds it from source.

**This repo is public.** Never commit passwords, private paths, personal details or information about the owner's other systems.

## Commands

Run from the repo root. They need Docker and Python 3, not Ruby.

| Command | What it does | Time |
|---|---|---|
| `_tools/site.sh check` | Builds the site and checks pages, links and posts. **Run before every commit.** | about 30 s |
| `_tools/site.sh build` | Only builds, into `_site/` | about 20 s |
| `_tools/site.sh preview` | Serves http://localhost:4000 and rebuilds on changes, until stopped | about 20 s to start |

In the preview, open `/portfolio.html` and `/programs/`: `/portfolio` without `.html` only works on GitHub Pages.

The first run also builds a Docker image, which takes a few minutes. The build needs internet access because it downloads the theme. Warnings about pagination, Faraday and GitHub authentication are normal.

## Git

- Work on a branch and open a pull request. The owner merges. A hook stops Claude from committing on `main`, pushing to it or merging.
- Do not add branch protection or required checks on `main`: the owner's publishing app commits posts straight to it.

## Must not change

The publishing app creates the "Add post", "Update post" and "Remove post" commits. It depends on:

- the `_posts/` folder
- post file names like `YYYY-MM-DD-slug.md`
- the posts permalink `/:collection/:title` in `_config.yml`
- the `life_os_id` line in a post: never edit, copy or remove it
- the `code_folder` line in a post: the same. It names the post's folder in the public repo `data-playground/data-playground-projects`, and the post links to it.

The app (Life OS) also makes the pages in `_portfolio/` that have a `life_os_project` line, one for each project folder in that repo whose README has a header. Every hour it adds, updates and deletes them, in the commits "Add project", "Update project" and "Remove project". Never edit, copy or remove that line, and don't edit those pages: a change by hand is undone within the hour. Change the README in the projects repo instead.

Also keep existing URLs working.

## Folder map

| Path | What it is |
|---|---|
| `_posts/` | Blog posts, at `/posts/<slug>`. |
| `_portfolio/` | Portfolio items, at `/portfolio/<file name>` |
| `_programs/` | Pages about tools, at `/programs/<file name>` |
| `_pages/` | Main pages, mostly a few lines that pick a layout |
| `_layouts/`, `_includes/`, `_sass/`, `assets/` | Theme files mixed with custom ones, see below |
| `_data/navigation.yml` | Header menu and footer links |
| `assets/css/site.css` | Shared look: colors, font, header, footer, title size. Loads after the theme and Bootstrap. Reuse its variables in new styles. |
| `_tools/` | Build and check scripts, not published |
| `boleiro/` | A separate app (browser football game), live at `/boleiro/`. Read `boleiro/README.md` first. |

Files at the root or in folders without a leading `_` or `.` are published. To keep one off the site, add it to `exclude` in `_config.yml`.

**Theme or custom?** The files in `_layouts/`, `_includes/`, `_sass/` and `assets/` override the remote theme. The home page is `home_new.html`. It shows the latest post large, then four small cards: the next posts, filled up with projects in their `order`. `page` is for plain text pages, such as About, `post` is for blog posts and `project` for portfolio items. The other main custom layouts are `portfolio`, `portfolio-embed`, `programs`, `postcollection` and the `*_filter` ones (posts by category, tag or language, all through `_includes/post_filter.html`). Theme layouts that are not here, such as `splash`, still exist in the remote theme. The shared styles were made on top of Bootstrap, so keep it in `_includes/head.html`. Do not reformat or upgrade files that only copy the theme.

## Do not search or read whole

- `_site/`: build output, never edit it
- `assets/js/main.min.js`, `assets/js/vendor/`, `assets/js/lunr/`, `boleiro/js/data/world.js`, `package-lock.json`

## Adding content

**Post**: `_posts/YYYY-MM-DD-slug.md`. The app normally does this.

```yaml
title: "Data Storage"
date: 2022-01-12T17:00:00+00:00
description: "One sentence."
categories:
  - en
tags: ["Python", "SQL"]
```

Optional: `thumbnail` (picture path, in `assets/img/posts/`) and `thumbnail_alt` (what it shows). Without a picture, the posts list shows a tile with the first two tags. To link a post to a project, add the project's `post_tag` to the post's `tags`. The app does not write these fields, so posts must look right without them.

A post with `code_folder` links by itself to the page whose `life_os_project` is the first part of `code_folder`, and that page wins over a `post_tag` match.

A far-future date, such as 2999-01-01, means "not published". Leave those dates alone.

**Project (portfolio item)**: `_portfolio/<name>.md`. With a real screenshot, put it in `assets/img/portfolio/` and use `thumbnail` and `thumbnail_alt`. Without one, use `picture_words` instead: a few words shown on a plain tile. The filters on `/portfolio` use `tools`. `topics` have no button, but links such as `/portfolio?cat=ETL` work with both. Reuse existing names. The first paragraph shows next to the picture, the rest below.

```yaml
title: "FIFA data pull"
post_tag: "FIFA data pull"   # short name; posts with this tag link here
main_tool: python            # "tableau" makes the button say "Open the dashboard"
tools:
  - Python
topics:
  - ETL
date: 2025-07-01T00:00:00+00:00
location: https://github.com/...   # code or Tableau link
# button_label: "Play the game"    # optional, replaces the usual button text
description: "One short sentence."
order: 70                    # position in the list, lowest first
picture_words: "FIFA match data"
```

`/portfolio-embed` is shown inside another website of the owner, which sets the frame height from the message that page sends. Keep that message.

**Program page**: `_programs/<tool>.md` with `title`, `categories` (`installation`, `signup`), `language` (`en`) and `program` (the tool's name in lowercase).

**Scripts on one page**: list them under `include_scripts` in the front matter, as in `_portfolio/nba_stat_race_dash.md`.

## Google Knowledge

Retired in December 2026. `/google-knowledge` only shows a short note, so old links keep working. The collected news is in the separate `data-playground-data` repo.
