import random

def _damage(atk, df): return max(1, atk - df)
def _crit(dmg, chance=0.15, mult=2.0):
    return int(dmg*mult) if random.random()<chance else dmg

def _apply_role_skill(attacker, defender, turn_log):
    if attacker.get("role") == "Хиллер" and random.random()<0.25:
        heal = max(3, attacker["def"]//2 + attacker.get("level",1))
        attacker["_hp"] = min(attacker["_hp_max"], attacker["_hp"]+heal)
        turn_log.append(f"💚 Лечение на {heal}")
    if attacker.get("role") == "Танк" and random.random()<0.20:
        attacker["_guard"] = True
        turn_log.append("🛡️ Щит на ход")
    if attacker.get("role") == "Ассасин" and random.random()<0.20:
        defender["_bleed"] = 2
        turn_log.append("🩸 Кровотечение")

def battle_text(myw):
    a = {**myw}
    import random as _r
    e = {"name":"Враг","rarity":"-","role":"-", "hp":_r.randint(int(a["hp"]*0.9), int(a["hp"]*1.2)),
         "atk":_r.randint(max(8,a["atk"]-3), a["atk"]+3),
         "def":_r.randint(max(4,a["def"]-2), a["def"]+2)}
    a["_hp"]=a["hp"]; a["_hp_max"]=a["hp"]
    e["_hp"]=e["hp"]; e["_hp_max"]=e["hp"]
    a["_guard"]=False; e["_guard"]=False
    a["_bleed"]=0; e["_bleed"]=0

    log=[f"⚔️ Бой: {a['name']} [{a['rarity']}] vs {e['name']}"]

    for turn in range(1, 40):
        t=[]
        _apply_role_skill(a, e, t)
        dmg = _crit(_damage(a["atk"], e["def"]))
        if e.get("_guard"): dmg = max(1, dmg-3); e["_guard"]=False
        e["_hp"] -= dmg; t.append(f"{a['name']} бьёт на {dmg}. Враг HP: {max(0,e['_hp'])}")
        if a.get("_bleed",0)>0: e["_hp"] -= 2; a["_bleed"]-=1; t.append("🩸 2 урона от кровотечения")
        log += t
        if e["_hp"]<=0: log.append("🏆 Победа!"); return "\n".join(log)

        t=[]
        _apply_role_skill(e, a, t)
        edmg = _crit(_damage(e["atk"], a["def"]), chance=0.10, mult=1.5)
        if a.get("_guard"): edmg = max(1, edmg-3); a["_guard"]=False
        a["_hp"] -= edmg; t.append(f"Враг бьёт на {edmg}. Твоя вайфу HP: {max(0,a['_hp'])}")
        if e.get("_bleed",0)>0: a["_hp"] -= 2; e["_bleed"]-=1; t.append("🩸 2 урона тебе")
        log += t
        if a["_hp"]<=0: log.append("💀 Поражение"); return "\n".join(log)

    log.append("⏳ Ничья")
    return "\n".join(log)
