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
}
BUILD = {"12": (5135, "Barracks", "Kaserne"), "101": (5136, "Stable", "Stall"), "87": (5137, "Archery Range", "Schießanlage")}
TECHS = {"201": (7201, "Bracer", "Armschutz"), "435": (7435, "Bloodlines", "Blutlinien"), "67": (7067, "Forging", "Schmieden"), "999": (7999, "Hidden bonus", "Versteckter Bonus")}

ALLU = ["4", "441"]
CIVS = {
    # name: (name_id, help_id, units, buildings, techs, de_name)
    "Britons": (10271, 120150, ALLU + ["38", "8"], ["12", "101", "87"], ["201", "435", "67"], "Briten"),
    "Franks": (10272, 120151, ALLU + ["38", "569"], ["12", "101", "87"], ["201", "435", "67"], "Franken"),
    "Aztecs": (10273, 120152, ["4", "751"], ["12", "87"], ["201", "67"], "Azteken"),
    "Mayans": (10274, 120153, ["4", "751"], ["12", "87"], ["201", "67"], "Maya"),
    "Incas": (10275, 120154, ["4", "751"], ["12", "87"], ["201", "67"], "Inka"),
    "Mongols": (10276, 120155, ALLU + ["38", "1"], ["12", "101", "87"], ["435", "67"], "Mongolen"),
    "Cumans": (10277, 120156, ALLU + ["38", "1"], ["12", "101", "87"], ["201", "435", "67"], "Kumanen"),
    "Saracens": (10278, 120157, ALLU + ["38", "329"], ["12", "101", "87"], ["201", "435", "67", "999"], "Sarazenen"),
    "Berbers": (10279, 120158, ALLU + ["38", "329"], ["12", "101", "87"], ["201", "435", "67"], "Berber"),
    "Teutons": (10280, 120159, ALLU + ["38", "569"], ["12", "101", "87"], ["201", "435", "67"], "Teutonen"),
    "Mapuche": (10281, 120160, ALLU + ["38"], ["12", "101", "87"], ["201", "435", "67"], "Mapuche"),
}

data = {"age_names": {"base": [1, 2, 3, 4]}, "civs": {}, "data": {"Building": {}, "Tech": {}, "Unit": {}}}
de, en = {}, {}
for name, (nid, hid, u, b, t, dename) in CIVS.items():
    data["civs"][name] = {"internal_name": name, "help_string_id": hid, "name_string_id": nid, "era": "base", "meta": {},
                          "Building": [int(x) for x in b], "Tech": [int(x) for x in t], "Unit": [int(x) for x in u]}
    en[str(nid)] = name
    de[str(nid)] = dename
    en[str(hid)] = (f"Test civilization {name} <br>\n<br>\n• Villagers work 10% faster<br>\n• Cavalry +20% HP<br>\n<br>\n"
                    f"<b>Unique Unit:</b><br>\nTestunit (cavalry)<br>\n<br>\n<b>Unique Techs:</b><br>\n• Tech A (+1 range)<br>\n<br>\n"
                    f"<b>Team Bonus:</b><br>\nStables work 20% faster")
    de[str(hid)] = (f"Testzivilisation {dename} <br>\n<br>\n• Dorfbewohner arbeiten 10 % schneller<br>\n• Kavallerie +20 % TP<br>\n<br>\n"
                    f"<b>Spezialeinheit:</b><br>\nTesteinheit (Kavallerie)<br>\n<br>\n<b>Spezialtechnologien:</b><br>\n• Tech A (+1 Reichweite)<br>\n<br>\n"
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

with open(os.path.join(out, "data.json"), "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
for lang, s in (("de", de), ("en", en)):
    os.makedirs(os.path.join(out, "locales", lang), exist_ok=True)
    with open(os.path.join(out, "locales", lang, "strings.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False)
print("ok", len(data["civs"]), "civs")
