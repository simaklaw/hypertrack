#!/bin/sh
# Копирует актуальную игру в assets Android-проекта. Запускать из корня репозитория: sh android/sync.sh
set -e
A=android/app/src/main/assets
mkdir -p "$A/vendor"
cp index.html "$A/index.html"
cp vendor/three.r128.min.js "$A/vendor/three.r128.min.js"
rm -rf "$A/models"; cp -r models "$A/models"
echo "assets обновлены: $(grep -o 'COSMIC ULTRA v[0-9.]*' index.html | head -1)"
