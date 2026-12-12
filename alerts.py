import os, json, time, urllib.request, xml.etree.ElementTree as ET
# feed -> webhook secret name
FEEDS = {
  "https://www.reddit.com/r/PokemonRestocks/new/.rss": "WH_POKEMON_RESTOCKS",
  "https://www.reddit.com/r/PKMNTCGDeals/new/.rss": "WH_TCG_DROPS",
  "https://www.reddit.com/r/priceglitch/new/.rss": "WH_PRICE_GLITCHES",
  "https://www.reddit.com/r/freebies/new/.rss": "WH_FREE_CHECKOUTS",
  "https://www.reddit.com/r/AwesomeFreebies/new/.rss": "WH_FREE_CHECKOUTS",
  "https://www.reddit.com/r/fastfood/search.rss?q=deal+OR+free+OR+promo&restrict_sr=1&sort=new": "WH_FOOD_HACKS",
  "https://www.reddit.com/r/UberEATS/search.rss?q=promo+code&restrict_sr=1&sort=new": "WH_PROMO_CODES",
  "https://www.reddit.com/r/beermoney/new/.rss": "WH_MONEY_HACKS",
  "https://www.reddit.com/r/needoh/new/.rss": "WH_NEEDOH",
  "https://www.reddit.com/r/RestockAlerts/new/.rss": "WH_RESTOCK_ALERTS",
}
NS = {"a": "http://www.w3.org/2005/Atom"}
SEEN_FILE = "seen.json"
seen = set(json.load(open(SEEN_FILE))) if os.path.exists(SEEN_FILE) else set()
first_run = not seen
UA = {"User-Agent": "jappwrld-alerts/1.0 (github actions)"}
def post(url, content):
    req = urllib.request.Request(url, data=json.dumps({"content": content[:1990]}).encode(),
                                 headers={"Content-Type": "application/json", **UA})
    urllib.request.urlopen(req, timeout=20); time.sleep(1.2)
for feed, secret in FEEDS.items():
    hook = os.environ.get(secret)
    if not hook: continue
    try:
        xml = urllib.request.urlopen(urllib.request.Request(feed, headers=UA), timeout=20).read()
        entries = ET.fromstring(xml).findall("a:entry", NS)
    except Exception as e:
        print("feed error", feed, e); continue
    for e in reversed(entries[:10]):
        eid = e.findtext("a:id", namespaces=NS)
        if not eid or eid in seen: continue
        seen.add(eid)
        if first_run: continue  # don't flood on first run
        title = e.findtext("a:title", namespaces=NS) or ""
        link = e.find("a:link", NS).get("href")
        try: post(hook, f"🚨 **{title}**\n• Posted: {e.findtext('a:updated', namespaces=NS) or ''}\n• Link: {link}")
        except Exception as ex: print("post error", ex)
json.dump(sorted(seen)[-3000:], open(SEEN_FILE, "w"))
