#!/bin/bash
if [ -f ./telegram-bot-api ]; then
  ./telegram-bot-api --api-id=2040 --api-hash=b18441a1ff607e10a989891a5462e627 --local --http-port=8081 --dir=/tmp/tg &
  sleep 5
fi
python bot.py
