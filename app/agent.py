import json
import time
from datetime import date

from ddgs import DDGS
from pydantic import BaseModel
from ddgs.exceptions import DDGSException

from app.links import get_words, is_mens, link_works, looks_like_product, matches_name
from app.naming import call_gemini

class Queries(BaseModel):
    queries: list[str]

class Gift(BaseModel):
    name: str
    why: str
    price: str
    link: str

class GiftList(BaseModel):
    gifts: list[Gift]

class Idea(BaseModel):
    name: str
    brand: str
    kind: str
    why: str

class IdeaList(BaseModel):
    ideas: list[Idea]

def plan_queries(theme_name, reason):
    prompt = f"""It is {date.today().year}. You are shopping for a Christmas gift for a young woman whose Pinterest shows a strong interest in: {theme_name} ({reason}).
Write 3 short web search queries (plain keywords, 3 to 5 words, no quotes or special characters) that would find gift products for this interest.
Each query must be for a completely different kind of product."""
    return json.loads(call_gemini(prompt, schema=Queries))["queries"]

def search(query, n=5, attempts=3):
    for attempt in range(attempts):
        time.sleep(3)
        # Try Canadian results first, then anywhere
        region = "ca-en" if attempt == 0 else "wt-wt"
        try:
            results = DDGS().text(query, region=region, max_results=n)
            return [r for r in results if "bing.com/aclick" not in r["href"]]
        except DDGSException as e:
            print(f"no luck for {query!r} ({e})")
    return []

def suggest_products(theme_name, results):
    lines = "\n".join(f"- {r['title']} | {r['body'][:200]}" for r in results)
    prompt = f"""Interest: {theme_name}
Gift guide search results:
{lines}

Suggest 10 SPECIFIC products as Christmas gifts for this interest. Use the results for inspiration, but add products you know too.
Every product must be a different "kind" and from a different "brand". For a runner: one watch, one pair of shoes, one book, one foam roller, never three bags.
"kind": the type of product in one or two plain words, like "shoes", "necklace" or "book".
Each "name" must be a real brand + product name (e.g. "Garmin Forerunner 165", "Lululemon Align Leggings"), never a category like "running gear".
The brand must be the company that makes the product, never a magazine or review site like Vogue or RTINGS, and never a store that sells many brands like Etsy, Amazon or Nordstrom.
Everything must be new and made for women or unisex.
"why": one short sentence on why it fits, 15 words at most."""
    return json.loads(call_gemini(prompt, schema=IdeaList))["ideas"]

def verify_product(name):
    for r in search(f"{name} buy", n=10):
        link, title = r["href"], r["title"]
        if is_mens(f"{link} {title}"):
            continue
        if looks_like_product(link) and matches_name(name, title) and link_works(link):
            return {"link": link, "source": title}
    return None


GIFTS_PER_THEME = 3

# These sell other brands' products, so they can't be the brand
STORES = {"etsy", "amazon", "nordstrom", "walmart", "target", "ebay"}


def names_a_store(name):
    return name.lower().split()[0] in STORES


def same_gift(a, b):
    """True if two names share at least half their words, in any order."""
    words_a, words_b = get_words(a), get_words(b)
    return len(words_a & words_b) >= len(words_a | words_b) / 2


def same_type(a, b):
    """True if two ideas are the same kind of product or the same brand."""
    for field in ("kind", "brand"):
        words_a, words_b = get_words(a.get(field, "")), get_words(b.get(field, ""))
        # "tote bag" and "transition bag" share a word, so they count as the same kind
        if {w.rstrip("s") for w in words_a} & {w.rstrip("s") for w in words_b}:
            return True
    return False


def find_gifts(theme_name, reason):
    queries = plan_queries(theme_name, reason)
    results = []
    for q in queries:
        results.extend(search(q))
    print("queries:", queries, "| results:", len(results))
    if not results:
        return queries, []
    gifts = []
    for idea in suggest_products(theme_name, results):
        if len(gifts) == GIFTS_PER_THEME:
            break
        name = idea["name"].strip()
        if not name or names_a_store(name):
            print("dropped (store, not a brand):", name)
            continue
        if any(same_gift(name, g["name"]) or same_type(idea, g) for g in gifts):
            print("dropped (too similar):", name)
            continue
        found = verify_product(name)
        if found and any(found["link"] == g["link"] for g in gifts):
            print("dropped (duplicate link):", name)
            continue
        if found:
            gifts.append({**idea, **found})
        else:
            print("dropped (not found):", name)
    return queries, gifts