Waifu Garem MAX — функциональный Telegram-бот (не копия чужого кода)
====================================================================
Запуск (Windows/Mac/Linux):
  1) python -m venv .venv && .venv\Scripts\activate  (или source .venv/bin/activate)
  2) pip install -r requirements.txt
  3) В main.py вставь свой токен в TOKEN
  4) python main.py

Основные команды:
  /start, /help
  /daily — ежедневные награды
  /balance — золото/кристаллы/пыль
  /banner — баннеры и шансы
  /gacha — призыв (10💎)
  /tenroll — 10 призывов (90💎, гарант SR+)
  /pity — прогресс гаранта по баннерам
  /team — коллекция
  /photo i j — выбрать фото №j у вайфу №i (фото добавляешь сам в поле imgs)
  /lock i, /fav i — замок/избранное
  /upgrade i — повышение уровня за пыль
  /sell i — продать вайфу за золото (если не заблокирована)
  /shop — магазин предметов
  /buy <item> [qty] — купить предмет
  /items — инвентарь
  /use <item> <i> — применить к вайфу №i
  /battle — PvE
  /arena — PvP
  /top — лидеры PvP
  /quests — ежедневные задания
  /claimquest <id> — забрать награду по заданию

Хранение данных: storage.json (без БД).
Изображения: добавляй ссылки в поле imgs у конкретной вайфу вручную или отдельной командой (можно расширить).
