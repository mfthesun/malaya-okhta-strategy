"""Модули стратегии из расчетных кварталов. Запуск в .venv-blocksnet."""
import json
from pathlib import Path

import geopandas as gpd
from blocksnet.blocks.cutting import cut_urban_blocks
from shapely.geometry import LineString, Point

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"
CRS = 32636
STREETS = {"primary", "secondary", "tertiary", "residential", "unclassified"}
MODULES = {
    "cape": ("Мыс и берег Невы", (30.4070, 59.9412)),
    "metro": ("Новочеркасская и кварталы", (30.4075, 59.9258)),
    "quarter": ("Оккервиль и квартал 31", (30.4249, 59.9254)),
    "station": ("Подходы к Ладожской", (30.4380, 59.9326)),
}


def main():
    boundary = gpd.read_file(PROC / "boundary_versions.geojson").query("version == 'v2'")
    boundary = boundary[["geometry"]].to_crs(CRS)
    roads = gpd.read_file(PROC / "roads.geojson")
    roads = roads.loc[roads.highway.isin(STREETS), "geometry"]
    walk = json.loads((PROC / "walk_osm.json").read_text(encoding="utf-8"))
    rail = gpd.GeoSeries([LineString(xy) for xy in walk["rail"]], crs=4326)
    lines = gpd.GeoDataFrame(geometry=[*roads, *rail], crs=4326).to_crs(CRS)
    lines = lines.clip(boundary, keep_geom_type=True).reset_index(drop=True)
    water = gpd.read_file(PROC / "water.geojson")[["geometry"]].to_crs(CRS)
    water = water.clip(boundary, keep_geom_type=True)
    blocks = cut_urban_blocks(boundary.reset_index(drop=True), lines,
                             water.reset_index(drop=True))
    anchors = gpd.GeoSeries({k: Point(xy) for k, (_, xy) in MODULES.items()}, crs=4326).to_crs(CRS)
    blocks["module"] = blocks.geometry.representative_point().apply(
        lambda point: anchors.distance(point).idxmin())
    assert blocks.geometry.is_valid.all() and set(blocks.module) == set(MODULES)
    blocks = blocks[["module", "geometry"]]
    modules = blocks.dissolve(by="module", as_index=False)
    modules["name"] = modules.module.map({k: name for k, (name, _) in MODULES.items()})
    assert modules.geometry.is_valid.all()
    for name, frame in (("pilot_blocks", blocks), ("pilot_modules", modules)):
        frame.to_crs(4326).to_file(PROC / f"{name}.geojson", driver="GeoJSON")
    print(f"{len(blocks)} кварталов, {len(modules)} модулей")


if __name__ == "__main__":
    main()
