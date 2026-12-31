BAD_URL_PARTS = ["/s?k=", "/market/", "/browse/", "/collections/", "/search", "/w/", "/clp/", "/shop/",
                 "runrepeat.com", "reddit.com", "youtube.com"]

def looks_like_product(url):
    return not any(part in url for part in BAD_URL_PARTS)