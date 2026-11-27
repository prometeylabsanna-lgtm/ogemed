"""Prefix internal site URLs with the active language (/en/, /ru/).

Ukrainian (default) stays unprefixed. External URLs, media/static, admin,
payments and i18n endpoints are left unchanged. Used by the |localize_url
template filter and LocalizeInternalLinksMiddleware so hardcoded hrefs in
CMS/DB content keep the visitor on the current language.
"""

from __future__ import annotations

import re
from urllib.parse import urlparse

from django.conf import settings
from django.utils.translation import get_language

from apps.core.breadcrumbs import translate_path_for_language

_URL_ATTR_NAMES = (
    "href",
    "action",
    "hx-get",
    "hx-post",
    "hx-put",
    "hx-patch",
    "hx-delete",
    "hx-push-url",
    "hx-replace-url",
)
_ATTR_NAMES_RE = "|".join(re.escape(name) for name in _URL_ATTR_NAMES)
_QUOTE_CLASS = "[" + '"' + "'" + "]"
_ATTR_RE = re.compile(
    r"(?P<pre>(?:" + _ATTR_NAMES_RE + r")\s*=\s*)(?P<q>" + _QUOTE_CLASS + r")(?P<url>.*?)(?P=q)",
    flags=re.IGNORECASE,
)

_SCHEMELESS = ("#", "mailto:", "tel:", "javascript:", "data:", "vbscript:")


def _skip_prefixes() -> tuple[str, ...]:
    prefixes = [
        "/static/",
        "/media/",
        "/i18n/",
        "/healthz",
        "/robots.txt",
        "/sitemap.xml",
        "/admin",
        "/payments/",
    ]
    static_url = (getattr(settings, "STATIC_URL", None) or "/static/").strip()
    media_url = (getattr(settings, "MEDIA_URL", None) or "/media/").strip()
    for value in (static_url, media_url):
        if value.startswith("/") and value not in prefixes:
            prefixes.append(value)
    admin = (getattr(settings, "ADMIN_URL", "admin") or "admin").strip("/")
    if admin:
        prefixes.append(f"/{admin}/")
        prefixes.append(f"/{admin}")
    return tuple(prefixes)


def localize_internal_url(url: str | None, language: str | None = None) -> str:
    """Return *url* with /en/ or /ru/ prefix when it is an internal site path."""
    if url is None:
        return ""
    raw = str(url).strip()
    if not raw:
        return raw

    lowered = raw.lower()
    if lowered.startswith(_SCHEMELESS) or raw.startswith("//"):
        return raw

    parsed = urlparse(raw)
    if parsed.scheme in {"http", "https"}:
        return raw
    if parsed.scheme:
        return raw
    if not raw.startswith("/"):
        return raw

    path = parsed.path or "/"
    for prefix in _skip_prefixes():
        if path == prefix.rstrip("/") or path.startswith(prefix):
            return raw

    language = (language or get_language() or "uk")[:2]
    return translate_path_for_language(raw, language)


def localize_urls_in_html(html: str | None, language: str | None = None) -> str:
    """Rewrite in-site href/action/hx-* attribute values inside an HTML fragment."""
    if not html:
        return html or ""
    language = (language or get_language() or "uk")[:2]

    def repl(match: re.Match[str]) -> str:
        return (
            f"{match.group('pre')}{match.group('q')}"
            f"{localize_internal_url(match.group('url'), language)}"
            f"{match.group('q')}"
        )

    return _ATTR_RE.sub(repl, html)
