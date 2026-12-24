#!/usr/bin/env python3
"""Quick checks on the built site in _site/. Run through: _tools/site.sh check"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"
HOST = "data-playground.github.io"
MUST_EXIST = ["/", "/archive/", "/portfolio", "/programs/", "/google-knowledge", "/pages/about",
              "/categories", "/tags", "/languages", "/404.html", "/feed.xml", "/sitemap.xml", "/boleiro/"]
MUST_NOT_EXIST = ["AGENTS.md", "AGENTS.html", "CLAUDE.md", "CLAUDE.html",
                  "boleiro/AGENTS.md", "boleiro/AGENTS.html", "_tools"]

# Problems that were already on the live site. Remove a line once it is fixed; never add one to hide a new problem.
KNOWN_BROKEN_LINKS = {
    "/about/",       # main menu, _data/navigation.yml; the page is at /pages/about
    "/sample-page",  # redirect in _posts/pt/2018-02-24-sample-page-1.md
}

errors = []


def resolves(path):
    """Same rules as GitHub Pages: exact file, path + .html, or folder with index.html."""
    p = SITE / unquote(path).lstrip("/")
    if path.endswith("/"):
        return (p / "index.html").is_file()
    return p.is_file() or Path(f"{p}.html").is_file() or (p / "index.html").is_file()


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in ("href", "src") and tag in ("a", "link", "script", "img", "source", "iframe"):
                self.found.add(value.strip())


def check_pages():
    for path in MUST_EXIST:
        if not resolves(path):
            errors.append(f"missing page: {path}")
    for name in MUST_NOT_EXIST:
        if (SITE / name).exists():
            errors.append(f"should not be published: {name}")
    for name in ("feed.xml", "sitemap.xml"):
        try:
            ET.parse(SITE / name)
        except (OSError, ET.ParseError) as e:
            errors.append(f"{name} is not valid XML: {e}")
    knowledge = SITE / "google-knowledge.html"
    if knowledge.is_file() and knowledge.stat().st_size < 100_000:
        errors.append("google-knowledge.html is almost empty: is the data submodule checked out?")


def check_links():
    broken = {}
    for page in SITE.rglob("*.html"):
        rel = page.relative_to(SITE).as_posix()
        parser = Links()
        parser.feed(page.read_text(encoding="utf-8", errors="replace"))
        for link in parser.found:
            url = urlsplit(urljoin(f"https://{HOST}/{rel}", link))
            if url.scheme in ("http", "https") and url.netloc == HOST and not resolves(url.path or "/"):
                broken.setdefault(url.path, []).append(rel)
    for path, pages in sorted(broken.items()):
        if path not in KNOWN_BROKEN_LINKS:
            errors.append(f"broken link: {path} (in {len(pages)} page(s), e.g. {pages[0]})")
    for path in sorted(KNOWN_BROKEN_LINKS - broken.keys()):
        print(f"note: {path} is no longer broken, remove it from KNOWN_BROKEN_LINKS")


def check_posts():
    """The owner's publishing app relies on these; see "Must not change" in AGENTS.md."""
    config = (ROOT / "_config.yml").read_text(encoding="utf-8")
    if not re.search(r"^  posts:\s*\n(?:    .*\n)*?    permalink: /:collection/:title\s*$", config, re.M):
        errors.append("_config.yml: the posts permalink must stay /:collection/:title")
    now = datetime.now(timezone.utc)
    for post in sorted((ROOT / "_posts").rglob("*.md")):
        name = re.fullmatch(r"(\d{4}-\d{2}-\d{2})-(.+)\.md", post.name)
        if not name:
            errors.append(f"post file name is not YYYY-MM-DD-slug.md: {post.name}")
            continue
        text = post.read_text(encoding="utf-8")
        date = re.search(r"^date:\s*[\"']?(\d{4}-\d{2}-\d{2})", text, re.M)
        day = datetime.strptime(date[1] if date else name[1], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        built = resolves(f"/posts/{name[2]}")
        if day.date() < now.date() and not built and "published: false" not in text:
            errors.append(f"post was not built: {post.name}")
        if day > now and built:
            errors.append(f"future-dated post was published: {post.name}")


def check_life_os_id():
    """A post that has life_os_id on main must keep the same line."""
    def git(*args):
        return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)

    if git("rev-parse", "--verify", "-q", "origin/main").returncode:
        print("note: no origin/main here, life_os_id lines were not compared")
        return
    # Compare with the point where this branch started, so newer posts on main do not count.
    base = git("merge-base", "HEAD", "origin/main").stdout.strip() or "origin/main"
    for line in git("grep", "-E", "^life_os_id:", base, "--", "_posts").stdout.splitlines():
        _, path, value = line.split(":", 2)
        post = ROOT / path
        if not post.is_file():
            errors.append(f"post with life_os_id was moved or deleted: {path}")
        elif value.strip() not in [x.strip() for x in post.read_text(encoding="utf-8").splitlines()]:
            errors.append(f"life_os_id was changed or removed: {path}")


if not (SITE / "index.html").is_file():
    sys.exit("No build in _site/. Run: _tools/site.sh check")
for check in (check_pages, check_links, check_posts, check_life_os_id):
    check()
if errors:
    print("\n".join(f"FAIL {e}" for e in errors))
    sys.exit(f"{len(errors)} problem(s)")
print("Site check passed")
