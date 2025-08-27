import telebot, random
from player import (get_player, add_crystals, spend_crystals, add_dust, spend_dust,
                    add_gold, spend_gold, claim_daily, get_team, set_photo, toggle_lock,
                    toggle_fav, add_waifu, leaderboard_top, get_pity, set_pity,
                    sell_waifu, add_item, remove_item, get_quests, inc_quest, claim_quest)
from gacha import roll_once, ten_roll, COST_SINGLE, COST_TEN, BANNERS
from battle import battle_text
from arena import arena_fight
from items import SHOP

TOKEN = "8494316212:AAEQYCUdyKyetlv1UP3S4XwsAEoT1AybkmQ"
bot = telebot.TeleBot(TOKEN, parse_mode="Markdown")

@bot.message_handler(commands=["start","help"])
def start(message):
    bot.reply_to(message,
        "Привет! *Waifu Garem MAX*\n\n"
        "/daily — ежедневный бонус\n"
        "/balance — баланс\n"
        "/banner — баннеры\n"
        "/gacha — призыв (10💎)\n"
        "/tenroll — 10 призывов (90💎)\n"
        "/pity — прогресс гаранта\n"
        "/team — коллекция\n"
        "/photo i j — выбрать фото\n"
        "/lock i /fav i — замок / избранное\n"
        "/upgrade i — апгрейд за пыль\n"
        "/sell i — продать вайфу за золото\n"
        "/shop, /buy id [qty], /items, /use id i\n"
        "/battle — PvE\n"
        "/arena — PvP\n"
        "/top — лидеры PvP\n"
        "/quests — ежедневные задания, /claimquest id"
    )

@bot.message_handler(commands=["balance"])
def balance(message):
    p = get_player(message.from_user.id)
    bot.send_message(message.chat.id, f"💎 {p['crystals']} | 🪙 Золото: {p['gold']} | 🌀 Пыль: {p['dust']} | 🏆 PvP: {p['stats']['pvp_wins']}")

@bot.message_handler(commands=["daily"])
def daily(message):
    ok, c, g = claim_daily(message.from_user.id)
    if ok: bot.send_message(message.chat.id, f"🎁 +60💎 и +200🪙. Теперь: {c}💎 / {g}🪙")
    else:  bot.send_message(message.chat.id, "❌ Уже получал, попробуй позже.")

@bot.message_handler(commands=["banner"])
def banner(message):
    text = "🎌 Баннеры:\n"
    for name, rates in BANNERS.items():
        text += f"- {name}: SR {rates['SR']}%, SSR {rates['SSR']}%, UR {rates['UR']}%\n"
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=["pity"])
def pity(message):
    from player import get_pity as gp
    standard = gp(message.from_user.id, "standard")
    rateup = gp(message.from_user.id, "rateup")
    bot.send_message(message.chat.id, f"Pity: standard {standard}, rateup {rateup}")

def _do_gacha(uid, chat_id, banner="standard"):
    if not spend_crystals(uid, COST_SINGLE):
        bot.send_message(chat_id, f"❌ Нужно {COST_SINGLE}💎")
        return
    # учёт квеста
    inc_quest(uid, "rolls", 1)
    pity_now = get_pity(uid, banner) + 1
    set_pity(uid, banner, pity_now if pity_now<10 else 0)
    text, w = roll_once(banner=banner)
    team = get_team(uid)
    if any(x['name']==w['name'] for x in team):
        add_dust(uid, 5)
        text += "\nДубликат → +5 пыли 🌀"
    else:
        add_waifu(uid, w)
    bot.send_message(chat_id, text)

@bot.message_handler(commands=["gacha"])
def gacha_cmd(message):
    _do_gacha(message.from_user.id, message.chat.id, banner="standard")

@bot.message_handler(commands=["tenroll"])
def tenroll_cmd(message):
    uid = message.from_user.id
    if not spend_crystals(uid, COST_TEN):
        bot.send_message(message.chat.id, f"❌ Нужно {COST_TEN}💎")
        return
    caption, ws = ten_roll(banner="standard")
    team = get_team(uid); have=set(x["name"] for x in team)
    dup=0; newc=0
    for w in ws:
        if w["name"] in have:
            dup+=1; add_dust(uid,5)
        else:
            add_waifu(uid,w); newc+=1; have.add(w["name"])
    caption += f"\nНовых: {newc}, дубликатов: {dup} (+{dup*5} пыли)"
    inc_quest(uid, "rolls", 10)
    bot.send_message(message.chat.id, caption)

