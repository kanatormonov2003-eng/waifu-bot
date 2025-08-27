import random
from storage import load_db
from player import add_pvp_win

def _pick_opponent(my_uid):
    db = load_db()
    others = [uid for uid in db["players"].keys() if uid != str(my_uid)]
    if not others: return None
    return random.choice(others)

def arena_fight(uid):
    opp = _pick_opponent(uid)
    if not opp: return "Нет соперников. Позови друзей!"
    db = load_db()
    my = db["players"][str(uid)]
    en = db["players"][opp]
    if not my["waifus"] or not en["waifus"]:
        return "Кто-то без команды. Нужны вайфу у обоих."
    import random as _r
    a=_r.choice(my["waifus"]); b=_r.choice(en["waifus"])
    ps = a["atk"]+a["def"]+a["hp"]/10 + a.get("level",1)*2
    es = b["atk"]+b["def"]+b["hp"]/10 + b.get("level",1)*2
    ps *= _r.uniform(0.9, 1.1); es *= _r.uniform(0.9, 1.1)
    if ps>=es:
        add_pvp_win(uid)
        return f"🏆 Ты победил игрока {opp}! ({a['name']} vs {b['name']})"
    else:
        return f"💀 Ты проиграл игроку {opp}... ({a['name']} vs {b['name']})"
