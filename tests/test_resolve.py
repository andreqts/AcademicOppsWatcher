"""Unit tests for turning Brave link tokens into real URLs (resolve.py)."""

import pytest
import requests

from opportunity_watch import resolve

SITE = "unila.edu.br"
TOKEN = "/go/v1/AbC-123"
REAL_URL = "https://documentos.unila.edu.br/editais/12"
BRAVE_LINK = "https://search.brave.com/help"
HTTP_OK = 200
HTTP_TOO_MANY_REQUESTS = 429


def page(*links):
    return "<title>Check this link</title>" + "".join(f'<a href="{u}">x</a>' for u in links)


@pytest.fixture
def brave(monkeypatch):
    """Fake requests.get: set `outcome` to an exception or a (status, html) pair."""

    class Brave:
        def __init__(self):
            self.outcome = (HTTP_OK, "")
            self.calls = []

    fake = Brave()

    def get(url, headers, timeout):
        fake.calls.append((url, timeout))
        if isinstance(fake.outcome, Exception):
            raise fake.outcome
        response = requests.Response()
        response.status_code, text = fake.outcome
        response._content, response.encoding = text.encode(), "utf-8"
        return response

    monkeypatch.setattr(resolve.requests, "get", get)
    return fake


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (TOKEN, True),
        (REAL_URL, False),
        ("https://unila.edu.br/go/v1/x", False),
        ("/go/v2/x", False),
    ],
)
def test_is_redirect_only_for_brave_link_tokens(url, expected):
    assert resolve.is_redirect(url) is expected


def test_token_is_requested_from_brave_with_a_timeout(brave):
    brave.outcome = (HTTP_OK, page(REAL_URL))
    resolve.resolve(TOKEN, SITE)
    ((url, timeout),) = brave.calls
    assert url == "https://search.brave.com/go/v1/AbC-123"
    assert timeout > 0


@pytest.mark.parametrize(
    ("links", "expected"),
    [
        ([BRAVE_LINK, REAL_URL], REAL_URL),
        (["https://unila.edu.br/e/1"], "https://unila.edu.br/e/1"),
        (["http://unila.edu.br/e/1"], "http://unila.edu.br/e/1"),
        ([REAL_URL, REAL_URL], REAL_URL),
        (["https://unila.edu.br/e?a=1&amp;b=2"], "https://unila.edu.br/e?a=1&b=2"),
        (["https://[broken", REAL_URL], REAL_URL),
        (["https://unila.edu.br/l'aviso"], "https://unila.edu.br/l'aviso"),
    ],
)
def test_single_link_on_the_source_site_is_returned(brave, links, expected):
    brave.outcome = (HTTP_OK, page(*links))
    assert resolve.resolve(TOKEN, SITE) == expected


@pytest.mark.parametrize(
    "outcome",
    [
        (HTTP_OK, "<p>This link could not be opened. It may have expired</p>"),
        (HTTP_OK, page(REAL_URL, "https://unila.edu.br/other")),
        (HTTP_OK, page(REAL_URL) + "<a href='https://unila.edu.br/other'>x</a>"),
        (HTTP_OK, page(REAL_URL, "https://unila.edu.br/\nother")),
        (HTTP_OK, page(BRAVE_LINK, "https://ifpr.edu.br/e/1")),
        (HTTP_OK, page("https://evilunila.edu.br/e/1")),
        (HTTP_OK, page("https://unila.edu.br.example.com/e/1")),
        (HTTP_TOO_MANY_REQUESTS, page(REAL_URL)),
        requests.Timeout("timed out"),
        requests.ConnectionError("refused"),
    ],
    ids=[
        "expired",
        "two-links",
        "two-links-mixed-quotes",
        "two-links-line-break",
        "other-hosts",
        "lookalike",
        "lookalike-suffix",
        "429",
        "timeout",
        "connection-refused",
    ],
)
def test_unusable_answers_raise_resolve_error(brave, outcome):
    brave.outcome = outcome
    with pytest.raises(resolve.ResolveError):
        resolve.resolve(TOKEN, SITE)


def test_link_in_single_quotes_is_returned(brave):
    brave.outcome = (HTTP_OK, f"<a href='{REAL_URL}'>x</a>")
    assert resolve.resolve(TOKEN, SITE) == REAL_URL
