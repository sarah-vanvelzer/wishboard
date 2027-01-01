from app.links import is_mens, looks_like_product, matches_name


def test_accepts_product_page():
    assert looks_like_product("https://example.com/products/trail-socks") == True


def test_rejects_search_page():
    assert looks_like_product("https://example.com/s?k=trail+socks") == False


def test_rejects_reddit():
    assert looks_like_product("https://reddit.com/r/trailsocks") == False


def test_rejects_article():
    assert looks_like_product("https://www.vogue.com/article/fall-2026-dress-trends") == False


def test_title_must_match_the_gift():
    assert matches_name("Garmin Forerunner 165", "Garmin Forerunner 165 Running Watch") == True
    assert matches_name("Garmin Forerunner 165", "Nike Pegasus Running Shoes") == False


def test_rejects_secondhand_listing():
    assert looks_like_product("https://poshmark.com/listing/linen-shirt-123") == False


def test_spots_mens_but_not_womens():
    assert is_mens("https://www.patagonia.com/product/mens-houdini-jacket/24142.html") == True
    assert is_mens("https://www.patagonia.com/product/womens-houdini-jacket/24147.html") == False
    assert is_mens("Women's Trail Running Shoes") == False
