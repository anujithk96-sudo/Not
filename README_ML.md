# JioHotstar OTT Notification Bot

ഈ ZIP ഒരു standalone Telegram notification bot ആണ്. Pyrogram ഉപയോഗിച്ചാണ് നിർമ്മിച്ചിരിക്കുന്നത്.

## പ്രധാന സവിശേഷതകൾ
- `/start` — സഹായവിവരങ്ങൾ
- `/shows` — ചേർത്തിട്ടുള്ള സീരിയലുകൾ
- `/subscribe <show_id>` — ഒരു സീരിയലിന്റെ പുതിയ episode-link alerts ലഭിക്കാൻ
- `/mysubs` — സ്വന്തം subscriptions
- `/unsubscribe <show_id>` — alerts നിർത്താൻ
- `/addshow <JioHotstar show URL>` — Admin മാത്രം ഉപയോഗിക്കാം
- നിശ്ചയിച്ച ഇടവേളയിൽ public show page പരിശോധിക്കുന്നു.
- പുതിയതായി കണ്ടെത്തുന്ന public episode/watch links subscriber-മാർക്ക് അയയ്ക്കുന്നു.
- SQLite ഉപയോഗിച്ച് subscriptions-ഉം ഇതിനകം അയച്ച ലിങ്കുകളും സൂക്ഷിക്കുന്നു.

## ഇൻസ്റ്റാൾ ചെയ്യുന്നത് (Termux / Linux)

```bash
pkg update -y
pkg install python -y
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

`.env`-ൽ `API_ID`, `API_HASH`, `BOT_TOKEN`, `ADMIN_IDS` എന്നിവ നിങ്ങളുടെ സ്വന്തം വിവരങ്ങൾ ഉപയോഗിച്ച് പൂരിപ്പിക്കുക.

## ഉപയോഗം
1. Admin bot-ിൽ `/addshow https://www.hotstar.com/in/shows/...` അയയ്ക്കുക.
2. `/shows` അയച്ച് Show ID നോക്കുക.
3. ഉപയോക്താക്കൾ `/subscribe 1` പോലുള്ള command ഉപയോഗിക്കുക.
4. പുതിയ public episode/watch URL കണ്ടെത്തിയാൽ bot alert അയക്കും.

## പ്രധാന പരിമിതി — JioHotstar

JioHotstar-ന്റെ എല്ലാ പേജുകളും episode ലിസ്റ്റും സാധാരണ public HTML-ൽ നൽകണമെന്നില്ല. ചില പേജുകൾ JavaScript, login, regional access, anti-bot checks എന്നിവ ആശ്രയിച്ചിരിക്കും. അത്തരം സാഹചര്യങ്ങളിൽ ഈ starter bot-ന് episode links കണ്ടെത്താൻ കഴിയില്ല; അത് error log-ൽ കാണിക്കും. കൂടുതൽ വിശ്വസനീയമായ പൂർണ്ണ ഓട്ടോമേഷൻ ലഭിക്കാൻ JioHotstar അനുവദിക്കുന്ന official metadata/API/feed അല്ലെങ്കിൽ വിശ്വസനീയമായ licensed metadata provider ആവശ്യമാണ്.

ഈ bot DRM-protected video download ചെയ്യുകയോ DRM മറികടക്കുകയോ ചെയ്യുന്നില്ല. Publicly accessible page metadata/links മാത്രം പരിശോധിക്കുന്നു. Episode number, season, language, release time എന്നിവ public source-ൽ ലഭ്യമല്ലെങ്കിൽ `N/A` ആയിരിക്കും.

## സുരക്ഷ
- `.env` ആരോടും പങ്കിടരുത്.
- `bot.db`-ൽ ഉപയോക്താക്കളുടെ subscription വിവരങ്ങൾ സൂക്ഷിക്കുന്നു.
- Bot token പുറത്തായാൽ BotFather വഴി revoke ചെയ്ത് പുതിയത് സൃഷ്ടിക്കുക.


## Render deployment

ഈ project Render-ൽ **Background Worker** ആയി പ്രവർത്തിപ്പിക്കാം (Web Service അല്ല).

1. ZIP extract ചെയ്ത് GitHub repository-ലേക്ക് upload ചെയ്യുക.
2. Render Dashboard → New → Blueprint തിരഞ്ഞെടുക്കുക; repository connect ചെയ്യുക.
3. Repository-യിലെ `render.yaml` Render സ്വയം വായിക്കും.
4. Environment variables ആയി `API_ID`, `API_HASH`, `BOT_TOKEN`, `ADMIN_IDS` നൽകുക.
5. Deploy ചെയ്യുക. Logs-ൽ `Bot started` കാണുമ്പോൾ worker പ്രവർത്തിക്കുന്നു.

`render.yaml`-ൽ Background Worker ആണ് നിർവചിച്ചിരിക്കുന്നത്. Bot-ന് HTTP server ആവശ്യമില്ല; അതിനാൽ port തുറക്കേണ്ടതില്ല.

### Terminal / Termux

```bash
pip install -r requirements.txt
cp .env.example .env
nano .env
python bot.py
```

`Procfile`-ലും `start.sh`-ലും start command നൽകിയിട്ടുണ്ട്.

### Database ശ്രദ്ധിക്കുക

ഇപ്പോൾ subscriptions-ഉം കണ്ടുപിടിച്ച ലിങ്കുകളുടെയും വിവരങ്ങളും SQLite `data/bot.db`-ൽ സൂക്ഷിക്കുന്നു. Render-ന്റെ സാധാരണ filesystem deploy/restart സമയത്ത് മായാം. അതിനാൽ Render-ൽ സ്ഥിരമായ subscriptions വേണമെങ്കിൽ persistent disk mount ചെയ്ത് `DB_PATH` അതിലേക്ക് മാറ്റണം (ഉദാ. `/var/data/bot.db`), അല്ലെങ്കിൽ persistent database ഉപയോഗിക്കണം. Persistent disk-ിന് Render-ൽ അധിക ചെലവ് ഉണ്ടാകാം.

### ഉറപ്പുള്ള ഓട്ടോമേഷൻ സംബന്ധിച്ച്

Render/Terminal support എന്നത് bot-നെ run ചെയ്യാനുള്ള deployment support മാത്രമാണ്. JioHotstar public page-ൽ episode URL പുറത്തുവിടുന്നില്ലെങ്കിൽ bot-ന് അത് സ്വയം കണ്ടെത്താൻ കഴിയില്ല. Public metadata ലഭ്യത അനുസരിച്ചാണ് alerts വരുന്നത്.
