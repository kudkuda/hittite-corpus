"""Sections of the Catalogue of Hittite Texts (CTH): id, first, last, Russian, English."""
GENRES = [
    ("hist", 1, 147, "Исторические тексты", "Historical texts"),
    ("letters", 148, 210, "Письма", "Letters"),
    ("histfr", 211, 220, "Исторические фрагменты", "Historical fragments"),
    ("admin", 221, 290, "Административные и технические", "Administrative and technical"),
    ("law", 291, 298, "Право", "Legal texts"),
    ("schol", 299, 320, "Словари и переводная литература", "Vocabularies, translated literature"),
    ("myth", 321, 370, "Мифы", "Mythology"),
    ("prayer", 371, 389, "Гимны и молитвы", "Hymns and prayers"),
    ("ritual", 390, 500, "Ритуалы", "Rituals"),
    ("cultinv", 501, 530, "Описи культа", "Cult inventories"),
    ("divin", 531, 590, "Гадания, сны, обеты", "Divination, dreams, vows"),
    ("festival", 591, 724, "Праздничные ритуалы", "Festival rituals"),
    ("foreign", 725, 791, "Тексты на других языках", "Texts in other languages"),
    ("sumakk", 792, 819, "Шумеро-аккадская литература", "Sumerian-Akkadian literature"),
    ("varia", 820, 99999, "Прочее и неопределённое", "Varia and unidentified"),
]


def genre_of(cth):
    for g in GENRES:
        if g[1] <= cth <= g[2]:
            return g[0]
    return "varia"
