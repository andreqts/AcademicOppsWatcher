"""Turn a Brave /go/v1/ link token into the real URL; isolates Brave's page format (issue #1)."""

import html
import re
from urllib.parse import urlsplit

import requests

BRAVE_URL = "https://search.brave.com"
REDIRECT_PREFIX = "/go/v1/"
HEADERS = {"User-Agent": "Mozilla/5.0"}
TIMEOUT_SECONDS = 30
LINK_PATTERN = re.compile(r"""href=(?P<quote>["'])(?P<url>https?://.+?)(?P=quote)""", re.DOTALL)


class ResolveError(Exception):
    pass


def is_redirect(url: str) -> bool:
    return url.startswith(REDIRECT_PREFIX)


def _is_on_site(url: str, site: str) -> bool:
    try:
        host = urlsplit(url).hostname or ""
    except ValueError:
        return False
    return host == site or host.endswith(f".{site}")


def resolve(url: str, source_site: str) -> str:
    try:
        response = requests.get(BRAVE_URL + url, headers=HEADERS, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.RequestException as e:
        raise ResolveError(f"{type(e).__name__}: {e}") from e
    links = {html.unescape(m["url"]) for m in LINK_PATTERN.finditer(response.text)}
    matches = [u for u in links if _is_on_site(u, source_site)]
    # hazard: Brave answers 200 for expired tokens too; only a single site link counts (P1-AC27).
    if len(matches) != 1:
        raise ResolveError(f"expected 1 link on {source_site}, found {len(matches)}")
    return matches[0]
