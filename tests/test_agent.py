from app import agent


def test_verify_skips_bad_links(monkeypatch):
    # Fake search results: a bad link first, then a good one
    fake_results = [
        {"href": "https://reddit.com/r/running", "title": "Reddit thread"},
        {"href": "https://example.com/products/socks", "title": "Trail Socks"},
    ]
    # Swap the real search for one that returns our fake results
    monkeypatch.setattr(agent, "search", lambda query, n=5: fake_results)
    # Pretend the page loads, so the test never goes online
    monkeypatch.setattr(agent, "link_works", lambda url: True)

    result = agent.verify_product("Trail Socks")

    assert result["link"] == "https://example.com/products/socks"


def test_verify_returns_none_when_all_links_are_bad(monkeypatch):
    fake_results = [
        {"href": "https://reddit.com/r/running", "title": "Reddit thread"},
    ]
    monkeypatch.setattr(agent, "search", lambda query, n=5: fake_results)

    assert agent.verify_product("Trail Socks") is None


def test_find_gifts_returns_no_gifts_when_search_fails(monkeypatch):
    # Fake the Gemini step too, and make search find nothing
    monkeypatch.setattr(agent, "plan_queries", lambda theme_name, reason: ["trail socks"])
    monkeypatch.setattr(agent, "search", lambda query, n=5: [])

    queries, gifts = agent.find_gifts("Trail Running", "easy to buy")

    assert gifts == [] # Nothing found, so no gifts returned
