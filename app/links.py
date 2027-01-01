import re
import urllib.error
import urllib.request

# Pages that are never a single product
BAD_URL_PARTS = ["/s?k=", "/market/", "/browse/", "/collections/", "/search", "/w/", "/clp/", "/shop/",
                 "/article", "/blog", "/reviews/", "/best-",
                 "runrepeat.com", "reddit.com", "youtube.com",
                 # Secondhand listings: one person's used item, gone once it sells
                 "poshmark.", "ebay.", "depop.", "mercari.", "thredup.", "therealreal.", "vinted."]

# What shops usually put in the link to one product: amazon /dp/, etsy /listing/, walmart /ip/...
PRODUCT_URL_PARTS = ["/dp/", "/gp/product/", "/products/", "/product/", "/p/", "/pd/", "/ip/", "/listing/", "/t/"]

# Words too common to prove that two names are the same product
COMMON_WORDS = {"the", "and", "for", "with", "women", "womens", "gift"}


# Matches mens, men's and "for men", but not women's
MENS = re.compile(r"(?<!wo)\bmen'?s?\b", re.IGNORECASE)


def is_mens(text):
    return bool(MENS.search(text.replace("’", "'")))


def looks_like_product(url):
    if any(part in url for part in BAD_URL_PARTS):
        return False
    return any(part in url for part in PRODUCT_URL_PARTS)


def get_words(text):
    words = re.findall(r"[a-z0-9]+", text.lower().replace("'", "").replace("’", ""))
    return {w for w in words if len(w) > 2 or w.isdigit()} - COMMON_WORDS


def matches_name(name, title):
    """True if at least half of the gift's words are in the page title."""
    words = get_words(name)
    return bool(words) and len(words & get_words(title)) >= len(words) / 2


def link_works(url):
    """False if the page is gone. Shops that block scripts still count as working."""
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=10):
            return True
    except urllib.error.HTTPError as e:
        return e.code not in (404, 410)
    except Exception:
        return False
