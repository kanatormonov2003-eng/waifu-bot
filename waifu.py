import random

RARITIES = {"N":45, "R":30, "SR":18, "SSR":6, "UR":1}
ROLES = ["Танк","Дамагер","Хиллер","Саппорт","Ассасин"]

BASE = {
    "N":  {"hp":(60,85),  "atk":(8,14),  "def":(3,7)},
    "R":  {"hp":(85,110), "atk":(14,20), "def":(5,9)},
    "SR": {"hp":(110,140),"atk":(20,28), "def":(7,12)},
    "SSR":{"hp":(140,180),"atk":(28,36), "def":(10,16)},
    "UR": {"hp":(170,220),"atk":(34,44), "def":(12,18)},
}

POOL = {
    "N":  ["Сана","Мэри","Юна","Хана","Акари","Коко","Нана"],
    "R":  ["Мику","Рина","Юки","Хина","Котори","Аой"],
    "SR": ["Эмилия","Рем","Рам","Сумире","Нацуми","Йошино"],
    "SSR":["Асуна","Сейбер","Микото","Zero Two","Вайолет"],
    "UR": ["Йоруичи","Куроми"],
}

def _roll_rarity(table):
    roll = random.randint(1, 100)
    s = 0
    for r, ch in table.items():
        s += ch
        if roll <= s:
            return r
    return "N"

def _stat(lo, hi): return random.randint(lo, hi)

def generate_waifu(rarity=None):
    rarity = rarity or _roll_rarity(RARITIES)
    name = random.choice(POOL[rarity])
    role = random.choice(ROLES)
    b = BASE[rarity]
    hp=_stat(*b["hp"]); atk=_stat(*b["atk"]); df=_stat(*b["def"])
    return {
        "name": name, "rarity": rarity, "role": role,
        "hp": hp, "atk": atk, "def": df, "level": 1,
        "xp": 0, "imgs": [], "photo_index": 0,
        "locked": False, "favorite": False
    }
