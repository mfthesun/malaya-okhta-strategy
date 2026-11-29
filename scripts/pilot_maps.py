"""Карты пространственной модели, маршрутов и доступности."""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import LineString, Point

import maptools

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"
OUT = ROOT / "presentations/assets"
CRS = 32636
TEAL, CLAY, INK = "#0755b4", "#965220", "#162740"
MODULE_COLORS = {"cape": "#edc79c", "metro": "#c8c9ed", "quarter": "#b7d9c1", "station": "#b2d5ec"}


def layer(name):
    return gpd.read_file(PROC / f"{name}.geojson").to_crs(CRS)


def extent(frame, pad):
    xmin, ymin, xmax, ymax = frame.total_bounds
    return xmin - pad, ymin - pad, xmax + pad, ymax + pad


def base(ax, boundary, roads, green, water, rivers):
    boundary.plot(ax=ax, facecolor="#eef2f5", alpha=0.62, edgecolor=INK, lw=1.2, zorder=0)
    water.plot(ax=ax, color="#c2d9e4", alpha=0.85, zorder=1)
    rivers.plot(ax=ax, color="#8eb8ca", linewidth=1.55, zorder=4)
    parks = green[green.kind.isin(["park", "wood", "grass", "garden"])]
    parks.plot(ax=ax, color="#8eaa86", alpha=0.35, edgecolor="none", zorder=2)
    roads[roads.highway.isin(["primary", "secondary", "tertiary"])].plot(
        ax=ax, color="#778190", linewidth=0.7, alpha=0.65, zorder=3)


def annotate(ax, point, text, shift=(8, 7)):
    ax.annotate(text, (point.x, point.y), xytext=shift, textcoords="offset points",
                color=INK, fontsize=12, fontweight="bold", zorder=15,
                path_effects=maptools.HALO,
                ha="right" if shift[0] < 0 else "left")


def finish(fig, ax, box, styles, name, zoom=15):
    maptools.finish(fig, ax, box, styles, basemap_style="gray", basemap_alpha=0.62,
                    legend_on_map=True, basemap_zoom=zoom, legend_fontsize=14)
    ax.text(0.995, 0.024, "Данные: © OpenStreetMap contributors, ODbL",
            fontsize=6.8, color=INK, transform=ax.transAxes, ha="right",
            path_effects=maptools.HALO, zorder=21)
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

    fig, ax = maptools.map_figure(full=True)
    palace = gpd.GeoSeries([Point(30.3158, 59.9398)], crs=4326).to_crs(CRS)
    palace.plot(ax=ax, color=INK, markersize=35, zorder=11)
    boundary.plot(ax=ax, color="#a2c7fb", edgecolor=TEAL, linewidth=2, zorder=10)
    water.plot(ax=ax, color="#c4dceb", alpha=0.65, zorder=1)
    annotate(ax, palace.iloc[0], "Дворцовая площадь", (5, 12))
    annotate(ax, boundary.geometry.iloc[0].representative_point(), "Малая Охта", (-9, 13))
    finish(fig, ax, extent(gpd.GeoSeries([palace.iloc[0], boundary.geometry.iloc[0]], crs=CRS), 950),
           [Patch(facecolor="#a2c7fb", edgecolor=TEAL, label="МО Малая Охта"),
            Line2D([], [], color=INK, marker="o", lw=0, label="Ориентир в центре города")],
           "context", zoom=13)

    fig, ax = maptools.map_figure(full=True)
    base(ax, boundary, roads, green, water, rivers)
    keys = []
    for key, color in MODULE_COLORS.items():
        frame = modules[modules.module.eq(key)]
        frame.plot(ax=ax, facecolor=color, edgecolor=INK, linewidth=0.55, alpha=0.80, zorder=5)
        keys.append(Patch(facecolor=color, edgecolor=INK, label=frame.name.iloc[0]))
    blocks.boundary.plot(ax=ax, color=INK, linewidth=0.3, alpha=0.28, zorder=6)
    routes[~routes.key.eq("okkervil_short")].plot(ax=ax, color="#244d80", linewidth=2.2, zorder=7)
    places.loc[["metro", "library"]].plot(ax=ax, color=INK, markersize=37, zorder=10)
    stations.plot(ax=ax, color=INK, markersize=37, zorder=10)
    annotate(ax, places.loc["metro"].geometry, "Новочеркасская", (-6, 12))
    annotate(ax, stations.geometry.iloc[0], "Ладожская", (-5, 12))
    keys += [Line2D([], [], color="#244d80", lw=2, label="Сравниваемые подходы")]
    finish(fig, ax, outer, keys, "modules")

    fig, ax = maptools.map_figure(full=True)
    base(ax, boundary, roads, green, water, rivers)
    for key, color in (("neva", CLAY), ("okkervil", TEAL)):
        route = routes[routes.key.eq(key)]
        route.plot(ax=ax, color="#fffdf7", linewidth=5.2, zorder=8)
        route.plot(ax=ax, color=color, linewidth=3.1, zorder=9)
    routes[routes.key.eq("okkervil_short")].plot(ax=ax, color=TEAL, linestyle="--", linewidth=1.6, zorder=10)
    styles = [Line2D([], [], color=CLAY, lw=3, label="Новочеркасская — Нева"),
              Line2D([], [], color=TEAL, lw=3, label="К Оккервилю через Гранитную"),
              Line2D([], [], color=TEAL, lw=1.6, ls="--", label="Короткий вариант с лестницей"),
              Line2D([], [], color=INK, marker="o", lw=0, label="Начало и конец расчета")]
    focus = places.loc[["metro", "neva", "quarter", "okkervil"]]
    focus.plot(ax=ax, color=INK, markersize=38, zorder=10)
    for key, title, shift in (
        ("metro", "Выход метро", (5, 11)), ("neva", "Нева", (-5, 12)),
        ("quarter", "Казанская ул.", (-6, -14)), ("okkervil", "Оккервиль", (-7, 12)),
    ):
        annotate(ax, places.loc[key].geometry, title, shift)
    finish(fig, ax, extent(routes, 245), styles, "routes")

    fig, ax = maptools.map_figure(full=True)
    base(ax, boundary, roads, green, water, rivers)
    styles = []
    for key, color, title in (("metro", "#b87936", "400 м от выхода метро"),
                               ("library", "#14779b", "400 м от библиотеки")):
        area = access[access.key.eq(key)]
        area.plot(ax=ax, color=color, alpha=0.70, edgecolor=color, linewidth=1, zorder=6)
        styles.append(Patch(facecolor=color, label=title))
    for key, title in (("metro", "Выход метро"), ("library", "Библиотека")):
        places.loc[[key]].plot(ax=ax, color=INK, markersize=20, zorder=10)
        annotate(ax, places.loc[key].geometry, title, (7, 12))
    finish(fig, ax, extent(access, 145), styles, "access")


if __name__ == "__main__":
    main()
