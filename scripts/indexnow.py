"""Tell IndexNow (Bing, Yandex, Seznam, Naver, ...) which pages changed.

  python scripts/indexnow.py --since <commit>   pages changed between <commit> and HEAD
  python scripts/indexnow.py --all              every indexable page
  add --dry-run to list the URLs without submitting

Run it after the site is deployed: IndexNow checks the key file on the live site.
The page list comes from content/, not the live sitemap, because Cloudflare's bot
protection answers 403 to GitHub's runners. The key is public by design. It lives in static/<key>.txt.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

HOST = "varghacsongor.hu"
SITE = f"https://{HOST}/"
KEY = "5a11d47d14799240eaca93137bffef4b"
KEY_FILE = f"static/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
LANGS = ("de", "es", "fi", "hu")  # English is served from the root


def fetch(url, data=None):
    headers = {"User-Agent": "indexnow-submit/1.0"}
    if data is not None:
        headers["Content-Type"] = "application/json; charset=utf-8"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status, response.read().decode("utf-8", "replace")


def git(*args):
    result = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    return result.stdout if result.returncode == 0 else None


def page_url(path):
    """content/posts/foo.de.md -> https://<host>/de/posts/foo/"""
    match = re.fullmatch(r"content/(.+?)(?:\.(%s))?\.md" % "|".join(LANGS), path)
    if not match:
        return None
    page, lang = match.groups()
    page = re.sub(r"(^|/)_?index$", "", page)
    return SITE + "".join(part + "/" for part in (lang, page) if part)


def is_listing(path):
    """Taxonomy pages are noindex (see layouts/_partials/seo/indexable.html)."""
    return path.startswith(tuple(f"content/{name}/" for name in ("categories", "tags", "series", "authors")))


def is_indexable(path):
    if is_listing(path) or not page_url(path):
        return False
    text = Path(path).read_text(encoding="utf-8")
    front_matter = re.match(r"\ufeff?\+\+\+\s*?\n(.*?)\n\+\+\+", text, re.S)
    return not (front_matter and re.search(r"^(draft|noindex)\s*=\s*true\b", front_matter[1], re.M))


def all_urls():
    pages = {page_url(path) for path in git("ls-files", "content").splitlines() if is_indexable(path)}
    homes = {SITE} | {f"{SITE}{lang}/" for lang in LANGS}  # home pages have no content file
    return sorted(pages | homes)


def changed_urls(since):
    if git("cat-file", "-e", f"{since}^{{commit}}") is None:  # new branch or force push
        since = "HEAD^"
    diff = git("diff", "--name-status", "--no-renames", since, "HEAD")
    if diff is None:
        sys.exit(f"Could not diff {since}..HEAD")
    changes = [line.split("\t", 1) for line in diff.splitlines()]
    if ["A", KEY_FILE] in changes:
        print("The IndexNow key is new, so this is the first submission: sending every page.")
        return all_urls()
    urls = set()
    for status, path in changes:
        if status == "D":  # deleted pages are worth reporting too
            if page_url(path) and not is_listing(path):
                urls.add(page_url(path))
        elif is_indexable(path):
            urls.add(page_url(path))
    return sorted(urls)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true")
    group.add_argument("--since", metavar="COMMIT")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    urls = all_urls() if args.all else changed_urls(args.since)
    print(f"{len(urls)} URL(s)")
    print("\n".join(urls))
    if args.dry_run or not urls:
        return

    key_url = f"{SITE}{KEY}.txt"
    try:
        if fetch(key_url)[1].strip() != KEY:
            sys.exit(f"{key_url} does not contain the key.")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            sys.exit(f"{key_url} was not found. Deploy the site first.")
        print(f"Could not check the key file from here ({error.code}). IndexNow checks it itself.")

    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": key_url, "urlList": urls}).encode()
    try:
        status, _ = fetch(ENDPOINT, body)
    except urllib.error.HTTPError as error:
        sys.exit(f"IndexNow rejected the submission: {error.code} {error.read().decode('utf-8', 'replace')}")
    print(f"IndexNow accepted the submission ({status}).")


if __name__ == "__main__":
    main()
