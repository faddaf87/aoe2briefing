"""Erzeugt Testdaten im (geprüften) Schema von aoe2techtree: data.json + locales/{de,en}/strings.json."""
import json, os, sys

out = sys.argv[1]
os.makedirs(out, exist_ok=True)

# id: (lang_name_id, en, de)
UNITS = {
    "4": (5083, "Archer", "Bogenschütze"),
    "38": (5326, "Knight", "Ritter"),
    "569": (5329, "Paladin", "Paladin"),
    "441": (5330, "Hussar", "Husar"),
    "329": (5331, "Camel Rider", "Kamelreiter"),
    "751": (5332, "Eagle Scout", "Adlerkundschafter"),
    "8": (5333, "Longbowman", "Langbogen-<br>\nschütze"),
    "1": (5334, "Steppe Lancer", "Elite-<br>\nSteppenreiter"),
    "442": (5335, "Galleon", "Galeone"),
    # Ersetzt für Einheiten (N5): Berber und Sarazenen haben Elefanten statt der Rammbock-Linie
    "1258": (5336, "Battering Ram", "Rammbock"),
    "422": (5337, "Capped Ram", "Sturmbock"),
    "1744": (5338, "Armored Elephant", "Gepanzerter<br>\nElefant"),
    "1746": (5339, "Siege Elephant", "Belagerungs-<br>\nelefant"),
}
BUILD = {"12": (5135, "Barracks", "Kaserne"), "101": (5136, "Stable", "Stall"), "87": (5137, "Archery Range", "Schießanlage"),
         "68": (5157, "Mill", "Mühle"), "45": (5144, "Dock", "Hafen"), "1734": (5581, "Folwark", "Gutshof")}
TECHS = {"201": (7201, "Bracer", "Armschutz"), "435": (7435, "Bloodlines", "Blutlinien"), "67": (7067, "Forging", "Schmieden"), "999": (7999, "Hidden bonus", "Versteckter Bonus"),
         "182": (7182, "Gold Shaft Mining", "Goldberg<br>\nbau"), "219": (7219, "Ring Archer Armor", "Kettenhemd f.<br>\nBogenschütz.")}
# Hilfetexte (LanguageNameId + 21000), nur für das völkereigene Gebäude
BUILD_HELP = {"1734": ("Build <b>Folwark</b> (‹cost›)<br>\nReplaces the Mill. Test text.<br>\n<i>Upgrades: line of sight.</i>‹DEFAULT›<br>\n‹hp›",
                       # ohne Schlusspunkt wie die Weide in den echten Daten (R6)
                       "<b>Gutshof</b> bauen (‹cost›)<br>\nErsetzt die Mühle. Testtext<br>\n<i>Weiterentwicklungen: Sichtweite.</i>‹DEFAULT›<br>\n‹hp›")}

