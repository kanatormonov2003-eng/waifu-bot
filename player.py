import time
from storage import load_db, save_db

START_CRYSTALS = 100000
START_DUST = 50
START_GOLD = 500

SELL_PRICE = {"N":50,"R":120,"SR":300,"SSR":800,"UR":2000}

def _ensure_player(db, uid):
    if uid not in db["players"]:
        db["players"][uid] = {
            "crystals": START_CRYSTALS,
            "dust": START_DUST,
            "gold": START_GOLD,
            "waifus": [],
            "inv": {},  # предметы: id->count
            "last_daily": 0,
            "stats": {"pve_wins":0, "pvp_wins":0},
            "pity": {"standard":0, "rateup":0},
            "quests": {}  # ежедневки
        }

def get_player(uid):
    db = load_db(); uid=str(uid); _ensure_player(db, uid); return db["players"][uid]

def _save_player(uid, pdata):
    db = load_db(); uid=str(uid); db["players"][uid]=pdata; save_db(db)

def add_currency(uid, k, n):
    db = load_db(); uid=str(uid); _ensure_player(db, uid)
    db["players"][uid][k] += int(n); save_db(db); return db["players"][uid][k]

def spend_currency(uid, k, n):
    db = load_db(); uid=str(uid); _ensure_player(db, uid)
    if db["players"][uid][k] < n: return False
    db["players"][uid][k] -= int(n); save_db(db); return True

def add_crystals(uid, n): return add_currency(uid, "crystals", n)
def spend_crystals(uid, n): return spend_currency(uid, "crystals", n)
def add_dust(uid, n): return add_currency(uid, "dust", n)
def spend_dust(uid, n): return spend_currency(uid, "dust", n)
def add_gold(uid, n): return add_currency(uid, "gold", n)
def spend_gold(uid, n): return spend_currency(uid, "gold", n)

def can_daily(uid):
    p=get_player(uid); return int(time.time()) - p["last_daily"] >= 23*3600
def claim_daily(uid):
    p=get_player(uid)
    now=int(time.time())
    if now - p["last_daily"] < 23*3600: return False, 0, 0
    p["last_daily"]=now; p["crystals"]+=60; p["gold"]+=200; _save_player(uid,p)
    return True, p["crystals"], p["gold"]

def add_waifu(uid, w):
    p = get_player(uid)
    p["waifus"].append(w); _save_player(uid,p)

def get_team(uid):
    return get_player(uid)["waifus"]

def set_photo(uid, i, j):
    p=get_player(uid); arr=p["waifus"]
    if i<0 or i>=len(arr): return False,"Неверный номер"
    if j<0 or (arr[i]["imgs"] and j>=len(arr[i]["imgs"])): return False,"Неверное фото"
    arr[i]["photo_index"]=j; _save_player(uid,p); return True,""

def toggle_lock(uid, i):
    p=get_player(uid); arr=p["waifus"]
    if i<0 or i>=len(arr): return False,"Неверный номер"
    arr[i]["locked"] = not arr[i].get("locked", False); _save_player(uid,p); return True,arr[i]["locked"]

def toggle_fav(uid, i):
    p=get_player(uid); arr=p["waifus"]
    if i<0 or i>=len(arr): return False,"Неверный номер"
    arr[i]["favorite"] = not arr[i].get("favorite", False); _save_player(uid,p); return True,arr[i]["favorite"]

def sell_waifu(uid, i):
    p=get_player(uid); arr=p["waifus"]
    if i<0 or i>=len(arr): return False,"Неверный номер"
    if arr[i].get("locked"): return False,"Заблокирована"
    val = SELL_PRICE.get(arr[i]["rarity"], 10)
    p["gold"] += val
    arr.pop(i)
    _save_player(uid,p)
    return True,val

def add_item(uid, item_id, qty):
    p=get_player(uid); inv=p["inv"]; inv[item_id]=inv.get(item_id,0)+qty; _save_player(uid,p); return inv[item_id]
def remove_item(uid, item_id, qty):
    p=get_player(uid); inv=p["inv"]; 
    if inv.get(item_id,0)<qty: return False
    inv[item_id]-=qty
    if inv[item_id]<=0: inv.pop(item_id, None)
    _save_player(uid,p); return True

def get_pity(uid, banner): return get_player(uid)["pity"].get(banner,0)
def set_pity(uid, banner, val):
    p=get_player(uid); p["pity"][banner]=int(val); _save_player(uid,p)

def add_pve_win(uid): p=get_player(uid); p["stats"]["pve_wins"]+=1; _save_player(uid,p)
def add_pvp_win(uid): p=get_player(uid); p["stats"]["pvp_wins"]+=1; _save_player(uid,p)

def leaderboard_top(limit=10):
    d = load_db()["players"]
    items = [(uid, p["stats"]["pvp_wins"]) for uid,p in d.items()]
    items.sort(key=lambda x:x[1], reverse=True)
    return items[:limit]

# Quests
def _ensure_quests(p):
    from time import time
    day = int(time()//86400)
    q = p.get("quests",{})
    if q.get("_day") != day:
        p["quests"] = {
            "_day": day,
            "rolls": {"need":5, "have":0, "reward":{"crystals":20}},
            "battles": {"need":3, "have":0, "reward":{"gold":150}},
            "wins": {"need":1, "have":0, "reward":{"dust":15}},
        }

def get_quests(uid):
    p=get_player(uid); _ensure_quests(p); _save_player(uid,p); return p["quests"]

def inc_quest(uid, key, by=1):
    p=get_player(uid); _ensure_quests(p)
    if key in p["quests"]:
        p["quests"][key]["have"] = min(p["quests"][key]["need"], p["quests"][key]["have"]+by)
        _save_player(uid,p)

def claim_quest(uid, key):
    p=get_player(uid); _ensure_quests(p)
    q=p["quests"].get(key); 
    if not q or q["have"]<q["need"]: return False,"Не выполнено"
    # выдать награду
    rew=q["reward"]
    p["crystals"]+=rew.get("crystals",0)
    p["gold"]+=rew.get("gold",0)
    p["dust"]+=rew.get("dust",0)
    # сбросить, чтобы нельзя было фармить
    q["need"]=q["have"]=0
    _save_player(uid,p)
    return True, rew
