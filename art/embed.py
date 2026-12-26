"""Встраивает шрифты (art/fonts) и картинки (assets/art) в index.html как data: URI.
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

def art(m):
    return m.group(1) + uri(f'assets/art/{m.group(2)}.webp', 'image/webp') + m.group(4)

html, k = re.subn(r'(<image data-art="([a-z_]+)" href=")([^"]*)(")', art, html)
html, c = re.subn(r'url\([^)]*\)/\*art:([a-z_]+)\*/',
                  lambda m: f"url({uri(f'assets/art/{m.group(1)}.webp', 'image/webp')})/*art:{m.group(1)}*/", html)
assert n and k and c, (n, k, c)
open('index.html', 'w', encoding='utf-8').write(html)
print(f'встроено: шрифтов {n}, картинок {k + c}')
