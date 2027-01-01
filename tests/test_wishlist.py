from app.wishlist import group_gifts


# Makes a fake database row
def make_row(theme_id, theme, name):
    return {
        "theme_id": theme_id, "theme": theme, "cluster": 0, "giftability": 9,
        "reason": "", "size": 10, "name": name, "why": "", "link": "",
    }


def test_groups_gifts_from_same_theme():
    # Two gifts, same theme
    rows = [
        make_row(1, "Running", "Socks"),
        make_row(1, "Running", "Vest"),
    ]

    result = group_gifts(rows)

    # One theme, with both gifts inside it
    assert len(result) == 1
    assert len(result[0]["gifts"]) == 2


def test_keeps_different_themes_separate():
    # Two gifts, different themes
    rows = [
        make_row(1, "Running", "Socks"),
        make_row(2, "Baking", "Scale"),
    ]

    result = group_gifts(rows)

    assert len(result) == 2


def test_no_rows_gives_empty_list():
    assert group_gifts([]) == []