from __future__ import annotations

from fastapi import Request
from starlette.routing import NoMatchFound


class ShortLinkService:
    DEFAULT_PRIMARY_ROUTE = "redirect_code"

    def __init__(self, route_name: str = DEFAULT_PRIMARY_ROUTE, force_https: bool = True):
        self.route_name = route_name
        self.force_https = force_https

    def make(self, *, code: str, request: Request) -> str:
        try:
            url = str(request.url_for(self.route_name, code=code))
        except NoMatchFound:
            url = str(request.url_for(self.DEFAULT_PRIMARY_ROUTE, code=code))

        if self.force_https and url.startswith("http://"):
            url = "https://" + url[len("http://") :]

        return url