@bot.message_handler(commands=["team"])
def team_cmd(message):
    team = get_team(message.from_user.id)
    if not team: bot.send_message(message.chat.id,"Пусто. Используй /gacha"); return
    lines=["🎀 Твои вайфу:"]
    for i,w in enumerate(team,1):
        star="★" if w.get("favorite") else ""
        lock="🔒" if w.get("locked") else ""
        lines.append(f"{i}. {w['name']} [{w['rarity']}] {star}{lock} — {w['role']} (Lv{w['level']})")
    bot.send_message(message.chat.id, "\n".join(lines))

@bot.message_handler(commands=["photo"])
def photo_cmd(message):
    parts = message.text.split()
    if len(parts)!=3: bot.send_message(message.chat.id,"/photo i j"); return
    try: i=int(parts[1])-1; j=int(parts[2])-1
    except: bot.send_message(message.chat.id,"Нужно два числа"); return
    ok, err = set_photo(message.from_user.id, i, j)
    bot.send_message(message.chat.id, "✅ Обновлено." if ok else f"❌ {err}")

@bot.message_handler(commands=["lock"])
def lock_cmd(message):
    from player import toggle_lock
    parts = message.text.split()
    if len(parts)!=2: bot.send_message(message.chat.id,"/lock i"); return
    try: i=int(parts[1])-1
    except: bot.send_message(message.chat.id,"Нужно число"); return
    ok, val = toggle_lock(message.from_user.id, i)
    bot.send_message(message.chat.id, "🔒 Заблокирована" if val else "🔓 Разблокирована" if ok else f"❌ {val}")

@bot.message_handler(commands=["fav"])
def fav_cmd(message):
    from player import toggle_fav
    parts = message.text.split()
    if len(parts)!=2: bot.send_message(message.chat.id,"/fav i"); return
    try: i=int(parts[1])-1
    except: bot.send_message(message.chat.id,"Нужно число"); return
    ok, val = toggle_fav(message.from_user.id, i)
    bot.send_message(message.chat.id, "💖 В избранном" if val else "💔 Убрана" if ok else f"❌ {val}")

@bot.message_handler(commands=["upgrade"])
def upgrade_cmd(message):
    from player import spend_dust, get_team
    parts = message.text.split()
    if len(parts)!=2: bot.send_message(message.chat.id,"/upgrade i"); return
    try: i=int(parts[1])-1
    except: bot.send_message(message.chat.id,"Нужно число"); return
    team = get_team(message.from_user.id)
    if i<0 or i>=len(team): bot.send_message(message.chat.id,"Неверный номер"); return
    cost = 20*(team[i]["level"])
    if not spend_dust(message.from_user.id, cost):
        bot.send_message(message.chat.id, f"Нужно {cost} пыли 🌀"); return
    team[i]["level"]+=1; team[i]["hp"]+=6; team[i]["atk"]+=2; team[i]["def"]+=1
    from storage import load_db, save_db
    db = load_db(); db["players"][str(message.from_user.id)]["waifus"]=team; save_db(db)
    bot.send_message(message.chat.id, f"⬆️ {team[i]['name']} Lv{team[i]['level']} (+статы)")

@bot.message_handler(commands=["sell"])
def sell_cmd(message):
    parts = message.text.split()
    if len(parts)!=2: bot.send_message(message.chat.id,"/sell i"); return
    try: i=int(parts[1])-1
    except: bot.send_message(message.chat.id,"Нужно число"); return
    ok, val = sell_waifu(message.from_user.id, i)
    bot.send_message(message.chat.id, f"🪙 +{val} золота" if ok else f"❌ {val}")

@bot.message_handler(commands=["shop"])
def shop_cmd(message):
    lines=["🛒 Магазин:"]
    for k,v in SHOP.items():
        lines.append(f"- {k}: {v['name']} — {v['gold']}🪙 ({v['desc']})")
    bot.send_message(message.chat.id, "\n".join(lines))

@bot.message_handler(commands=["buy"])
def buy_cmd(message):
    parts = message.text.split()
    if len(parts)<2: bot.send_message(message.chat.id,"/buy id [qty]"); return
    item = parts[1]; qty=int(parts[2]) if len(parts)>=3 and parts[2].isdigit() else 1
    if item not in SHOP: bot.send_message(message.chat.id,"Нет такого товара"); return
    price = SHOP[item]["gold"]*qty
    if not spend_gold(message.from_user.id, price):
        bot.send_message(message.chat.id, f"Нужно {price}🪙"); return
    add_item(message.from_user.id, item, qty)
    bot.send_message(message.chat.id, f"✅ Куплено: {SHOP[item]['name']} x{qty}")

