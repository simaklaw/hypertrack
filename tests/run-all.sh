#!/bin/sh
# Запуск: npm i three@0.128.0 playwright && sh tests/run-all.sh   (из корня репозитория)
set -e
for t in smoke garage yard camera-road-visibility collisions-hit magnet-collect speed-and-orbs monetization consumables parts; do
  echo "=== $t"; node tests/$t.js
done
