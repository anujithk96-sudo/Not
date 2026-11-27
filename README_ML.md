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


## Termux: ഫോൺ Boot + Telegram തുറക്കുമ്പോൾ Scan

ഈ സൗകര്യങ്ങൾ Android-ലെ Termux പതിപ്പിനുള്ളതാണ്. ഫോൺ പൂർണ്ണമായി ഓഫ് ആയിരിക്കുമ്പോൾ ഒന്നും പ്രവർത്തിക്കില്ല. ഫോൺ വീണ്ടും ഓൺ ആകുമ്പോൾ Termux:Boot വഴി ബോട്ട് തുടങ്ങും. Telegram തുറക്കുമ്പോൾ MacroDroid + Termux:Tasker വഴി ഉടൻ ഒരു scan trigger ചെയ്യും.

### 1) Termux-ൽ project സ്ഥാപിക്കുക
ZIP extract ചെയ്ത് project folder `~/JioHotstar_OTT_Notification_Bot` എന്ന പേരിൽ വയ്ക്കുക. Termux-ൽ:
```bash
pkg update -y
pkg install python termux-api -y
pip install -r requirements.txt
```
`.env` പൂരിപ്പിച്ച് ഒരിക്കൽ `python bot.py` പ്രവർത്തിക്കുന്നുവെന്ന് ഉറപ്പാക്കുക.

### 2) ഫോൺ Restart ആയാൽ auto-start
1. F-Droid വഴി Termux:Boot ഇൻസ്റ്റാൾ ചെയ്യുക (Termux-നോടൊപ്പം ഒരേ source/version family ഉപയോഗിക്കുക).
2. Termux:Boot app ഒരിക്കൽ തുറക്കുക.
3. താഴെയുള്ള commands നടത്തുക:
```bash
mkdir -p ~/.termux/boot
cp ~/JioHotstar_OTT_Notification_Bot/termux/boot/start_bot.sh ~/.termux/boot/
chmod +x ~/.termux/boot/start_bot.sh
```
4. Android Settings-ൽ Termux, Termux:Boot എന്നിവയുടെ Battery usage-ൽ unrestricted/Don't optimize അനുവദിക്കുക. ഫോൺ നിർമ്മാതാവിന്റെ auto-start setting ഉണ്ടെങ്കിൽ അനുവദിക്കുക.

### 3) Telegram തുറക്കുമ്പോൾ scan trigger
1. Termux:Tasker plugin ഇൻസ്റ്റാൾ ചെയ്യുക.
2. MacroDroid ഇൻസ്റ്റാൾ ചെയ്യുക.
3. MacroDroid-ൽ Macro സൃഷ്ടിക്കുക:
   - Trigger: Applications → Application Launched → Telegram
   - Action: Plugins → Termux:Tasker → Run Command
   - Script: `telegram_open_check.sh`
   - Working directory: `~/.termux/tasker`
4. Script താഴെ പറയുന്ന folder-ൽ ഉണ്ടെന്ന് ഉറപ്പാക്കുക:
```bash
mkdir -p ~/.termux/tasker
cp ~/JioHotstar_OTT_Notification_Bot/termux/tasker/telegram_open_check.sh ~/.termux/tasker/
chmod +x ~/.termux/tasker/telegram_open_check.sh
```
MacroDroid/Termux:Tasker permissions ആവശ്യപ്പെട്ടാൽ അനുവദിക്കുക. MacroDroid plugin UI-യിലെ script selection/field പേരുകൾ version അനുസരിച്ച് മാറാം.

### 4) Manual scan
Telegram-ൽ bot-ിനോട് `/checknow` അയച്ചാൽ ഉടൻ ഒരു scan നടത്തും.

### പരിധികൾ
- Telegram തുറക്കുമ്പോഴുള്ള automation പ്രവർത്തിക്കാൻ ഫോൺ ഓണായിരിക്കണം; MacroDroid-ന് background/autostart permissions വേണം.
- ഫോൺ ഓഫ് ആയിരിക്കുമ്പോൾ പുതിയ episode വന്നാലും ആ സമയത്ത് scan നടക്കില്ല. ഫോൺ വീണ്ടും ഓൺ/Telegram തുറന്നാൽ അടുത്ത scan നടക്കും.
- ഇത് page scan trigger മാത്രമാണ്. JioHotstar public page-ൽ episode URL ലഭ്യമല്ലെങ്കിൽ link കണ്ടെത്താൻ കഴിയില്ല; DRM bypass/download ചെയ്യുന്നില്ല.
- Android battery management ചില ഫോണുകളിൽ background scripts നിർത്താം. Termux:Boot/Tasker/MacroDroid എല്ലാം ശരിയായി configure ചെയ്ത് പരീക്ഷിക്കണം.


## ഏറ്റവും പുതിയ എപ്പിസോഡ് ലിങ്ക് ഉടൻ പരിശോധിക്കാൻ

- `/latest` — ചേർത്തിട്ടുള്ള എല്ലാ സീരിയലുകളുടെയും പേജിൽ ഇപ്പോൾ പൊതുവായി കാണുന്ന ആദ്യ episode/watch link തിരികെ നൽകും.
- `/latest 2` — ID 2 ഉള്ള സീരിയലിന് മാത്രം പരിശോധിക്കും.
- `/checknow` — `/latest` പോലെ ഉടൻ പരിശോധിക്കുകയും തുടർന്ന് പുതിയതായി കണ്ടെത്തിയ ലിങ്കുകൾ subscribers-ക്ക് അയയ്ക്കാനുള്ള duplicate-protected scan നടത്തുകയും ചെയ്യും.

**കൃത്യത സംബന്ധിച്ച കുറിപ്പ്:** നിലവിലെ public-page parser HTML-ൽ ലഭിക്കുന്ന episode/watch links-ന്റെ ക്രമം ഉപയോഗിച്ചാണ് candidate തിരഞ്ഞെടുക്കുന്നത്. ഇത് JioHotstar-ന്റെ ഔദ്യോഗിക latest-episode feed അല്ല. പേജ് JavaScript വഴി മാത്രം episode list നൽകുകയോ ക്രമം മറിച്ചായിരിക്കുകയോ ചെയ്താൽ യഥാർത്ഥ ഏറ്റവും പുതിയ എപ്പിസോഡ് ഉറപ്പിക്കാൻ കഴിയില്ല. അത്തരം സാഹചര്യത്തിൽ `N/A` അല്ലെങ്കിൽ തെറ്റായ candidate ഒഴിവാക്കാൻ source validation ആവശ്യമാണ്. DRM-protected stream access/download ചെയ്യുന്നില്ല.
