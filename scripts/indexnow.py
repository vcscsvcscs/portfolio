"""Tell IndexNow (Bing, Yandex, Seznam, Naver, ...) which pages changed.

  python scripts/indexnow.py --since <commit>   pages changed between <commit> and HEAD
  python scripts/indexnow.py --all              every page in the live sitemap
  add --dry-run to list the URLs without submitting

Run it after the site is deployed: IndexNow checks the key file on the live site.
The key is public by design. It lives in static/<key>.txt.
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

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


def sitemap_urls():
    def locs(url):
        return re.findall(r"<loc>([^<]+)</loc>", fetch(url)[1])

    return [page for child in locs(SITE + "sitemap.xml") for page in locs(child)]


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


def changed_urls(since):
    if git("cat-file", "-e", f"{since}^{{commit}}") is None:  # new branch or force push
        since = "HEAD^"
    diff = git("diff", "--name-status", "--no-renames", since, "HEAD")
    if diff is None:
        sys.exit(f"Could not diff {since}..HEAD")
    changes = [line.split("\t", 1) for line in diff.splitlines()]
    live = sitemap_urls()
    if ["A", KEY_FILE] in changes:
        print("The IndexNow key is new, so this is the first submission: sending every page.")
        return live
    urls = set()
    for status, path in changes:
        url = page_url(path)
        # Pages missing from the sitemap are drafts or noindex. Deleted ones are worth reporting.
        if url and (url in live or (status == "D" and "/categories/" not in url and "/authors/" not in url)):
            urls.add(url)
    return sorted(urls)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true")
    group.add_argument("--since", metavar="COMMIT")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    urls = sitemap_urls() if args.all else changed_urls(args.since)
    print(f"{len(urls)} URL(s)")
    print("\n".join(urls))
    if args.dry_run or not urls:
        return

    key_url = f"{SITE}{KEY}.txt"
    try:
        served = fetch(key_url)[1].strip()
    except urllib.error.HTTPError as error:
        sys.exit(f"{key_url} returned {error.code}. Deploy the site first.")
    if served != KEY:
        sys.exit(f"{key_url} does not contain the key.")

    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": key_url, "urlList": urls}).encode()
    try:
        status, _ = fetch(ENDPOINT, body)
    except urllib.error.HTTPError as error:
        sys.exit(f"IndexNow rejected the submission: {error.code} {error.read().decode('utf-8', 'replace')}")
    print(f"IndexNow accepted the submission ({status}).")


if __name__ == "__main__":
    main()
