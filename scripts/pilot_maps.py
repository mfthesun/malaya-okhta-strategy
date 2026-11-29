"""Карты защиты из сохраненных векторных данных на подложке Esri World Gray Canvas."""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon as DrawingPolygon
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, nearest_points, substring
from shapely.geometry.polygon import orient

import maptools

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data/processed"
OUT = ROOT / "presentations/assets"
CRS = 32636
INK, BLUE, GREEN, AMBER = "#162740", "#125ab8", "#2c7552", "#a3542c"
WATER = "#a9cfdf"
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


def label(ax, geom, name, shift=(6, 7), size=13, leader=None):
    ax.annotate(name, (geom.x, geom.y), xytext=shift, textcoords="offset points", color=INK,
                fontsize=size, weight="bold", zorder=30, path_effects=maptools.HALO,
                arrowprops=dict(arrowstyle="-", color=leader, lw=1.25) if leader else None,
                ha="right" if shift[0] < 0 else "left")


def marked(ax, geom, name, color=INK, shift=(5, 8)):
    ax.scatter(geom.x, geom.y, color=color, edgecolors="white", s=42, zorder=25)
    label(ax, geom, name, shift)


def finish(fig, ax, bounds, keys, file, credit=OSM, use_basemap=True):
    maptools.atlas_finish(fig, ax, bounds, keys, credit, use_basemap=use_basemap)
    maptools.save_map(fig, OUT / f"okhta_{file}.png", transparent=True)


def yard_axonometry(houses, paths, bench, streets):
    """Два вида двора с одинаковой проекцией и геометрией."""
    c = houses.geometry.union_all().centroid

    def project(x, y, height=0):
        x, y = x - c.x, y - c.y
        return (0.86 * x - 0.50 * y, 0.24 * x + 0.41 * y + height)

    extent_geometries = gpd.GeoSeries([*houses.geometry, *paths.geometry, *streets, bench], crs=CRS)
    west, south, east, north = extent(extent_geometries, 15)
    ground = [project(x, y) for x, y in ((west, south), (east, south), (east, north), (west, north))]
    gx, gy = zip(*ground)
    roof_height = float(houses.r_floors.max()) * 3
    fig = plt.figure(figsize=(14.6, 5.05), facecolor="#f4f8fd")
    for pos, proposal in enumerate([False, True]):
        ax = fig.add_axes((0.01 + 0.50 * pos, 0.014, 0.48, 0.97))
        ax.set_axis_off()
        ax.set_aspect("equal")
        ax.add_patch(DrawingPolygon(ground, facecolor="#edf1f4", edgecolor="#c7d3de", lw=0.7))
        for street in streets:
            vertices = [project(x, y) for x, y, *_ in street.coords]
            ax.plot(*zip(*vertices), color="#a5b0bc", lw=12, solid_capstyle="butt")
        for path in paths.geometry:
            vertices = [project(x, y) for x, y, *_ in path.coords]
            ax.plot(*zip(*vertices), color="#175a9f" if proposal else "#8394a4",
                    lw=3.3 if proposal else 1.7, solid_capstyle="round")
        if proposal:
            x, y = project(bench.x, bench.y)
            ax.scatter(x, y, s=330, facecolor="#bee1ca", edgecolors="#36724f", lw=1.2)
            ax.plot([x - 4.1, x + 4.1], [y, y + 1.5], color="#276347", lw=4)
        labels = {1890: "8", 451: "10", 1248: "12"}
        order = sorted(houses.index, key=lambda i: project(houses.loc[i].geometry.centroid.x,
                        houses.loc[i].geometry.centroid.y)[1], reverse=True)
        for addr in order:
            row = houses.loc[addr]
            # Этажность из базы задает масштаб объемов, высота этажа принята 3 м.
            height = float(row.r_floors) * 3
            for poly in row.geometry.geoms:
                points = list(orient(poly, sign=1.0).exterior.coords)
                for a, b in zip(points, points[1:]):
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    if 0.86 * dx - 0.50 * dy <= 0:
                        continue
                    shade = "#b2c3d2" if dx >= 0 else "#d5e0eb"
                    wall = [project(*a[:2]), project(*b[:2]), project(*b[:2], height), project(*a[:2], height)]
                    ax.add_patch(DrawingPolygon(wall, facecolor=shade, edgecolor="#506579", lw=0.55))
                roof = [project(x, y, height) for x, y, *_ in points]
                ax.add_patch(DrawingPolygon(roof, facecolor="#f6f8fb", edgecolor="#506579", lw=0.8))
            center = row.geometry.representative_point()
            ax.text(*project(center.x, center.y, height + 4), labels[addr], fontweight="bold",
                    size=13, color="#163452", ha="center", path_effects=maptools.HALO)
        ax.set_xlim(min(gx) - 8, max(gx) + 8)
        ax.set_ylim(min(gy) - 9, max(gy) + roof_height + 6)
    fig.savefig(OUT / "kazanskaya-concept.jpg", dpi=156)
    plt.close(fig)


