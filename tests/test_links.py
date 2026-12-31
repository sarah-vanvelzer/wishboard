from app.links import looks_like_product


def test_accepts_product_page():
    assert looks_like_product("https://example.com/products/trail-socks") == True


def test_rejects_search_page():
    assert looks_like_product("https://example.com/s?k=trail+socks") == False


def test_rejects_reddit():
    assert looks_like_product("https://reddit.com/r/trailsocks") == False