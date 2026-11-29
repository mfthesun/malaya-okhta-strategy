"""Карты пространственной модели, маршрутов и доступности."""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import LineString

import maptools

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"
OUT = ROOT / "presentations/assets"
CRS = 32636
TEAL, CLAY, INK = "#146a61", "#9c4c36", "#252b27"
MODULE_COLORS = {"cape": "#cfb495", "metro": "#cab9cd", "quarter": "#a8c5ac", "station": "#a2c2cb"}


def layer(name):
    return gpd.read_file(PROC / f"{name}.geojson").to_crs(CRS)


def extent(frame, pad):
    xmin, ymin, xmax, ymax = frame.total_bounds
    return xmin - pad, ymin - pad, xmax + pad, ymax + pad


def base(ax, boundary, roads, green, water, rivers):
    boundary.plot(ax=ax, facecolor="#f3eee4", alpha=0.62, edgecolor=INK, lw=1.1, zorder=0)
    water.plot(ax=ax, color="#c2d9e4", alpha=0.85, zorder=1)
    rivers.plot(ax=ax, color="#8eb8ca", linewidth=1.55, zorder=4)
    parks = green[green.kind.isin(["park", "wood", "grass", "garden"])]
    parks.plot(ax=ax, color="#8eaa86", alpha=0.35, edgecolor="none", zorder=2)
    roads[roads.highway.isin(["primary", "secondary", "tertiary"])].plot(
        ax=ax, color="#8d8477", linewidth=0.7, alpha=0.65, zorder=3)


def annotate(ax, point, text, shift=(8, 7)):
    ax.annotate(text, (point.x, point.y), xytext=shift, textcoords="offset points",
                color=INK, fontsize=8.6, fontweight="bold", zorder=15,
                path_effects=maptools.HALO,
                ha="right" if shift[0] < 0 else "left")


def finish(fig, ax, box, styles, name):
    maptools.finish(fig, ax, box, styles, basemap_style="gray", basemap_alpha=0.62,
                    legend_on_map=False, basemap_zoom=15)
    fig.text(0.73, 0.045, "Данные: © OpenStreetMap\ncontributors, ODbL", color=INK, fontsize=7)
    maptools.save_map(fig, OUT / f"okhta_{name}.png")


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    OUT.mkdir(parents=True, exist_ok=True)
    boundary = layer("boundary_versions").query("version == 'v2'")
    roads, green, water = [layer(name) for name in ("roads", "green", "water")]
    osm = json.loads((PROC / "walk_osm.json").read_text(encoding="utf-8"))
    rivers = gpd.GeoSeries([LineString(xy) for xy in osm["rivers"]], crs=4326).to_crs(CRS)
    modules, blocks, routes, access = [layer("pilot_" + name)
                                      for name in ("modules", "blocks", "routes", "access")]
    places = layer("pilot_places").set_index("key")
    stations = layer("stations").query("name == 'Ладожская'")
    outer = extent(boundary, 150)

    fig, ax = maptools.map_figure()
    base(ax, boundary, roads, green, water, rivers)
    keys = []
    for key, color in MODULE_COLORS.items():
        frame = modules[modules.module.eq(key)]
        frame.plot(ax=ax, facecolor=color, edgecolor=INK, linewidth=0.55, alpha=0.80, zorder=5)
        keys.append(Patch(facecolor=color, edgecolor=INK, label=frame.name.iloc[0]))
    blocks.boundary.plot(ax=ax, color=INK, linewidth=0.3, alpha=0.28, zorder=6)
    routes[~routes.key.eq("okkervil_short")].plot(ax=ax, color="#224d46", linewidth=1.7, zorder=7)
    places.loc[["metro", "library"]].plot(ax=ax, color=INK, markersize=19, zorder=10)
    stations.plot(ax=ax, color=INK, markersize=19, zorder=10)
    annotate(ax, places.loc["metro"].geometry, "Новочеркасская", (-6, 12))
    annotate(ax, stations.geometry.iloc[0], "Ладожская", (-5, 12))
    keys += [Line2D([], [], color="#224d46", lw=2, label="Сравниваемые подходы")]
    finish(fig, ax, outer, keys, "modules")

    fig, ax = maptools.map_figure()
    base(ax, boundary, roads, green, water, rivers)
    for key, color in (("neva", CLAY), ("okkervil", TEAL)):
        route = routes[routes.key.eq(key)]
        route.plot(ax=ax, color="#fffdf7", linewidth=5.2, zorder=8)
        route.plot(ax=ax, color=color, linewidth=3.1, zorder=9)
    routes[routes.key.eq("okkervil_short")].plot(ax=ax, color=TEAL, linestyle="--", linewidth=1.6, zorder=10)
    styles = [Line2D([], [], color=CLAY, lw=3, label="Новочеркасская — Нева"),
              Line2D([], [], color=TEAL, lw=3, label="Казанская — Оккервиль"),
              Line2D([], [], color=TEAL, lw=1.6, ls="--", label="Короткий вариант с лестницей"),
              Line2D([], [], color=INK, marker="o", lw=0, label="Начало и конец расчета")]
    focus = places.loc[["metro", "neva", "quarter", "okkervil"]]
    focus.plot(ax=ax, color=INK, markersize=22, zorder=10)
    for key, title, shift in (
        ("metro", "Выход метро", (5, 11)), ("neva", "Нева", (-5, 12)),
        ("quarter", "Казанская ул.", (-6, -14)), ("okkervil", "Оккервиль", (-7, 12)),
    ):
        annotate(ax, places.loc[key].geometry, title, shift)
    finish(fig, ax, extent(routes, 245), styles, "routes")

    fig, ax = maptools.map_figure()
    base(ax, boundary, roads, green, water, rivers)
    styles = []
    for key, color, title in (("metro", CLAY, "От выхода «Новочеркасской»"),
                               ("library", TEAL, "От Малоохтинской библиотеки")):
        area = access[access.key.eq(key)]
        area.plot(ax=ax, color=color, alpha=0.70, edgecolor=color, linewidth=1, zorder=6)
        styles.append(Patch(facecolor=color, label=title))
    for key, title in (("metro", "Выход метро"), ("library", "Библиотека")):
        places.loc[[key]].plot(ax=ax, color=INK, markersize=20, zorder=10)
        annotate(ax, places.loc[key].geometry, title, (7, 12))
    finish(fig, ax, extent(access, 145), styles, "access")


if __name__ == "__main__":
    main()
