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


def test_find_gifts_skips_duplicates_and_stores(monkeypatch):
    names = ["Society6 Plant Wall Art", "Society6 Wall Art Plant", "Etsy Plant Lamp", "Umbra Hanging Planter"]
    ideas = [{"name": name, "why": ""} for name in names]
    monkeypatch.setattr(agent, "plan_queries", lambda theme_name, reason: ["plant decor"])
    monkeypatch.setattr(agent, "search", lambda query, n=5: [{"href": "", "title": "", "body": ""}])
    monkeypatch.setattr(agent, "suggest_products", lambda theme_name, results: ideas)
    monkeypatch.setattr(agent, "verify_product", lambda name: {"link": name, "source": ""})

    queries, gifts = agent.find_gifts("Room Decor", "easy to buy")

    assert [g["name"] for g in gifts] == ["Society6 Plant Wall Art", "Umbra Hanging Planter"]


def test_find_gifts_picks_different_kinds_and_brands(monkeypatch):
    ideas = [
        {"name": "Zoot Transition Tri Bag", "brand": "Zoot", "kind": "bag", "why": ""},
        {"name": "Orca Openwater Backpack", "brand": "Orca", "kind": "transition bags", "why": ""},
        {"name": "Garmin Forerunner 165", "brand": "Garmin", "kind": "watch", "why": ""},
        {"name": "Garmin HRM Strap", "brand": "Garmin", "kind": "heart monitor", "why": ""},
        {"name": "Hoka Clifton 10", "brand": "Hoka", "kind": "shoes", "why": ""},
    ]
    monkeypatch.setattr(agent, "plan_queries", lambda theme_name, reason: ["triathlon"])
    monkeypatch.setattr(agent, "search", lambda query, n=5: [{"href": "", "title": "", "body": ""}])
    monkeypatch.setattr(agent, "suggest_products", lambda theme_name, results: ideas)
    monkeypatch.setattr(agent, "verify_product", lambda name: {"link": name, "source": ""})

    queries, gifts = agent.find_gifts("Triathlon", "easy to buy")

    assert [g["kind"] for g in gifts] == ["bag", "watch", "shoes"]
