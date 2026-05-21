#!/usr/bin/env python3
"""Generate menu HTML and translation JSON for AVE."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def item(key, pl_name, pl_price, pl_desc, en_name, en_price, en_desc):
    return {
        "key": key,
        "pl": {"name": pl_name, "price": pl_price, "desc": pl_desc},
        "en": {"name": en_name, "price": en_price, "desc": en_desc},
    }


def note(key, pl_text, en_text):
    return {"key": key, "note": True, "pl": pl_text, "en": en_text}


def item_html(it):
    if it.get("note"):
        k = it["key"]
        return f"""                <li class="menu-item menu-item--note">
                  <p class="menu-item-desc" data-i18n="menu.{k}">{it["pl"]}</p>
                </li>"""
    k = it["key"]
    pl = it["pl"]
    price = (
        f'\n                    <span class="menu-item-price" data-i18n="menu.{k}.price">{pl["price"]}</span>'
        if pl["price"]
        else ""
    )
    desc = (
        f'\n                  <p class="menu-item-desc" data-i18n="menu.{k}.desc">{pl["desc"]}</p>'
        if pl.get("desc")
        else ""
    )
    return f"""                <li class="menu-item">
                  <div class="menu-item-head">
                    <span class="menu-item-name" data-i18n="menu.{k}.name">{pl["name"]}</span>{price}
                  </div>{desc}
                </li>"""


def sub(i18n, text):
    return f'              <h4 class="menu-subcategory-heading" data-i18n="{i18n}">{text}</h4>\n'


BREAKFAST = [
    item(
        "food.poached_comfort",
        "Poached Comfort",
        "37 zł",
        "Jaja poche, labneh, pieczone papryki, masło szałwiowe, granat, orzeszki pinii",
        "Poached Comfort",
        "37 PLN",
        "Poached eggs, labneh, roasted peppers, sage brown butter, pomegranate, pine nuts",
    ),
    item(
        "food.morning_sunnies",
        "AVE Morning Sunnies",
        "37 zł",
        "Jaja sadzone, awokado, fasola maślana, grillowany halloumi",
        "AVE Morning Sunnies",
        "37 PLN",
        "Fried eggs, avocado, butter beans, grilled halloumi",
    ),
    item(
        "food.shakshuka_chorizo",
        "Shakshuka z Chorizo",
        "37 zł",
        "Bakłażan, cukinia, jaja poche, kolendra, chleb",
        "Shakshuka with Chorizo",
        "37 PLN",
        "Eggplant, zucchini, poached eggs, coriander, bread",
    ),
    item(
        "food.soft_scramble",
        "Soft Scramble",
        "38 zł",
        "Kremowa jajecznica z frankfurterkami na brioszce",
        "Soft Scramble",
        "38 PLN",
        "Creamy scrambled eggs with frankfurters on brioche",
    ),
]

TOASTS = [
    item(
        "food.velvet_egg_bacon",
        "Velvet Egg & Bacon",
        "39 zł",
        "Jajecznica, karmelizowany boczek, majonez hoisin",
        "Velvet Egg & Bacon",
        "39 PLN",
        "Scrambled eggs, caramelized bacon, hoisin mayo",
    ),
    item(
        "food.shrimp_scramble",
        "Jajecznica z Krewetkami",
        "43 zł",
        "Jajecznica z krewetkami, awokado, tost",
        "Scrambled Eggs with Shrimp",
        "43 PLN",
        "Scrambled eggs with shrimp, avocado, toast",
    ),
    item(
        "food.spicy_scramble_toast",
        "Spicy Scramble Toast",
        "39 zł",
        "Kiełbasa nduja, ricotta, miód cytrynowy",
        "Spicy Scramble Toast",
        "39 PLN",
        "Nduja sausage, ricotta, lemon honey",
    ),
]

SWEET = [
    item(
        "food.french_toast_fingers",
        "French Toast Fingers",
        "35 zł",
        "Brioszka, ser waniliowy, sos z czarnej porzeczki",
        "French Toast Fingers",
        "35 PLN",
        "Brioche, vanilla cream cheese, blackcurrant sauce",
    ),
    item(
        "food.soft_cheese_pancakes",
        "Soft Cheese Pancakes",
        "36 zł",
        "Syrniki z solonym karmelem",
        "Soft Cheese Pancakes",
        "36 PLN",
        "Syrniki with salted caramel",
    ),
    item(
        "food.baby_dutch",
        "Baby Dutch",
        "37 zł",
        "Waniliowy mascarpone, orzechy pekan, syrop klonowy",
        "Baby Dutch",
        "37 PLN",
        "Vanilla mascarpone, pecans, maple syrup",
    ),
]

SCHNITZELS = [
    item(
        "evening.schnitzel_wiener",
        "Schnitzel Wiener",
        "75 zł",
        "Cielęcy sznycel z musztardowym purée ziemniaczanym",
        "Schnitzel Wiener",
        "75 PLN",
        "Veal schnitzel with mustard potato purée",
    ),
    item(
        "evening.kimchitzel",
        "Kimchitzel Pork",
        "59 zł",
        "Wieprzowy sznycel, kimchi, smażony ryż",
        "Kimchitzel Pork",
        "59 PLN",
        "Pork schnitzel, kimchi, fried rice",
    ),
    item(
        "evening.chicknitzel",
        "Chicknitzel",
        "59 zł",
        "Kurczak w stylu Cezar",
        "Chicknitzel",
        "59 PLN",
        "Chicken schnitzel Caesar-style",
    ),
    item(
        "evening.schnitzbun",
        "Schnitzbun",
        "59 zł",
        "Chrupiąca kanapka z kurczakiem, cheddar i boczkiem",
        "Schnitzbun",
        "59 PLN",
        "Crispy chicken sandwich with cheddar & bacon",
    ),
    item(
        "evening.cauliflower_schnitzel",
        "Cauliflower Schnitzel",
        "49 zł",
        "Wegetariański sznycel ze szpinakowym beszamelem",
        "Cauliflower Schnitzel",
        "49 PLN",
        "Vegetarian schnitzel with spinach béchamel",
    ),
]

MAIN_DISHES = [
    item("evening.soft_veal", "Soft Veal & Capers", "65 zł", "", "Soft Veal & Capers", "65 PLN", ""),
    item("evening.kopytka", "Smażone Kopytka", "39 zł", "", "Smażone Kopytka", "39 PLN", ""),
    item("evening.eggplant_beans", "Eggplant Butter Beans", "52 zł", "", "Eggplant Butter Beans", "52 PLN", ""),
    item("evening.cordon_bleu", "Cordon Bleu", "59 zł", "", "Cordon Bleu", "59 PLN", ""),
    item("evening.beef_shank", "Beef Shank & Chimichurri", "63 zł", "", "Beef Shank & Chimichurri", "63 PLN", ""),
    item("evening.caesar_bowl", "AVE Cezar Bowl", "55 zł", "", "AVE Cezar Bowl", "55 PLN", ""),
    item("evening.verde_bowl", "AVE Verde Bowl", "49 zł", "", "AVE Verde Bowl", "49 PLN", ""),
]

SOUPS = [
    item("evening.gulaszowa", "Gulaszowa", "39 zł", "", "Gulaszowa", "39 PLN", ""),
    item("evening.rosol", "Rosół na Ogonach Wołowych", "29 zł", "", "Rosół na Ogonach Wołowych", "29 PLN", ""),
]

STARTERS = [
    item("evening.tatar", "Tatar Wołowy", "47 zł", "", "Tatar Wołowy", "47 PLN", ""),
    item("evening.kofty", "Kofty Wołowe", "42 zł", "", "Kofty Wołowe", "42 PLN", ""),
    item("evening.zucchini_miso", "Cukinia w Miso i Sezamie", "34 zł", "", "Cukinia w Miso i Sezamie", "34 PLN", ""),
    item("evening.padron", "Grillowane Padróny", "36 zł", "", "Grillowane Padróny", "36 PLN", ""),
    item("evening.broccoli", "Palone Mini Brokuły", "32 zł", "", "Palone Mini Brokuły", "32 PLN", ""),
    item("evening.shrimp_chorizo", "Krewetki z Chorizo", "59 zł", "", "Krewetki z Chorizo", "59 PLN", ""),
]

LUNCH_SET = note(
    "evening.lunch_set",
    "Lunch Set — Zupa + Danie główne · 39 zł (pon.–pt.)",
    "Lunch Set — Soup + Main · 39 PLN (Mon–Fri)",
)

META_PL = {
    "eyebrow": "Śniadania · sznyce · wieczorem",
    "title": "Menu",
    "lead": "Od porannego talerza po wieczorny sznyce — cały dzień w AVE.",
    "catMorning": "Rano",
    "catBreakfast": "Śniadania",
    "catToasts": "Tosty",
    "catSweet": "Słodkie",
    "catEvening": "Wieczorem",
    "catSchnitzels": "Sznyce",
    "catMainDishes": "Dania główne",
    "catSoups": "Zupy",
    "catStarters": "Przystawki",
    "serviceNote": "",
}

META_EN = {
    "eyebrow": "Breakfast · schnitzel · evening",
    "title": "Menu",
    "lead": "From morning plates to evening schnitzel — all day at AVE.",
    "catMorning": "Morning",
    "catBreakfast": "Breakfast",
    "catToasts": "Toasts",
    "catSweet": "Sweet",
    "catEvening": "Evening",
    "catSchnitzels": "Schnitzels",
    "catMainDishes": "Main Dishes",
    "catSoups": "Soups",
    "catStarters": "Starters",
    "serviceNote": "",
}


def render_list(items):
    return "\n".join(item_html(i) for i in items)


def build_menu_json_for_lang(meta, all_items, lang):
    menu = dict(meta)
    for it in all_items:
        if it.get("note"):
            menu[it["key"]] = it[lang]
            continue
        src = it[lang]
        entry = {"name": src["name"], "price": src["price"] or ""}
        if src.get("desc"):
            entry["desc"] = src["desc"]
        parts = it["key"].split(".")
        cur = menu
        for p in parts[:-1]:
            cur = cur.setdefault(p, {})
        cur[parts[-1]] = entry
    return menu


def main():
    morning_items = BREAKFAST + TOASTS + SWEET + [LUNCH_SET]
    evening_items = SCHNITZELS + MAIN_DISHES + SOUPS + STARTERS
    all_items = morning_items + evening_items

    morning_html = f"""            <div class="menu-category">
              <h3 class="menu-category-heading" data-i18n="menu.catMorning">Rano</h3>
{sub("menu.catBreakfast", "Śniadania")}
              <ul class="menu-items">
{render_list(BREAKFAST)}
              </ul>
{sub("menu.catToasts", "Tosty")}
              <ul class="menu-items">
{render_list(TOASTS)}
              </ul>
{sub("menu.catSweet", "Słodkie")}
              <ul class="menu-items">
{render_list(SWEET)}
              </ul>
              <ul class="menu-items">
{render_list([LUNCH_SET])}
              </ul>
            </div>"""

    evening_html = f"""            <div class="menu-category">
              <h3 class="menu-category-heading" data-i18n="menu.catEvening">Wieczorem</h3>
{sub("menu.catSchnitzels", "Sznyce")}
              <ul class="menu-items">
{render_list(SCHNITZELS)}
              </ul>
{sub("menu.catMainDishes", "Dania główne")}
              <ul class="menu-items">
{render_list(MAIN_DISHES)}
              </ul>
{sub("menu.catSoups", "Zupy")}
              <ul class="menu-items">
{render_list(SOUPS)}
              </ul>
{sub("menu.catStarters", "Przystawki")}
              <ul class="menu-items">
{render_list(STARTERS)}
              </ul>
            </div>"""

    catalog = f"""          <div class="menu-catalog">
            <div class="menu-catalog-columns">
              <div class="menu-catalog-col menu-catalog-col--food">
{morning_html}
              </div>
              <div class="menu-catalog-col menu-catalog-col--drinks">
{evening_html}
              </div>
            </div>
          </div>"""

    index = (ROOT / "index.html").read_text()
    new_index = re.sub(
        r'          <div class="menu-catalog">[\s\S]*?</div>\n        </div>\n      </section>\n\n      <!-- Gallery -->',
        catalog + "\n        </div>\n      </section>\n\n      <!-- Gallery -->",
        index,
        count=1,
    )
    if new_index == index:
        raise SystemExit("Could not replace menu-catalog in index.html")

    (ROOT / "index.html").write_text(new_index)

    for lang, meta in [("pl", META_PL), ("en", META_EN)]:
        path = ROOT / "translations" / f"{lang}.json"
        data = json.loads(path.read_text())
        data["menu"] = build_menu_json_for_lang(meta, all_items, lang)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")

    print("OK:", len([i for i in all_items if not i.get("note")]), "dishes,", len([i for i in all_items if i.get("note")]), "notes")


if __name__ == "__main__":
    main()
