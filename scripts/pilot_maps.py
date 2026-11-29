"""Карты защиты из сохраненных векторных данных на подложке Esri World Gray Canvas."""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import substring

import maptools

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"
OUT = ROOT / "presentations/assets"
CRS = 32636
INK, BLUE, GREEN, AMBER = "#162740", "#125ab8", "#2c7552", "#a3542c"
AGES = [("До 1946 г.", "#96446c"), ("1946–1964", "#1d64a8"),
        ("1965–1991", "#348367"), ("С 1992 г.", "#b9712f")]
OSM = "© OpenStreetMap, ODbL"


def layer(name):
    return gpd.read_file(PROC / f"{name}.geojson").to_crs(CRS)


def extent(frame, pad):
    a, b, c, d = frame.total_bounds
    return a - pad, b - pad, c + pad, d + pad


def symbol(color, text, marker="o"):
    return Line2D([], [], color=color, lw=0, marker=marker, ms=8, label=text)


def label(ax, geom, name, shift=(6, 7), size=11):
    ax.annotate(name, (geom.x, geom.y), xytext=shift, textcoords="offset points", color=INK,
                fontsize=size, weight="bold", zorder=30, path_effects=maptools.HALO,
                ha="right" if shift[0] < 0 else "left")


def marked(ax, geom, name, color=INK, shift=(5, 8)):
    ax.scatter(geom.x, geom.y, color=color, edgecolors="white", s=42, zorder=25)
    label(ax, geom, name, shift)


