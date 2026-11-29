"""Сверка демографии и параметров маршрутов с документами и слайдами."""
import argparse
import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", action="store_true", help="Испортить один ожидаемый результат")
    args = parser.parse_args()
    population = pd.read_csv(ROOT / "data/raw/population_spb_mo_2010_2025.csv",
                             sep=None, engine="python", encoding="utf-8-sig")
    row = population.set_index("территория").loc["МО Малая Охта"]
    diagnostics = (ROOT / "docs/diagnostics.md").read_text(encoding="utf-8")
    strategy = (ROOT / "docs/strategy.md").read_text(encoding="utf-8")
    deck = json.loads((ROOT / "presentations/deck.json").read_text(encoding="utf-8"))
    slides = json.dumps(deck, ensure_ascii=False)
    manuscript = (ROOT / "presentations/slides.md").read_text(encoding="utf-8")
    routes = gpd.read_file(ROOT / "data/processed/pilot_routes.geojson").set_index("key").to_crs(32636)
    access = gpd.read_file(ROOT / "data/processed/pilot_access.geojson")
    modules = gpd.read_file(ROOT / "data/processed/pilot_modules.geojson")
    count_2010 = int(row["ВПН-2010"]) + int(args.control)
    boundary = gpd.read_file(ROOT / "data/processed/boundary_versions.geojson").to_crs(32636)
    municipal = boundary.set_index("version").loc["v2"].geometry
    area = f"{municipal.area / 1e6:.2f}".replace(".", ",") + " км²"
    houses = gpd.read_file(ROOT / "data/processed/house_age.geojson").to_crs(32636)
    years = houses.loc[houses.isApartmentBuilding.eq(1) & houses.centroid.within(municipal), "year"].dropna()
    cohorts = pd.cut(years, [0, 1945, 1964, 1991, float("inf")]).value_counts(sort=False)
    displayed_cohorts = next(page for page in deck if page["kind"] == "bars")
    ages = pd.read_csv(ROOT / "data/raw/age_sex_spb_districts_2024.csv",
                       encoding="utf-8-sig").set_index("район").loc["Красногвардейский район"]
    age_groups = ages[["моложе трудоспособного", "трудоспособного", "старше трудоспособного"]]
    age_labels = [f"{100 * n / ages['всего, чел.']:.1f}%".replace(".", ",") for n in age_groups]
    displayed_ages = next(page for page in deck if page["kind"] == "demography")
    library = gpd.read_file(ROOT / "data/processed/pilot_library.geojson").to_crs(32636)
    library_path = library[library.key.eq("path")].iloc[0]
    library_distance = round(library_path.geometry.length)
    population_table = population.loc[population["район"].notna() &
                                      population["территория"].ne(population["район"]), "01.01.2025"]
    population_comparison = next(page for page in deck if page["kind"] == "population-fact")
    big_okhta = boundary.set_index("version").loc["v3"].geometry.difference(municipal)
    big_years = houses.loc[houses.isApartmentBuilding.eq(1) & houses.centroid.within(big_okhta), "year"].dropna()
    house_comparison = [(
        f"{100 * group.between(1946, 1964).mean():.1f}%".replace(".", ","),
        f"{group.between(1946, 1964).sum()} из {len(group)}"
    ) for group in [years, big_years]]
    population_city = pd.read_csv(ROOT / "data/raw/age_sex_spb_districts_2024.csv",
                                  encoding="utf-8-sig").set_index("район").loc["Санкт-Петербург"]
    age_city_labels = [f"{100 * population_city[k] / population_city['всего, чел.']:.1f}%".replace(".", ",")
                       for k in age_groups.index]
    review = (ROOT / "docs/source_review.md").read_text(encoding="utf-8")
    cross_sections = [((637, 450), (689, 438)), ((696, 719), (719, 712))]
    photo_widths = [round(((x2 - x1)**2 + (y2 - y1)**2)**0.5 * 170 / 1275)
                    for (x1, y1), (x2, y2) in cross_sections]
    checks = {
        "Оценка ширины покрытия у Невы по аэрофотосъемке": all(
            f"около {width} м" in review for width in photo_widths),
        "Численность ВПН-2010 в диагностике": f"{count_2010:,}".replace(",", " ") in diagnostics,
        "Численность 01.01.2025 в диагностике и защите": all(
            f'{int(row["01.01.2025"]):,}'.replace(",", " ") in text
            for text in [diagnostics, slides, manuscript]),
        "Сравнение численности по муниципальным образованиям": (
            len(population_table) == 111 and population_comparison["items"][0][1] ==
            f"{int(population_table.median()):,}".replace(",", " ")
            and population_comparison["items"][1][1] ==
            f"{int(population.set_index('территория').loc['МО Большая Охта', '01.01.2025']):,}".replace(",", " ")),
        "Сравнение доли домов 1946–1964 годов в двух округах": (
            house_comparison == [tuple(item[1:]) for item in displayed_cohorts["comparison"]]
            and all(value in manuscript for pair in house_comparison for value in pair)),
        "Возрастные доли по Петербургу": (
            age_city_labels == [item[1] for item in displayed_ages["city"]]
            and all(n in manuscript for n in age_city_labels)),
        "Число домов с годом постройки в двух округах": all(
            f"{len(years) + len(big_years)} многоквартирных домов" in text
            for text in [displayed_cohorts["source"], manuscript]),
        "Площадь муниципального контура": area in diagnostics,
        "Периоды постройки многоквартирных домов": (
            cohorts.tolist() == [int(item[1]) for item in displayed_cohorts["items"]]
            and int(cohorts.sum()) == len(years)
            and all(str(n) in diagnostics for n in [*cohorts, len(years)])),
        "Доли возрастных групп Красногвардейского района": (
            int(age_groups.sum()) == int(ages["всего, чел."])
            and age_labels == [item[1] for item in displayed_ages["items"]]
            and all(n in diagnostics and n in manuscript for n in age_labels)),
        "Путь от выхода метро к библиотеке": library_distance == library_path.length_m
        and all(f"{library_distance} м" in text for text in [slides, manuscript]),
        "Четыре разных модуля": len(modules) == modules.module.nunique() == 4,
        "Две изохроны по 400 м": set(access.key) == {"metro", "library"}
        and access.distance_m.eq(400).all(),
        "У маршрутов одинаковые опоры внутри сравнения Оккервиля": (
            routes.loc["okkervil", ["first_node", "last_node"]]
            .equals(routes.loc["okkervil_short", ["first_node", "last_node"]])),
        "Вариант через Гранитную исключает лестницы": (
            routes.loc["okkervil", "steps_segments"] == 0
            and routes.loc["okkervil_short", "steps_segments"] > 0),
        "На подходе к Неве учитываются узлы переходов": routes.loc["neva", "crossings"] > 0,
    }
    for key, route in routes.iterrows():
        length = round(route.geometry.length)
        stated = f"{length:,}".replace(",", " ") + " м"
        checks[f"Длина {key} в данных и стратегии"] = (
            length == route.length_m and stated in strategy)
    for label, passed in checks.items():
        print(f"{'OK' if passed else 'FAIL'}  {label}")
    passed = sum(checks.values())
    print(f"Итог: {passed}/{len(checks)}")
    return int(passed != len(checks))


if __name__ == "__main__":
    raise SystemExit(main())
