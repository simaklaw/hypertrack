"""Пояс астероидов: камни, расколотая планета и станции, вырезанные из макета.
Запуск из корня: python3 art/belt_art.py && python3 art/embed.py"""
import numpy as np, cv2
exec(open('art/sky_art.py').read().split('# станции')[0])   # save() и cut()
B = cv2.imread('art/source/belt_ref.jpg')
def blob(cx, cy, rx, ry, n=16):
    return [(int(cx+rx*np.cos(a)), int(cy+ry*np.sin(a))) for a in np.linspace(0, 2*np.pi, n, endpoint=False)]
cut(B, [(302,330),(318,292),(350,272),(400,268),(440,283),(505,288),(540,315),(562,355),(545,400),(515,455),(470,478),(440,470),(400,455),(380,430),(330,418),(304,385)], 'belt_rock_a', core=35)
cut(B, blob(200,508,98,90), 'belt_rock_b', core=31)
cut(B, blob(585,523,70,68), 'belt_rock_c', core=23)
cut(B, blob(60,652,72,68), 'belt_rock_d', core=25)
cut(B, blob(452,662,66,58), 'belt_rock_e', core=21)
cut(B, blob(720,645,46,50), 'belt_rock_f', core=15)
cut(B, blob(186,285,86,80), 'belt_planet', core=41)
cut(B, [(0,296),(30,298),(70,318),(90,292),(104,300),(108,325),(140,336),(152,352),(140,368),(105,372),(96,400),(80,416),(68,385),(30,372),(0,370)], 'belt_station', grow=8, core=9)
cut(B, [(640,478),(672,462),(678,452),(690,456),(700,474),(726,482),(726,494),(700,500),(692,528),(678,510),(650,500)], 'belt_station_b', grow=8, core=7)