def finish(fig, ax, bounds, keys, file, credit=OSM):
    maptools.atlas_finish(fig, ax, bounds, keys, credit)
    maptools.save_map(fig, OUT / f"okhta_{file}.png")


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    boundary = layer("boundary_versions").query("version == 'v2'")
    district = gpd.read_file(ROOT / "data/raw/krasnogvardeysky_osm.geojson").to_crs(CRS)
    roads, green, water, buildings = [layer(n) for n in ("roads", "green", "water", "building")]
    routes, modules, library = [layer("pilot_" + n) for n in ("routes", "modules", "library")]
    places = layer("pilot_places").set_index("key").geometry
    station = layer("stations").query("name == 'Ладожская'").geometry.iloc[0]
    osm = json.loads((PROC / "walk_osm.json").read_text())
    rivers = gpd.GeoSeries([LineString(xy) for xy in osm["rivers"]], crs=4326).to_crs(CRS)
    def xy(lon, lat):
        return gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CRS).iloc[0]

    river = rivers.loc[2]
    north = xy(30.4281, 59.93198)
    south = xy(30.4327, 59.92802)
    shore = substring(river, river.project(north), river.project(south))
    corners = [xy(30.42145, 59.93016), north, *[Point(c) for c in shore.coords], south,
               xy(30.42976, 59.92549), xy(30.42348, 59.92527),
               xy(30.42328, 59.92540), xy(30.42165, 59.92662)]
    quarter = gpd.GeoSeries([Polygon([(p.x, p.y) for p in corners])], crs=CRS)
    assert quarter.is_valid.all() and quarter.iloc[0].buffer(20).covers(places["quarter"])

    def base(detail=False):
        fig, ax = maptools.map_figure(full=True)
        ax.set_facecolor("#f4f4ef")
        ax.patch.set_visible(True)
        boundary.plot(ax=ax, facecolor="none", edgecolor="#5c6d7a", linewidth=1, zorder=1)
        green[green.kind.isin(["park", "wood", "grass", "garden"])].plot(
            ax=ax, color="#cddcc6", edgecolor="none", zorder=2)
        water.plot(ax=ax, color="#bbd8e9", zorder=4)
        rivers.plot(ax=ax, color="#8bbbd2", linewidth=3.1, zorder=4)
        if detail:
            buildings.plot(ax=ax, color="#d8d8d3", edgecolor="white", linewidth=0.25, zorder=3)
        roads[roads.highway.isin(["primary", "secondary", "tertiary", "residential"])].plot(
            ax=ax, color="#9ba5a7", linewidth=0.64, zorder=5)
        return fig, ax

    palace = xy(30.3158, 59.9398)
    fig, ax = maptools.map_figure(full=True)
    water.plot(ax=ax, color="#bbd8e9", zorder=1)
    district.plot(ax=ax, color="#d2dce3", alpha=0.64, edgecolor="#617582", linewidth=1.2, zorder=2)
    boundary.plot(ax=ax, color="#79aae1", edgecolor=BLUE, linewidth=1.4, zorder=3)
    marked(ax, palace, "Дворцовая площадь", shift=(6, 8))
    label(ax, boundary.geometry.iloc[0].representative_point(), "Малая Охта", (-6, -16), 12)
    label(ax, district.geometry.iloc[0].representative_point(), "Красногвардейский\nрайон", (5, 4), 12)
    label(ax, xy(30.3725, 59.9435), "Нева", (0, 0))
    finish(fig, ax, extent(gpd.GeoSeries([palace, district.geometry.iloc[0]], crs=CRS), 650),
           [Patch(facecolor="#d2dce3", edgecolor="#617582", label="Административный район"),
            Patch(facecolor="#79aae1", edgecolor=BLUE, label="Муниципальный округ"),
            symbol(INK, "Дворцовая площадь")], "context")

    outer = extent(boundary, 210)
    fig, ax = base(True)
    houses = layer("house_age")
    years = houses[houses.isApartmentBuilding.eq(1) & houses.centroid.within(boundary.geometry.iloc[0]) &
                   houses.year.notna()].copy()
    years["period"] = pd.cut(years.year, [0, 1945, 1964, 1991, float("inf")], labels=[v for v, _ in AGES])
    assert len(years) == 221 and years["period"].notna().all()
    for name, color in AGES:
        years[years.period.eq(name)].representative_point().plot(ax=ax, color=color,
                       markersize=12, edgecolor="white", linewidth=0.26, zorder=12)
    for name, p in (("Нева", places["neva"]), ("Оккервиль", places["okkervil"])):
        label(ax, p, name)
    finish(fig, ax, outer, [symbol(color, name) for name, color in AGES], "ages",
           OSM + " · © how-old-is-this.house, ODbL · выборка ИТМО")

    fig, ax = base()
    colors = ["#f2d6ab", "#c5d8ef", "#bedac4", "#dad6e9"]
    names = ["Мыс и Нева", "Новочеркасская", "Оккервиль", "Ладожская"]
    for no, (key, name, color) in enumerate(zip(("cape", "metro", "quarter", "station"), names, colors), 1):
        part = modules[modules.module.eq(key)]
        part.plot(ax=ax, facecolor=color, edgecolor="#627480", linewidth=0.75, alpha=0.9, zorder=7)
        p = part.geometry.union_all().representative_point()
        ax.text(p.x, p.y, str(no), color=INK, fontsize=15, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="circle,pad=0.22", facecolor="white", edgecolor="none"), zorder=15)
    finish(fig, ax, outer, [Patch(facecolor=c, edgecolor="#627480", label=f"{i}  {n}")
           for i, (n, c) in enumerate(zip(names, colors), 1)], "modules")

    focus = extent(gpd.GeoSeries([quarter.iloc[0], places["library"], places["metro"], station], crs=CRS), 205)
    route = routes[routes.key.eq("okkervil")]
    for mode in ("pilots", "quarter", "routes"):
        fig, ax = base(True)
        quarter.plot(ax=ax, facecolor="#d8e7c7", edgecolor=GREEN, alpha=0.75, linewidth=1.5, zorder=8)
        label(ax, quarter.iloc[0].representative_point(), "Квартал 31", (-16, 8), 13)
        label(ax, xy(30.4242, 59.93125), "Заневский пр.", (3, 12))
        label(ax, xy(30.4224, 59.9266), "пр. Шаумяна", (-3, -10))
        label(ax, xy(30.4256, 59.92545), "Казанская ул.", (-4, -15))
        label(ax, xy(30.4314, 59.92675), "Гранитная ул.", (8, -10))
        label(ax, xy(30.42912, 59.9307), "р. Оккервиль", (8, 6))
        keys = [Patch(facecolor="#d8e7c7", edgecolor=GREEN, label="Квартал 31")]
        if mode == "routes":
            route.plot(ax=ax, color="white", linewidth=6, zorder=13)
            route.plot(ax=ax, color=BLUE, linewidth=3.2, zorder=14)
            marked(ax, places["quarter"], "1  Выход из дворов", shift=(-11, 14))
            mid = route.geometry.iloc[0].interpolate(0.62, normalized=True)
            marked(ax, mid, "2  Тротуары и переходы", shift=(-7, -15))
            marked(ax, places["okkervil"], "3  Выход к дорожке", shift=(7, 5))
            keys += [Line2D([], [], color=BLUE, lw=3, label="Путь для благоустройства"),
                     symbol(INK, "Места для работ")]
            bounds = extent(gpd.GeoSeries([quarter.iloc[0], route.geometry.iloc[0]], crs=CRS), 115)
        elif mode == "quarter":
            gpd.clip(buildings, quarter).plot(ax=ax, color="#a1aeaa", edgecolor="white",
                                             linewidth=0.3, zorder=9)
            keys.append(Patch(facecolor="#a1aeaa", edgecolor="#82918c", label="Контуры зданий"))
            bounds = extent(quarter, 155)
        else:
            marked(ax, places["library"], "Библиотека\n«Малоохтинская»", AMBER, (-6, 10))
            marked(ax, places["metro"], "Новочеркасская", INK, (6, 9))
            marked(ax, station, "Ладожская", INK, (5, 8))
            keys += [symbol(AMBER, "Библиотека"), symbol(INK, "Станция метро")]
            bounds = focus
        finish(fig, ax, bounds, keys, mode, OSM + " · СПб ГБУ «Ленсвет»")

    fig, ax = base(True)
    path = library[library.key.eq("path")]
    path.plot(ax=ax, color="white", linewidth=6, zorder=13)
    path.plot(ax=ax, color=AMBER, linewidth=3.5, zorder=14)
    marked(ax, places["metro"], "Выход «Новочеркасской»", INK, (5, 10))
    marked(ax, places["library"], "«Малоохтинская»", AMBER, (6, -15))
    label(ax, xy(30.4149, 59.9273), "Новочеркасский пр.", (-15, 10))
    label(ax, xy(30.4148, 59.92499), "Рижская ул.", (-6, -16))
    finish(fig, ax, extent(path, 148), [Line2D([], [], color=AMBER, lw=3, label="Путь по улицам"),
           symbol(AMBER, "Библиотека"), symbol(INK, "Выход метро")], "access", OSM + " · районная ЦБС")


if __name__ == "__main__":
    main()
