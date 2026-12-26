"""Встраивает шрифты (art/fonts) и фон загрузки (assets/art) в index.html как data: URI.
Запуск из корня репозитория после изменения ассетов: python3 art/embed.py
Повторный запуск безопасен."""
import base64, re

def uri(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(path, 'rb').read()).decode()

html = open('index.html', encoding='utf-8').read()

def font(m):
    face = m.group(0)
    fam = re.search(r"font-family:'([^']+)'", face).group(1).lower().replace(' ', '-')
    weight = re.search(r'font-weight:(\d+)', face).group(1)
    sub = 'cyrillic' if 'U+0400' in face else 'latin'
    data = uri(f'art/fonts/{fam}-{sub}-{weight}-normal.woff2', 'font/woff2')
    return re.sub(r'url\([^)]*\)', lambda _: f'url({data})', face, count=1)

html, n = re.subn(r'@font-face\{[^}]*\}', font, html)
bg = uri('assets/art/loading_bg.webp', 'image/webp')
html, k = re.subn(r'(<image id="ldBg" href=")[^"]*(")', lambda m: m.group(1) + bg + m.group(2), html)
assert n and k == 1, (n, k)
open('index.html', 'w', encoding='utf-8').write(html)
print(f'встроено: шрифтов {n}, фон {len(bg)//1024} КБ')
