#!/data/data/com.termux/files/usr/bin/bash
set -e
PROJECT="$HOME/JioHotstar_OTT_Notification_Bot"
cd "$PROJECT"
mkdir -p data
termux-wake-lock
if pgrep -f "python bot.py" >/dev/null; then
  exit 0
fi
nohup python bot.py >> bot.log 2>&1 &
