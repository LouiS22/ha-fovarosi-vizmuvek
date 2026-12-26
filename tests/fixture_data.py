"""Tesztoldal előállítása.

Az értékek a vizmuvek.hu 2026. december 26-i állapotából valók; a HTML-t a
teszt az oldalon látható szerkezet (egymásba ágyazott táblázatok) alapján
állítja elő, nem az eredeti forráskód másolata.
"""

LABELS = ["Szabad aktív klór", "Összes keménység", "Ammónium", "Nitrát", "Nitrit", "Ólom", "Arzén", "Kalcium", "Magnézium", "Vezetőképesség (20°C)"]
UNITS = ["mg/l", "mg/l CaO", "mg/l", "mg/l", "mg/l", "µg/l", "µg/l", "mg/l", "mg/l", "µS/cm"]
DATA = """
Budapest - I. kerület|0,2|141|< 0,04|10,6|< 0,03|0,6|1,5|74|17,8|474
Budapest - II. kerület|0,2|139|< 0,04|10,3|< 0,03|< 0,5|1,5|79|22,6|473
Budapest - III. kerület|0,2|137|< 0,04|6,3|< 0,03|< 0,5|1,9|69|16,7|480
Budapest - IV. kerület|0,3|138|< 0,04|9,4|< 0,03|0,7|1,5|75|17,8|467
Budapest - V. kerület|0,2|139|< 0,04|6,4|< 0,03|< 0,5|1,5|79|22,6|463
Budapest - VI. kerület|0,2|137|< 0,04|6,6|< 0,03|0,9|1,5|79|22,6|468
Budapest - VII. kerület|0,2|137|< 0,04|6,8|< 0,03|0,9|1,5|79|22,6|469
Budapest - VIII. kerület|0,2|132|< 0,04|7|< 0,03|0,7|1,5|79|22,6|467
Budapest - IX. kerület|0,2|139|< 0,04|10,3|< 0,03|0,9|1,5|79|22,6|477
Budapest - X. kerület|0,3|142|< 0,04|6,9|< 0,03|< 0,5|1,5|79|22,6|474
Budapest - XI. kerület|0,2|140|< 0,04|6,4|< 0,03|< 0,5|1,5|79|22,6|483
Budapest - XII. kerület|0,2|140|< 0,04|6,4|< 0,03|< 0,5|1,5|79|22,6|472
Budapest - XIII. kerület|0,2|136|< 0,04|6,9|< 0,03|0,9|1,5|79|22,6|470
Budapest - XIV. kerület|0,2|135|< 0,04|6,3|< 0,03|< 0,5|1,5|79|22,6|461
Budapest - XV. kerület|0,2|142|< 0,04|8,4|< 0,03|0,8|1,2|74|17,8|471
Budapest - XVI. kerület|0,3|129|< 0,04|7,2|< 0,03|0,7|1,4|71|17,3|463
Budapest - XVII. kerület|0,2|141|< 0,04|7,9|< 0,03|0,9|1,5|79|22,6|480
Budapest - XVIII. kerület|0,3|178|< 0,04|18,7|< 0,03|0,6|1,5|79|22,6|647
Budapest - XIX. kerület|0,2|162|< 0,04|10,8|< 0,03|0,7|1,5|79|22,6|590
Budapest - XX. kerület|0,2|180|< 0,04|12,5|< 0,03|0,9|1,5|79|22,6|646
Budapest - XXI. kerület|0,2|180|< 0,04|11,2|< 0,03|1,1|1,5|79|22,6|680
Budapest - XXII. kerület|0,2|165|< 0,04|11,9|< 0,03|< 0,5|1,5|79|22,6|600
Budapest - XXIII. kerület|0,2|175|< 0,04|20|< 0,03|< 0,5|1,5|79|22,6|692
BIATORBÁGY|< 0,1|185|< 0,04|12|< 0,03|1,4|1,1|97|33,5|613
BUDAKESZI|0,2|131|< 0,04|8|< 0,03|< 0,5|1,4|75|18|461
BUDAÖRS|0,2|125|< 0,04|6,4|< 0,03|< 0,5|1,7|70|17,2|471
DUNABOGDÁNY|0,2|151|< 0,04|10,3|< 0,03|0,8|1,5|79|22,6|664
HALÁSZTELEK|0,2|207|< 0,04|24|< 0,03|< 0,5|1,5|108|43|743
KISOROSZI|< 0,1|126|< 0,04|7,4|< 0,03|2,2|1,6|70|14,9|440
PÓCSMEGYER|0,2|146|< 0,04|10,3|< 0,03|< 0,5|1,5|79|22,6|464
SZÁZHALOMBATTA|< 0,1|154|< 0,04|11,8|< 0,03|0,6|< 1|74|23,3|619
SZIGETMONOSTOR|0,2|138|< 0,04|9,8|< 0,03|< 0,5|1,7|71|17,1|461
SZIGETSZENTMIKLÓS|0,2|219|< 0,04|18,1|< 0,03|1,1|1,1|99|40|695
TÖKÖL|0,2|207|< 0,04|15,4|< 0,03|0,7|1,5|79|22,6|657
""".strip().splitlines()


def tables(escape: bool = True) -> str:
    out = []
    for line in DATA:
        name, *values = line.split("|")
        rows = "".join(
            f"<tr><td>{label}</td><td>{value} {unit}</td></tr>"
            for label, value, unit in zip(LABELS, values, UNITS, strict=True)
        )
        out.append(f'<table style="display:none"><thead><tr><th>{name}</th><th></th></tr></thead><tbody>{rows}</tbody></table>')
    html = "".join(out)
    return html.replace("<td>< ", "<td>&lt; ") if escape else html


def quality_page(escape: bool = True) -> str:
    return (
        '<html><head><meta charset="utf-8"><script>var a = "<table>";</script></head><body><table><tr><td>Más táblázat</td><td>1</td></tr></table>'
        '<aside><h3>Vízminőség</h3><table><tr><td><img alt="balra"></td><td>'
        + tables(escape)
        + '</td><td><img alt="jobbra"></td></tr></table></aside></body></html>'
    )


DETAILS_PAGE = (
    '<ul><li><a href="/files/public/x/242013-nfm-adatkozles/24-2013-nfm-adatkozles-20251001-20260930.pdf">Átlagos vízminőségi adatok</a></li>'
    '<li><a href="/files/public/x/242013-nfm-adatkozles/szennyvizagazati-adatkozles-2026-III.pdf">Szennyvíz</a></li></ul>'
)