ALLU = ["4", "441", "442"]  # Galeone: alle außer Azteken, Maya, Inka
RAM, ELE = ["1258", "422"], ["1744", "1746"]
ECO = ["68", "45"]          # Mühle, Hafen: alle außer den Polen (Gutshof statt Mühle)
GOLD = ["182", "219"]       # Goldbergbau, Kettenhemd f. Bogenschützen: fehlen nur den Mongolen
CIVS = {
    # name: (name_id, help_id, units, buildings, techs, de_name)
    "Britons": (10271, 120150, ALLU + RAM + ["38", "8"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Briten"),
    "Franks": (10272, 120151, ALLU + RAM + ["38", "569"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Franken"),
    "Aztecs": (10273, 120152, RAM + ["4", "751"], ["12", "87"] + ECO, ["201", "67"] + GOLD, "Azteken"),
    "Mayans": (10274, 120153, RAM + ["4", "751"], ["12", "87"] + ECO, ["201", "67"] + GOLD, "Maya"),
    "Incas": (10275, 120154, RAM + ["4", "751"], ["12", "87"] + ECO, ["201", "67"] + GOLD, "Inka"),
    "Mongols": (10276, 120155, ALLU + RAM + ["38", "1"], ["12", "101", "87"] + ECO, ["435", "67"], "Mongolen"),
    "Cumans": (10277, 120156, ALLU + RAM + ["38", "1"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Kumanen"),
    "Saracens": (10278, 120157, ALLU + ELE + ["38", "329"], ["12", "101", "87"] + ECO, ["201", "435", "67", "999"] + GOLD, "Sarazenen"),
    "Berbers": (10279, 120158, ALLU + ELE + ["38", "329"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Berber"),
    "Teutons": (10280, 120159, ALLU + RAM + ["38", "569"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Teutonen"),
    "Mapuche": (10281, 120160, ALLU + RAM + ["38"], ["12", "101", "87"] + ECO, ["201", "435", "67"] + GOLD, "Mapuche"),
    "Poles": (10282, 120161, ALLU + RAM + ["38"], ["12", "101", "87", "45", "1734"], ["201", "435", "67"] + GOLD, "Polen"),
}

data = {"age_names": {"base": ["4201", "4202", "4203", "4204"]}, "civs": {}, "data": {"Building": {}, "Tech": {}, "Unit": {}}}
de, en = {}, {}
for name, (nid, hid, u, b, t, dename) in CIVS.items():
    data["civs"][name] = {"internal_name": name, "help_string_id": hid, "name_string_id": nid, "era": "base", "meta": {},
                          "Building": [int(x) for x in b], "Tech": [int(x) for x in t], "Unit": [int(x) for x in u]}
    en[str(nid)] = name
    de[str(nid)] = dename
    # Zweite Spezialtechnologie wie in echten Daten teils ohne Leerzeichen nach „•“
    en[str(hid)] = (f"Test civilization {name} <br>\n<br>\n• Villagers work 10% faster<br>\n• Cavalry +20% HP<br>\n<br>\n"
                    f"<b>Unique Unit:</b><br>\nTestunit (cavalry)<br>\n<br>\n<b>Unique Techs:</b><br>\n• Tech A (+1 range)<br>\n•Tech B (+2 armor)<br>\n<br>\n"
                    f"<b>Team Bonus:</b><br>\nStables work 20% faster")
    # Schrägstrich-Reihen, Zeilenumbruch nach dem Schrägstrich und „LP“ wie in den echten Daten (R3); Vorzeichen mit Minus, Halbgeviertstrich und Plus (N8)
    de[str(hid)] = (f"Testzivilisation {dename} <br>\n<br>\n• Dorfbewohner arbeiten 10 % schneller<br>\n• Kavallerie +20 % TP<br>\n"
                    f"• Gebäude +10/20/30 % LP in der Feudal-/<br>\nRitter-/Imperialzeit<br>\n• Mönche +1 Nahkampf/+1 Durchschlagspanzerung<br>\n"
                    f"• Ritter kosten -20 % Gold<br>\n• Elefanten erleiden –25\u00a0% Bonusschaden<br>\n• Start mit –50 Holz und –100 Nahrung, aber + 50 Gold<br>\n"
                    f"• Jäger arbeiten um +15 % schneller<br>\n<br>\n"
                    f"<b>Spezialeinheit:</b><br>\nTesteinheit (Kavallerie)<br>\n<br>\n<b>Spezialtechnologien:</b><br>\n• Tech A (+1 Reichweite)<br>\n•Tech B (+2 Rüstung)<br>\n<br>\n"
                    f"<b>Teambonus:</b><br>\nStälle arbeiten 20 % schneller")
# Antike-Volk soll herausgefiltert werden
data["civs"]["Egyptians"] = {"internal_name": "Egyptians", "help_string_id": 1, "name_string_id": 2, "era": "antiquity", "meta": {}, "Building": [], "Tech": [], "Unit": []}

for cat, table in (("Unit", UNITS), ("Building", BUILD), ("Tech", TECHS)):
    for i, (sid, e, d) in table.items():
        data["data"][cat][i] = {"ID": int(i), "LanguageNameId": sid, "internal_name": e.upper(), "Cost": {"Wood": 25}}
        # Wie in den echten Daten: Namen stehen bei LanguageNameId + 9000 (Einheiten, Gebäude) bzw. + 10000 (Techs)
        off = 10000 if cat == "Tech" else 9000
        en[str(sid + off)] = e
        de[str(sid + off)] = d
        if cat == "Building" and i in BUILD_HELP:
            en[str(sid + 21000)], de[str(sid + 21000)] = BUILD_HELP[i]
for i, (e, d) in enumerate([("Dark Age", "Dunkle Zeit"), ("Feudal Age", "Feudalzeit"), ("Castle Age", "Ritterzeit"), ("Imperial Age", "Imperialzeit")]):
    en[str(4201 + i)], de[str(4201 + i)] = e, d

with open(os.path.join(out, "data.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
for lang, s in (("de", de), ("en", en)):
    os.makedirs(os.path.join(out, "locales", lang), exist_ok=True)
    with open(os.path.join(out, "locales", lang, "strings.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False)
print("ok", len(data["civs"]), "civs")
