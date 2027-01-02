#!/bin/sh
# Запуск: npm ci && sh tests/run-all.sh   (из корня репозитория)
# camera-road-visibility при низком FPS (песочница/CI) иногда флакает: допускается ОДИН повтор, ассерты не ослаблены.
set -e
for t in smoke garage yard start-location boss retention settings-backup tutorial-stats camera-road-visibility collisions-hit magnet-collect speed-and-orbs monetization consumables parts fleet tunnel; do
  echo "=== $t"
  if [ "$t" = "camera-road-visibility" ]; then node tests/$t.js || { echo "(повтор: известный флак при низком FPS)"; node tests/$t.js; }
  else node tests/$t.js; fi
done
