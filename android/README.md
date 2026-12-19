# Гипертрасса — Android (WebView-обёртка)
Игра — тот же `index.html`, внутри приложения работает без интернета (three.js лежит в `vendor/`).

## Сборка на компьютере (Android Studio)
1. В корне репозитория: `sh android/sync.sh` (копирует свежие `index.html` и three.js в assets).
2. Открыть папку `android/` в Android Studio (Ladybug или новее), дождаться Gradle Sync, Run на телефоне.
3. Release: Build → Generate Signed Bundle / APK (ключ подписи создаёте вы и храните у себя, в репозиторий не кладём).

## Сборка в GitHub (без Android Studio)
Actions → «android-apk» → Run workflow → скачать `hypertrack-debug.apk` из Artifacts. Debug-APK ставится на телефон напрямую (разрешить установку из неизвестных источников).
Статус: workflow написан, но в песочнице не запускался (нет Android SDK/доступа к Maven) — при первом запуске возможны правки.

## Перед выпуском
Поднять `versionCode`/`versionName` в `app/build.gradle.kts`; прогресс игроков живёт в localStorage WebView (сохраняется при обновлении приложения, пропадает при удалении) — для переноса есть «Экспорт/Импорт» в настройках игры.
