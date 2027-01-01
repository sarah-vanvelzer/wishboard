def group_gifts(rows):
    grouped = {}
    for r in rows:
        theme = grouped.setdefault(r["theme_id"], {
            "theme": r["theme"],
            "cluster": r["cluster"],
            "giftability": r["giftability"],
            "reason": r["reason"],
            "size": r["size"],
            "gifts": [],
        })
        theme["gifts"].append({"name": r["name"], "why": r["why"], "link": r["link"]})
    return list(grouped.values())