@bot.message_handler(commands=["items"])
def items_cmd(message):
    p = get_player(message.from_user.id)
    inv = p["inv"]
    if not inv: bot.send_message(message.chat.id,"Инвентарь пуст"); return
    lines=["🎒 Инвентарь:"]
    for k,c in inv.items():
        from items import SHOP
        nm = SHOP.get(k,{}).get("name",k)
        lines.append(f"- {nm} x{c} ({k})")
    bot.send_message(message.chat.id, "\n".join(lines))

@bot.message_handler(commands=["use"])
def use_cmd(message):
    parts = message.text.split()
    if len(parts)!=3: bot.send_message(message.chat.id,"/use id i"); return
    item = parts[1]
    try: idx = int(parts[2]) - 1
    except: bot.send_message(message.chat.id,"Номер вайфу"); return
    p = get_player(message.from_user.id)
    team = p["waifus"]
    if idx<0 or idx>=len(team): bot.send_message(message.chat.id,"Неверный номер"); return
    from items import SHOP
    if item not in SHOP: bot.send_message(message.chat.id,"Нет такого предмета"); return
    from player import remove_item, add_dust
    if not remove_item(message.from_user.id, item, 1):
        bot.send_message(message.chat.id,"Нет в инвентаре"); return
    w = team[idx]
    msg=""
    if item=="exp_book":
        w["xp"] = w.get("xp",0) + 100; msg="+100 XP"
    elif item=="hp_charm":
        w["hp"] += 10; msg="+10 HP"
    elif item=="dust_pack":
        add_dust(message.from_user.id, 20); msg="+20 пыли (к аккаунту)"
    elif item=="rename":
        msg="Карта переимен.: напиши новое имя ответом на это сообщение"
    # сохранить изменения вайфу
    from storage import load_db, save_db
    db=load_db(); db["players"][str(message.from_user.id)]["waifus"]=team; save_db(db)
    bot.send_message(message.chat.id, f"✅ Применено к {w['name']}: {msg}")

@bot.message_handler(commands=["battle"])
def battle_cmd(message):
    team = get_team(message.from_user.id)
    if not team: bot.send_message(message.chat.id,"Сначала /gacha"); return
    w = random.choice(team)
    txt = battle_text(w)
    if "Победа" in txt:
        from player import add_pve_win, inc_quest
        add_pve_win(message.from_user.id)
        inc_quest(message.from_user.id, "battles", 1)
        inc_quest(message.from_user.id, "wins", 1)
    bot.send_message(message.chat.id, txt)

@bot.message_handler(commands=["arena"])
def arena_cmd(message):
    from player import inc_quest
    txt = arena_fight(message.from_user.id)
    if txt.startswith("🏆"): inc_quest(message.from_user.id, "wins", 1)
    bot.send_message(message.chat.id, txt)

@bot.message_handler(commands=["top"])
def top_cmd(message):
    board = leaderboard_top(10)
    if not board: bot.send_message(message.chat.id,"Пока пусто")
    else:
        lines=["🏆 Топ PvP:"]
        for i,(uid, wins) in enumerate(board,1):
            lines.append(f"{i}. {uid} — {wins}")
        bot.send_message(message.chat.id, "\n".join(lines))

@bot.message_handler(commands=["quests"])
def quests_cmd(message):
    q = get_quests(message.from_user.id)
    lines=["📜 Ежедневные задания:"]
    for k,v in q.items():
        if k=="_day": continue
        lines.append(f"- {k}: {v['have']}/{v['need']} (награда: {v['reward']})")
    bot.send_message(message.chat.id, "\n".join(lines))

@bot.message_handler(commands=["claimquest"])
def claimquest_cmd(message):
    parts = message.text.split()
    if len(parts)!=2: bot.send_message(message.chat.id,"/claimquest <rolls|battles|wins>"); return
    ok, rew = claim_quest(message.from_user.id, parts[1])
    bot.send_message(message.chat.id, f"✅ Награда: {rew}" if ok else "❌ Не выполнено")

print("✅ Бот запущен")
bot.infinity_polling()
