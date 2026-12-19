"""Channel-made charts for Last Sounding video 04 (the Java Sea warships).

usage: python3 make_maps_v04.py NE_DIR OUT_DIR
Same chart style and data as make_maps.py (Natural Earth, public domain).
Every chart is an illustration. No wreck is given a position: wreck areas are
soft circles with general labels, and the battle is drawn as a schematic,
not as logged tracks.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import INK, OX, MUTED, save
from make_maps import Chart, Data, Layer, base_chart, label, card
from make_maps_v03 import mark, illus, soft

P = {
    "Surabaya": (112.75, -7.25), "Jakarta": (106.83, -6.17), "Bawean": (112.65, -5.80),
    "Johor Bahru": (103.76, 1.49), "Kuantan": (103.33, 3.81), "Singapore": (103.82, 1.30),
}
# soft circles only, never wreck positions
BATTLE_AREA = (112.3, -6.2)
BANTEN_AREA = (106.1, -5.85)
KUANTAN_AREA = (104.4, 3.65)
MALAYSIA_SUBS = (104.9, 2.7)


def build(ne, out):
    data = Data(ne)

    def put(img, name):
        save(img, os.path.join(out, name))
        print("wrote", name)

    # ---- 1. The Java Sea between Java and Borneo (sections 02, 03)
    c1 = Chart(110.0, -4.6, 14.5)
    b1 = base_chart(c1, data, "ne_10m_land.geojson", grid=2, waterlines=True)

    def javasea(img, towns=True):
        label(img, c1, 114.6, -1.9, "BORNEO", "land")
        label(img, c1, 110.6, -7.55, "JAVA", "land")
        label(img, c1, 104.4, -3.0, "SUMATRA", "land")
        label(img, c1, 110.4, -5.0, "Java Sea", "sea")
        if towns:
            img = mark(img, c1, *P["Jakarta"], "JAKARTA", dy=-26)
            img = mark(img, c1, *P["Surabaya"], "SURABAYA", align="r", dy=60)
        return img

    img = javasea(b1.copy())
    card(img, "BETWEEN JAVA AND BORNEO", "The Java Sea", "WHERE THE SHIPS WENT DOWN IN 1942", where="tl", y=240)
    put(illus(img), "maps/m01_java-sea.png")

    img = javasea(b1.copy())
    card(img, "6–9 FEBRUARY 2017", "Jakarta", "DUTCH AND INDONESIAN EXPERTS GO THROUGH THE SURVEY DATA", where="tl", y=240)
    put(illus(img), "maps/m01_jakarta.png")

    # ---- 2. The battle, as a schematic (section 03)
    c2 = Chart(112.4, -6.1, 5.2)
    b2 = base_chart(c2, data, "ne_10m_land.geojson", grid=1, waterlines=True)
    allied = [(112.73, -6.95), (112.55, -6.6), (112.35, -6.3), (112.1, -6.05)]
    convoy = [(113.75, -4.85), (113.3, -5.15), (112.85, -5.5)]

    def battle(img, stage):
        label(img, c2, 112.2, -7.1, "JAVA", "land")
        label(img, c2, 111.0, -5.1, "Java Sea", "sea")
        img = mark(img, c2, *P["Surabaya"], "SURABAYA", align="r", dy=60)
        label(img, c2, 112.65, -5.80, "BAWEAN", "small", dx=60, dy=-30)
        lay = Layer(c2)
        lay.path(allied, INK, width=10, dash=(26, 16))
        lay.arrow_head(allied[-2:], INK)
        if stage >= 1:
            lay.path(convoy, OX, width=10, dash=(26, 16))
            lay.arrow_head(convoy[-2:], OX)
        img = lay.composite(img)
        label(img, c2, 112.1, -6.05, "ALLIED SHIPS", "small", dx=-30, dy=70, align="r")
        if stage >= 1:
            label(img, c2, 113.75, -4.85, "JAPANESE INVASION FORCE", "small", dx=0, dy=-30, align="c", color=OX)
        if stage >= 2:
            img = soft(img, c2, *BATTLE_AREA, 110, "THE BATTLE, 27 FEBRUARY", dy=-170)
        return img

    img = battle(b2.copy(), 1)
    card(img, "27 FEBRUARY 1942", "The Battle of the Java Sea", "DOORMAN LEADS THE ALLIED SHIPS OUT FROM SURABAYA",
         where="bl")
    put(illus(img, "ILLUSTRATION · SCHEMATIC, NOT LOGGED TRACKS"), "maps/m02_battle_a.png")
    img = battle(b2.copy(), 2)
    card(img, "27–28 FEBRUARY 1942", "Into the night", "BOTH DUTCH CRUISERS AND THREE DESTROYERS LOST", where="bl")
    put(illus(img, "ILLUSTRATION · SCHEMATIC, NOT LOGGED TRACKS"), "maps/m02_battle_b.png")

    # ---- 3. Off Malaysia: Johor and the east coast (section 06)
    c3 = Chart(103.9, 2.7, 6.4)
    b3 = base_chart(c3, data, "ne_10m_land.geojson", grid=1, waterlines=True)

    def malaysia(img):
        label(img, c3, 102.4, 3.6, "MALAYSIA", "land")
        label(img, c3, 105.6, 2.3, "South China Sea", "sea")
        img = mark(img, c3, *P["Kuantan"], "KUANTAN", align="r", dy=-20)
        img = mark(img, c3, *P["Johor Bahru"], "JOHOR", align="r", dy=-20)
        return img

    img = malaysia(b3.copy())
    img = soft(img, c3, *KUANTAN_AREA, 80, "HMS PRINCE OF WALES · HMS REPULSE", dy=-190)
    card(img, "10 DECEMBER 1941", "Two British warships", "SUNK OFF MALAYSIA'S EAST COAST", where="bl")
    put(illus(img, "ILLUSTRATION · NO WRECK POSITIONS"), "maps/m03_malaysia_a.png")
    img = malaysia(b3.copy())
    img = soft(img, c3, *KUANTAN_AREA, 80, "HMS PRINCE OF WALES · HMS REPULSE", dy=-190)
    lay = Layer(c3)
    lay.ring(104.25, 1.62, r=46, color=OX, w=8)
    img = lay.composite(img)
    label(img, c3, 104.25, 1.62, "CHUAN HONG 68 DETAINED", "small", dx=80, dy=14, color=OX)
    card(img, "MAY 2023", "Detained off Johor", "SUSPECTED OF SALVAGING THE TWO WRECKS", where="bl")
    put(illus(img, "ILLUSTRATION · POSITIONS GENERAL"), "maps/m03_malaysia_b.png")

    # ---- 4. The region, built up one area at a time (section 08)
    c4 = Chart(107.5, -1.2, 26.0)
    b4 = base_chart(c4, data, "ne_50m_land.geojson", grid=5, waterlines=True)
    areas = [
        (BATTLE_AREA, 50, "DE RUYTER · JAVA · KORTENAER", 140, OX),
        ((110.8, -4.6), 50, "EXETER · ENCOUNTER · ELECTRA · PERCH", -120, INK),
        (BANTEN_AREA, 45, "BANTEN BAY · PERTH · HOUSTON", -120, INK),
        (MALAYSIA_SUBS, 50, "OFF MALAYSIA · O 16 · K XVII", -120, INK),
    ]
    heads = [("THE JAVA SEA", "Three Dutch wrecks", "THE START OF THE STORY"),
             ("1 MARCH 1942", "Two days after the battle", "EXETER AND ENCOUNTER SUNK IN THE SAME SEA"),
             ("2017", "Banten Bay", "HMAS PERTH: ABOUT 40% LEFT"),
             ("2016–2019", "Not just two ships", "DUTCH SUBMARINES OFF MALAYSIA, LARGELY GONE TOO")]

    def region(img):
        label(img, c4, 114.2, 0.8, "BORNEO", "land")
        label(img, c4, 109.6, -7.35, "JAVA", "land")
        label(img, c4, 101.6, -0.9, "SUMATRA", "land")
        label(img, c4, 102.0, 4.3, "MALAYSIA", "land")
        label(img, c4, 108.0, -3.4, "Java Sea", "sea")
        label(img, c4, 109.5, 4.6, "South China Sea", "sea")
        return img

    for i, k in enumerate("abcd"):
        img = region(b4.copy())
        for j, (pos, r, text, dy, col) in enumerate(areas[:i + 1]):
            img = soft(img, c4, *pos, r, text, color=col if j == i else MUTED, dy=dy)
        card(img, *heads[i], where="bl")
        put(illus(img, "ILLUSTRATION · GENERAL AREAS ONLY"), f"maps/m04_region_{k}.png")

    # ---- 5. Banten Bay (section 08)
    c5 = Chart(106.25, -5.95, 1.9)
    b5 = base_chart(c5, data, "ne_10m_land.geojson", grid=0.5, waterlines=True)
    img = b5.copy()
    label(img, c5, 106.30, -6.35, "JAVA", "land")
    label(img, c5, 106.65, -5.70, "Java Sea", "sea")
    label(img, c5, 105.55, -5.95, "Sunda Strait", "sea")
    img = soft(img, c5, *BANTEN_AREA, 60, "HMAS PERTH · USS HOUSTON", dy=-150)
    card(img, "2017", "HMAS Perth", "ARCHAEOLOGISTS FIND ABOUT 40 PER CENT LEFT", where="bl")
    put(illus(img, "ILLUSTRATION · NO WRECK POSITIONS"), "maps/m05_banten-bay.png")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
