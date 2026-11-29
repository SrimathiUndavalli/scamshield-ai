import ipaddress
from urllib.parse import urlsplit

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly"}
WATCH_WORDS = ["login", "verify", "update", "secure", "kyc", "account", "reward"]


def is_ip_address(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def check_url(url):
    has_scheme = "://" in url
    full_url = url if has_scheme else "http://" + url

    # Reading a badly formed address raises ValueError
    try:
        parts = urlsplit(full_url)
        host = parts.hostname
        port = parts.port
    except ValueError:
        return None

    if parts.scheme not in ("http", "https") or not host or " " in url:
        return None

    is_ip = is_ip_address(host)

    if "." not in host and not is_ip:
        return None

    signs = []

    if has_scheme and parts.scheme == "http":
        signs.append("Uses HTTP, so the connection is not encrypted.")

    if is_ip:
        signs.append("Uses a number (IP address) instead of a website name.")

    if "@" in parts.netloc:
        signs.append("Has '@' in the address, which can disguise the real destination.")

    if "xn--" in host or not host.isascii():
        signs.append("Uses international characters. Check for look-alike letters.")

    if not is_ip and len(host.split(".")) >= 5:
        signs.append("Has many parts in the website name.")

    if host.removeprefix("www.") in SHORTENERS:
        signs.append("Uses a link shortener, which hides the final destination.")

    if host.replace("xn--", "").count("-") >= 2:
        signs.append("Has several hyphens in the website name.")

    words = [word for word in WATCH_WORDS if word in url.lower()]
    if words:
        signs.append("Contains words to be careful with: " + ", ".join(words))

    if port not in (None, 80, 443):
        signs.append("Uses an unusual port number.")

    if len(url) > 100:
        signs.append("The address is very long.")

    return {"host": host, "signs": signs}