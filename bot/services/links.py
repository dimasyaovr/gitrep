import secrets
from collections import OrderedDict

_MAX = 500
_links: OrderedDict[str, str] = OrderedDict()


def put(url: str) -> str:
    token = secrets.token_urlsafe(6)
    _links[token] = url
    while len(_links) > _MAX:
        _links.popitem(last=False)
    return token


def get(token: str) -> str | None:
    return _links.get(token)