def yard_aerial(center):
    """Геопривязанный исходный снимок двора для фотомонтажа."""
    import contextily as ctx
    import xyzservices.providers as xyz

    fig, ax = plt.subplots(figsize=(8.5, 6))
    fig.subplots_adjust(left=0, bottom=0, right=1, top=1)
    ax.set_axis_off()
    ax.set_xlim(center.x - 103, center.x + 103)
    ax.set_ylim(center.y - 72, center.y + 72)
    ctx.add_basemap(ax, crs=f"EPSG:{CRS}", source=xyz.Esri.WorldImagery, zoom=19, attribution=False)
    fig.savefig(OUT / "kazanskaya-aerial.jpg", dpi=150)
    plt.close(fig)


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    boundary = layer("boundary_versions").query("version == 'v2'")
    district = gpd.read_file(ROOT / "data/raw/krasnogvardeysky_osm.geojson").to_crs(CRS)
    roads, green, water, buildings = [layer(n) for n in ("roads", "green", "water", "building")]
    routes, library = [layer("pilot_" + n) for n in ("routes", "library")]
    places = layer("pilot_places").set_index("key").geometry
    station = layer("stations").query("name == 'Ладожская'").geometry.iloc[0]
    osm = json.loads((PROC / "walk_osm.json").read_text())
    rivers = gpd.GeoSeries([LineString(xy) for xy in osm["rivers"]], crs=4326).to_crs(CRS)
    def xy(lon, lat):
        return gpd.GeoSeries([Point(lon, lat)], crs=4326).to_crs(CRS).iloc[0]

    river = rivers.loc[2]
    okhta = rivers.loc[[0, 1]].union_all()
    neva = water[water.name.eq("Нева")].geometry.union_all()

    def name_water(ax, geom, approx, name, shift):
        p = nearest_points(geom, xy(*approx))[0]
        label(ax, p, name, shift, 13, "#316782")
    by_id = roads.set_index("osm_id").geometry

    def street(*ids):
        return linemerge(by_id.loc[list(ids)].to_list())

    # Стороны учебного контура идут по геометрии улиц и русла. Две части
    # Гранитной соединены существующим проездом, а не прямой между вершинами.
    sides = [
        street(1191682112, 1191682111, 143881926, 143881923), river,
        street(438398868, 438398865), by_id[52709073], by_id[205129681],
        by_id[4460304], street(251071489, 521939990, 1240208885),
    ]
    joints = []
    for first, second in zip(sides, sides[1:] + sides[:1]):
        a, b = nearest_points(first, second)
        assert a.distance(b) < 0.01, (a.wkt, b.wkt)
        joints.append(a)
    edges = [substring(side, side.project(joints[i - 1]), side.project(joints[i]))
             for i, side in enumerate(sides)]
    quarter = gpd.GeoSeries([Polygon([pt for edge in edges for pt in edge.coords])], crs=CRS)
    assert quarter.is_valid.all() and quarter.iloc[0].covers(places["quarter"])

    def waters(ax):
        water.plot(ax=ax, color=WATER, zorder=4)
        rivers.plot(ax=ax, color=WATER, linewidth=4.2, zorder=4)

    def base(detail=False):
        fig, ax = maptools.map_figure(full=True)
        boundary.plot(ax=ax, facecolor="none", edgecolor="#5c6d7a", linewidth=1, zorder=1)
        green[green.kind.isin(["park", "wood", "grass", "garden"])].plot(
            ax=ax, color="#cddcc6", edgecolor="none", zorder=2)
        waters(ax)
        if detail:
            buildings.plot(ax=ax, color="#ced2d3", edgecolor="none", zorder=3)
        roads[roads.highway.isin(["primary", "secondary", "tertiary", "residential"])].plot(
            ax=ax, color="#9ba5a7", linewidth=0.64, zorder=5)
        return fig, ax

    palace = xy(30.3158, 59.9398)
    fig, ax = maptools.map_figure(full=True)
    district.plot(ax=ax, color="#d2dce3", alpha=0.64, edgecolor="#617582", linewidth=1.2, zorder=2)
    boundary.plot(ax=ax, color="#79aae1", edgecolor=BLUE, linewidth=1.4, zorder=3)
    marked(ax, palace, "Дворцовая площадь", shift=(4, -30))
    label(ax, boundary.geometry.iloc[0].representative_point(), "Малая Охта", (-6, -16), 12)
    label(ax, district.geometry.iloc[0].representative_point(), "Красногвардейский\nрайон", (5, 4), 12)
    name_water(ax, neva, (30.3719, 59.9479), "Нева", (-13, 15))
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
        years[years.period.eq(name)].plot(ax=ax, facecolor=color, edgecolor=color,
                                         linewidth=0.35, zorder=12)
    outline = "#1b3f68"
    boundary.boundary.plot(ax=ax, color=outline, lw=2.4, ls="--", zorder=18)
    name_water(ax, neva, (30.395, 59.933), "Нева", (-18, 16))
    name_water(ax, okhta, (30.4276, 59.9428), "Охта", (13, 19))
    name_water(ax, river, (30.4331, 59.9293), "Оккервиль", (18, 14))
    age_keys = [Patch(facecolor=color, label=name) for name, color in AGES]
    age_keys += [Patch(facecolor="#ced2d3", label="Прочие здания"),
                 Line2D([], [], color=outline, lw=2, ls="--", label="Граница МО")]
    finish(fig, ax, outer, age_keys, "ages", OSM + " · © how-old-is-this.house, ODbL")

    fig, ax = base()
    focus_paths = [
        (roads[roads.name.eq("Малоохтинская набережная")], "#204e82", "Вдоль Невы"),
        (routes[routes.key.eq("neva")], "#825146", "От метро к Неве"),
        (routes[routes.key.eq("okkervil")], GREEN, "От жилья к Оккервилю"),
        (roads[roads.name.isin(["Заневский проспект", "Заневский мост"])],
         "#59477e", "К «Ладожской»"),
    ]
    axes = boundary.geometry.iloc[0].buffer(105)
    for (lines, color, _), mask in zip(focus_paths, [axes, axes, axes, axes.intersection(
            gpd.GeoSeries([Polygon([(30.425, 59.925), (30.448, 59.925), (30.448, 59.943),
                                    (30.425, 59.943)])], crs=4326).to_crs(CRS).iloc[0])]):
        line = gpd.clip(lines, mask)
        if not line.empty:
            line.plot(ax=ax, color="white", lw=5.5, zorder=13)
            line.plot(ax=ax, color=color, lw=3.4, zorder=14)
    boundary.boundary.plot(ax=ax, color=outline, lw=1.2, ls="--", zorder=12)
    marked(ax, places["metro"], "Новочеркасская", shift=(-8, -18))
    marked(ax, station, "Ладожская", shift=(-8, 14))
    name_water(ax, neva, (30.395, 59.9371), "Нева", (-19, 15))
    name_water(ax, okhta, (30.4271, 59.942), "Охта", (14, 17))
    name_water(ax, river, (30.4331, 59.9293), "Оккервиль", (17, 11))
    finish(fig, ax, extent(gpd.GeoSeries([boundary.geometry.iloc[0], station], crs=CRS), 240),
           [Line2D([], [], color=color, lw=3, label=name) for _, color, name in focus_paths],
           "modules")

    focus = extent(gpd.GeoSeries([quarter.iloc[0], places["library"], places["metro"], station], crs=CRS), 205)
    route = routes[routes.key.eq("okkervil")]
    for mode in ("pilots", "quarter", "routes"):
        fig, ax = base(True)
        quarter.plot(ax=ax, facecolor="#dce9d1", edgecolor="none", alpha=0.5, zorder=6)
        quarter.boundary.plot(ax=ax, color=GREEN, linewidth=1.9, zorder=11)
        waters(ax)
        label(ax, quarter.iloc[0].representative_point(), "Квартал 31", (-16, 8), 13)
        for position, approx, name, shift in (
            (0, (30.4242, 59.93125), "Заневский проспект", (-14, 20)),
            (6, (30.4212, 59.9270), "проспект Шаумяна", (-15, 3)),
            (5, (30.4256, 59.92545), "Казанская улица", (-6, -20)),
            (4, (30.4310, 59.9263), "Гранитная улица", (20, -20)),
        ):
            p = nearest_points(edges[position], xy(*approx))[0]
            label(ax, p, name, shift, 12, GREEN)
        name_water(ax, edges[1], (30.42912, 59.9307), "Оккервиль", (18, 15))
        keys = [Patch(facecolor="#d8e7c7", edgecolor=GREEN, label="Квартал 31")]
        if mode == "routes":
            route.plot(ax=ax, color="white", linewidth=6, zorder=13)
            route.plot(ax=ax, color=BLUE, linewidth=3.2, zorder=14)
            marked(ax, places["quarter"], "1  Выход из дворов", shift=(7, 24))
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
            marked(ax, places["metro"], "Новочеркасская", INK, (6, 9))
            marked(ax, station, "Ладожская", INK, (-6, 11))
            keys += [symbol(INK, "Станция метро")]
            bounds = focus
        finish(fig, ax, bounds, keys, mode, OSM + " · СПб ГБУ «Ленсвет»")

    fig, ax = base(True)
    addressed = houses.set_index("hoith_id").loc[[1248, 451, 1890]]
    addressed.plot(ax=ax, color="#bcc6c8", edgecolor="#52666e", lw=1.25, zorder=15)
    yard_path = roads[roads.osm_id.isin([454070608, 310507609, 1140129714])]
    assert len(yard_path) == 3 and yard_path.geometry.intersection(
        addressed.geometry.union_all()).length.max() < 3
    yard_path.plot(ax=ax, color=BLUE, ls="--", lw=3.2, zorder=20)
    rest = xy(30.42629, 59.92608)
    ax.scatter(rest.x, rest.y, s=145, facecolor=GREEN, edgecolor="white", zorder=21)
    label(ax, rest, "Тихая зона двора", (8, 9), 12)
    for id_, number, shift in ((1248, "12", (8, 1)), (451, "10", (6, -3)), (1890, "8", (-15, 8))):
        label(ax, addressed.loc[id_].geometry.representative_point(), f"дом {number}", shift, 12)
    yard_aerial(xy(30.4262, 59.92604))
    yard_axonometry(addressed, yard_path, rest, [substring(edges[5], max(0, edges[5].project(rest) - 85),
                    min(edges[5].length, edges[5].project(rest) + 85))])
    label(ax, nearest_points(edges[5], xy(30.42635, 59.92549))[0], "Казанская улица", (13, -15), 12, GREEN)
    finish(fig, ax, extent(gpd.GeoSeries([*addressed.geometry, *yard_path.geometry], crs=CRS), 43),
           [Patch(facecolor="#bcc6c8", edgecolor="#52666e", label="Жилые дома"),
            Line2D([], [], color=BLUE, lw=3, ls="--", label="Предлагаемый проход"),
            symbol(GREEN, "Предлагаемая тихая зона")], "yard", OSM + " · © how-old-is-this.house, ODbL")

    fig, ax = base(True)
    bank_path = by_id[1316335681]
    full_route = route.geometry.iloc[0]
    vertices = [Point(xy) for xy in full_route.coords]
    last_before = next(i for i in reversed(range(len(vertices))) if vertices[i].distance(bank_path) > 0.3)
    junction = vertices[last_before + 1]
    assert junction.distance(bank_path) < 0.05 and full_route.project(junction) < full_route.length
    at = full_route.project(junction)
    road_axis = street(438398868, 438398865)
    leg = substring(full_route, max(0, at - 215), at)
    connection, on_road = nearest_points(leg, by_id[438398865])
    start = full_route.project(connection)
    assert connection.distance(on_road) < 9 and 110 < at - start < 200
    approach = substring(full_route, max(0, start - 11), at)
    road_at = road_axis.project(on_road)
    road_detail = substring(road_axis, max(0, road_at - 54), min(road_axis.length, road_at + 46))
    along = bank_path.project(junction)
    shore_walk = substring(bank_path, max(0, along - 73), min(bank_path.length, along + 53))
    road_color = "#655a6f"
    for geom, color in ((road_detail, road_color), (shore_walk, GREEN), (approach, BLUE)):
        trace = gpd.GeoSeries([geom], crs=CRS)
        trace.plot(ax=ax, color="white", lw=9, zorder=13)
        trace.plot(ax=ax, color=color, lw=5.1, zorder=14)
    ax.scatter(junction.x, junction.y, s=153, facecolor=INK, edgecolors="white", linewidth=1.6, zorder=29)
    label(ax, junction, "Стык дорожек", (22, 15), 15, INK)
    label(ax, approach.interpolate(0.52, normalized=True), "Подход от улицы", (18, -9), 13, BLUE)
    label(ax, on_road, "Гранитная улица", (-15, -14), 14, road_color)
    label(ax, shore_walk.interpolate(0.12, normalized=True), "Дорожка вдоль берега", (-8, 20), 13, GREEN)
    name_water(ax, river, gpd.GeoSeries([junction], crs=CRS).to_crs(4326).iloc[0].coords[0],
               "Оккервиль", (-18, -21))
    finish(fig, ax, extent(gpd.GeoSeries([approach, shore_walk, road_detail], crs=CRS), 63),
           [Line2D([], [], color=road_color, lw=4, label="Гранитная улица"),
            Line2D([], [], color=BLUE, lw=4, label="Подход от улицы"),
            Line2D([], [], color=GREEN, lw=4, label="Дорожка вдоль берега"),
            symbol(INK, "Стык дорожек")], "shore", OSM + " · СПб ГБУ «Мостотрест»", use_basemap=False)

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
