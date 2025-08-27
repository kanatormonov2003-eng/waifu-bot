import random
from waifu import generate_waifu

COST_SINGLE = 10
COST_TEN = 90

BANNERS = {
    "standard": {"SR":18, "SSR":6, "UR":1},
    "rateup":   {"SR":20, "SSR":8, "UR":2},
}

def _rarities_for(banner):
    top = BANNERS[banner]
    rest = 100 - (top["SR"]+top["SSR"]+top["UR"])
    n = int(rest*0.6)
    r = rest - n
    return {"N":n,"R":r,"SR":top["SR"],"SSR":top["SSR"],"UR":top["UR"]}

def roll_once_text(w):
    return (
        f"✨ Выпала вайфу: *{w['name']}* [{w['rarity']}] — {w['role']}\n"
        f"HP {w['hp']} | ATK {w['atk']} | DEF {w['def']}"
    )

def roll_once(banner="standard"):
    rates = _rarities_for(banner)
    # вручную определяем редкость
    roll = random.randint(1,100)
    s=0; rarity="N"
    for r,ch in rates.items():
        s+=ch
        if roll<=s: rarity=r; break
    w = generate_waifu(rarity)
    return roll_once_text(w), w

def ten_roll(banner="standard"):
    result = []
    rar_ok = False
    for _ in range(10):
        _, w = roll_once(banner)
        if w["rarity"] in ("SR","SSR","UR"):
            rar_ok = True
        result.append(w)
    if not rar_ok:
        # гарант SR
        from waifu import generate_waifu
        result[-1] = generate_waifu("SR")
    caption = "🎴 Результат 10 призывов:\n" + "\n".join(
        f"{i+1}. *{w['name']}* [{w['rarity']}] — {w['role']}" for i,w in enumerate(result)
    )
    return caption, result
