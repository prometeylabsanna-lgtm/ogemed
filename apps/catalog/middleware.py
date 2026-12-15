"""Один 301 зі старого slug на поточний URL (без ланцюжків), з мовним префіксом і query string."""
from __future__ import annotations

from .slug_redirects import KIND_BY_SECTION, PATH_RE, build_redirect, fallback_pk_suffix, resolve


class SlugRedirectMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def _match(self, request):
        if request.method not in ("GET", "HEAD"):
            return None
        m = PATH_RE.match(request.path_info)
        if not m:
            return None
        return m.group("lang") or "", KIND_BY_SECTION[m.group("section")], m.group("slug")

    def __call__(self, request):
        matched = self._match(request)
        if matched is None:
            return self.get_response(request)
        lang, kind, slug = matched
        try:
            target = resolve(kind, slug)
        except Exception:  # редирект не має ламати сайт
            target = None
        if target:
            return build_redirect(request, lang, target)
        response = self.get_response(request)
        if response.status_code == 404:
            try:
                target = fallback_pk_suffix(kind, slug)
            except Exception:
                target = None
            if target:
                return build_redirect(request, lang, target)
        return response
