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
from datetime import datetime
STYLE = {  # secret -> (label, color)
  "WH_POKEMON_RESTOCKS": ("⚡ Pokémon Restock", 0xFFCB05), "WH_TCG_DROPS": ("🃏 TCG Deal", 0x3B4CCA),
  "WH_PRICE_GLITCHES": ("🔥 Price Glitch", 0xE74C3C), "WH_FREE_CHECKOUTS": ("🆓 Freebie", 0x2ECC71),
  "WH_FOOD_HACKS": ("🍔 Food Deal", 0xE67E22), "WH_PROMO_CODES": ("🎟️ Promo Code", 0x9B59B6),
  "WH_MONEY_HACKS": ("💰 Money Hack", 0xF1C40F), "WH_NEEDOH": ("🧸 NeeDoh", 0xFF69B4),
  "WH_RESTOCK_ALERTS": ("👟 Restock", 0x1ABC9C)}
def post(url, secret, title, link, ts):
    label, color = STYLE.get(secret, ("🚨 Alert", 0x5865F2))
    try: when = datetime.fromisoformat(ts.replace("Z", "+00:00")).isoformat()
    except Exception: when = None
    embed = {"author": {"name": label}, "title": title[:250], "url": link, "color": color,
             "fields": [{"name": "Link", "value": f"[Open deal]({link})", "inline": True}],
             "footer": {"text": "JAPPWRLD Alerts · act fast, deals can end anytime"}}
    if when: embed["timestamp"] = when
    req = urllib.request.Request(url, data=json.dumps({"username": "JAPPWRLD Alerts", "embeds": [embed]}).encode(),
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
        try: post(hook, secret, title, link, e.findtext("a:updated", namespaces=NS) or "")
        except Exception as ex: print("post error", ex)
json.dump(sorted(seen)[-3000:], open(SEEN_FILE, "w"))
