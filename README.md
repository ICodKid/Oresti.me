# Oresti.me — Field Notes

The academic-style redesign of Oresti.me. This is a complete, portable static
blog: no database, Node.js runtime, tracking scripts or paid hosting required.

## Included posts

- From Motra to openGym: Taking Back My Workout Data — 1 January 2027
- Beach Bar — TryHackMe Write-up — 1 August 2026
- Turning an Old MacBook into a Proxmox Server — 11 September 2025
- Building and Testing My Pwnagotchi — 10 September 2025

The three older posts have been rewritten for clarity while retaining the
original experiences, dates, technical findings and project photos. The
openGym article retains its original text and figures. Challenge flags remain
masked. The original CTF's plaintext lab password is not repeated in the
rewritten text. Old article paths and legacy /blog/ paths redirect to their
corresponding articles.

## Preview immediately

The generated website is already in `dist/`. From this folder run:

```sh
python3 -m http.server 8080 --directory dist
```

Open http://localhost:8080. Serve it over HTTP rather than opening individual
HTML files directly, because its navigation uses root-relative URLs.

## Publish to the existing GitHub Pages website

The package includes `.github/workflows/pages.yml`. It generates the static
site and uploads only `dist/` to GitHub Pages. The custom-domain file is already
set to `oresti.me`. Do not change your domain's DNS for this redesign if the
existing site is already correctly configured.

The following replacement workflow is intended for a **fresh clone**. It creates
a separate review branch, preserving the existing main branch and Git history.
The `git rm` command removes the previous tracked website files from this new
branch only. Do not run it in a repository that contains uncommitted work.

```sh
git clone https://github.com/ICodKid/Oresti.me.git Oresti.me
cd Oresti.me
git switch -c academic-redesign
git rm -r -- .
unzip ~/Downloads/Oresti.me-Field-Notes.zip -d .
git add -A
git commit -m "Redesign blog as Field Notes"
git push -u origin academic-redesign
```

On GitHub, open a pull request from `academic-redesign` to `main` and review the
changes before merging. Under **Settings → Pages**, choose **GitHub Actions**
as the source and keep the existing custom domain. Once merged, the supplied
workflow deploys the new site. Check the Actions run and then visit oresti.me.

Remove the old Astro-specific workflows as part of the replacement (the fresh
clone instructions above already do this). The old theme is no longer needed.

For another static host, simply upload the contents of `dist/` to the document
root. This package is configured for a custom domain at the root path, not a
GitHub project URL beneath a repository-name subdirectory.

## Write and publish a new article

Create another file in `content/`, with front matter at the top. Example:

```markdown
---
title: My Next Project
published: 2027-02-01
description: A brief description of the article.
slug: my-next-project
tags: [Linux, Homelab]
category: Homelab
draft: false
---

Write the introduction here.

## What I built

Your article content.
```

Images can be placed in `assets/`, then referenced with `image: /assets/example.webp`,
`image_alt:` and `image_caption:` in the front matter. Use standard Markdown for
headings, links, images, fenced code, tables and lists.

Articles are sorted automatically by date. The archive, search, RSS feed,
sitemap and article pages are generated from the Markdown. Add
`draft: true` to prevent an unfinished article from being published.

To build locally, install Pandoc and PyYAML, then run:

```sh
python3 build.py
python3 test_site.py
```

On CachyOS/Arch Linux:

```sh
sudo pacman -S pandoc python-yaml
```

The GitHub Actions workflow installs the dependencies automatically; you do not
need to install them just to publish the prepared ZIP.

## Files

- `content/` — editable articles
- `assets/` — stylesheet, favicon and project pictures
- `build.py` — static site generator
- `dist/` — generated, deployment-ready site
- `test_site.py` — checks generated pages, links, feeds and redirects
- `.github/workflows/pages.yml` — automatic Pages deployment

## Licensing and migration

The article licensing remains CC BY-NC-SA 4.0, as declared in the previous
site. The original Fuwari theme license notice is retained in
`ORIGINAL-THEME-LICENSE.txt`. The article photographs are the existing project
photographs, re-encoded to WebP for faster loading with metadata stripped.

Source migrated from the existing Oresti.me repository at commit
`3701dffe13d79ecbf7276acd82ba8dfaa651081e`. This package does not change that
repository until you choose to commit and publish it.
