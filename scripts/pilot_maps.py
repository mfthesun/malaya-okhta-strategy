"""Карты защиты из сохраненных векторных данных на подложке Esri World Gray Canvas."""
import json
from pathlib import Path

import numpy as np

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Polygon as DrawingPolygon
from shapely.geometry import LineString, Point, Polygon, box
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


def finish(fig, ax, bounds, keys, file, credit=OSM, use_basemap=False):
    clip = maptools.atlas_finish(fig, ax, bounds, keys, credit, use_basemap=use_basemap)
    fig.canvas.draw()
    bounds = ax.get_window_extent()
    for text in ax.texts:
        if text.get_text().startswith("Подложка:"):
            continue
        label_bounds = text.get_window_extent(fig.canvas.get_renderer())
        assert (bounds.x0 + 8 <= label_bounds.x0 <= label_bounds.x1 <= bounds.x1 - 8
                and bounds.y0 + 8 <= label_bounds.y0 <= label_bounds.y1 <= bounds.y1 - 8), (file, text.get_text())
    maptools.save_map(fig, OUT / f"okhta_{file}.png", transparent=True, map_clip=clip)


def yard_axonometry(houses, paths, court, streets):
    """Два вида двора с одинаковой проекцией и геометрией."""
    c = houses.geometry.union_all().centroid

    def project(x, y, height=0):
        x, y = x - c.x, y - c.y
        return (0.86 * x - 0.50 * y, 0.24 * x + 0.41 * y + height)

    def local(x, y):
        return court.x + 0.94 * x + 0.34 * y, court.y - 0.34 * x + 0.94 * y

    extent_geometries = gpd.GeoSeries([*houses.geometry, *paths.geometry, *streets, court], crs=CRS)
    pad = Polygon([local(x, y) for x, y in [(-5.4, -6.3), (5.4, -6.3), (5.4, 6.3), (-5.4, 6.3)]])
    quiet = Polygon([local(x, y) for x, y in [(-5.4, -13), (5.4, -13), (5.4, -6.3), (-5.4, -6.3)]])
    walkway = paths.geometry.union_all()
    assert quiet.distance(houses.geometry.union_all()) > 14
    assert quiet.distance(walkway) > 0.6
    assert all(quiet.distance(road) > 14 for road in streets)
    assert pad.distance(houses.geometry.union_all()) > 15
    assert pad.distance(walkway) > 1
    assert all(pad.distance(road) > 15 for road in streets)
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
            def panel(x0, y0, x1, y1, color, height=0, edge="none"):
                corners = [project(*local(x, y), height) for x, y in
                           ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                ax.add_patch(DrawingPolygon(corners, facecolor=color, edgecolor=edge, lw=0.55, zorder=2))

            gate = Point(local(-5.4, -1))
            gate_link = [project(*pt.coords[0]) for pt in (nearest_points(walkway, gate)[0], gate)]
            ax.plot(*zip(*gate_link), color="#175a9f", lw=2.5, zorder=2)
            panel(-5.4, -13.0, 5.4, -6.3, "#b9c8ca", edge="#6d8a92")
            quiet_gate = Point(local(-5.4, -10))
            quiet_link = [project(*pt.coords[0]) for pt in (nearest_points(walkway, quiet_gate)[0], quiet_gate)]
            ax.plot(*zip(*quiet_link), color="#175a9f", lw=2.5, zorder=2)
            panel(-5.4, -6.3, 5.4, 6.3, "#d8aa73", edge="#a87b48")
            table = (-1.7, -10.4, 1.7, -8.8)
            panel(*table, "#bb895b", 0.76, "#775238")
            panel(-.55, -10.1, .55, -9.0, "#3c5671", 0.79, "#eef3f7")
            for xx in (-1.45, 1.45):
                ax.plot(*zip(*(project(*local(xx, -9.55), z) for z in (0, .76))),
                        color="#60442f", lw=1.55, zorder=3)
            for y in (-11.95, -7.85):
                panel(-1.75, y - .27, 1.75, y + .27, "#704d32", .48, "#5c412d")
                for x in (-1.7, 1.7):
                    ax.plot(*zip(*(project(*local(x, y), z) for z in (.1, .78))),
                            color="#415d76", lw=1.3, zorder=3)
                ax.plot(*zip(*(project(*local(x, y + .28), .88) for x in (-1.65, 1.65))),
                        color="#8c5d38", lw=1.75, zorder=3)
            for i in range(5):
                for x in ([-2.9] if i % 2 == 0 else [-3.9, -1.9]):
                    panel(x, -3.7 + 1.55 * i, x + 1.25, -2.45 + 1.55 * i, "none", 0.05, "#fff6e3")
            for radius in (0.6, 1.25, 1.85):
                pts = [project(*local(2.1 + radius * np.cos(a), 1.5 + radius * np.sin(a)))
                       for a in np.linspace(0, 2 * np.pi, 33)]
                ax.plot(*zip(*pts), color="#fff6e3", lw=0.75, zorder=3)
            for y in (-6.9, 6.3):
                panel(-5.3, y, 5.3, y + 0.95, "#6c9a75")
                panel(-2.7, y - 0.05, 2.4, y + 0.75, "#8c5d38", 0.72, "#5c412d")
                for x in (-2.1, 1.9):
                    legs = [project(*local(x, y + 0.3), z) for z in (0, 0.72)]
                    ax.plot(*zip(*legs), color="#5c412d", lw=1.1, zorder=3)
            for y in np.linspace(-5.7, 5.7, 8):
                ax.scatter(*project(*local(5.75, y), 0.5), s=25, facecolor="#65a073",
                           edgecolor="#3d6c49", lw=0.45, zorder=3)
        street_mid = streets[0].interpolate(0.5, normalized=True)
        ax.text(*project(street_mid.x, street_mid.y - 7), "Казанская ул.", size=10,
                color="#495a6b", ha="center", va="top", path_effects=maptools.HALO, zorder=10)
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


def bank_axonometry(name, center, water, roads, buildings, paths, points, furniture=(),
                    half=(124, 93), green_layer=None, labels=()):
    """Контуры участка и существующие пути в одной параллельной проекции."""
    west, south = center.x - half[0], center.y - half[1]
    east, north = center.x + half[0], center.y + half[1]
    site = box(west, south, east, north)

    def project(x, y, z=0):
        x, y = x - center.x, y - center.y
        return 0.93 * x - 0.37 * y, 0.24 * x + 0.46 * y + z

    def parts(geometry):
        return getattr(geometry, "geoms", (geometry,))

    def surface(geometry, face, edge="none", z=0, order=2):
        for poly in parts(geometry.intersection(site)):
            if poly.geom_type == "Polygon":
                vertices = [project(x, y, z) for x, y, *_ in poly.exterior.coords]
                ax.add_patch(DrawingPolygon(vertices, facecolor=face, edgecolor=edge, lw=0.7, zorder=order))

    def trace(geometry, color, width, order):
        for line in parts(geometry.intersection(site)):
            if line.geom_type == "LineString":
                coords = [project(x, y) for x, y, *_ in line.coords]
                ax.plot(*zip(*coords), color=color, lw=width, solid_capstyle="butt", zorder=order)

    fig, ax = plt.subplots(figsize=(12, 7), facecolor="#edf3fa")
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.03, top=0.97)
    ax.set_axis_off()
    ax.set_aspect("equal")
    surface(site, "#dce5e8", "#7891a6", z=-6, order=0)
    corners = [(west, north), (west, south), (east, south)]
    for first, second in zip(corners, corners[1:]):
        wall = [project(*first), project(*second), project(*second, -6), project(*first, -6)]
        ax.add_patch(DrawingPolygon(wall, facecolor="#c5d1db", edgecolor="#a3b2c0", lw=0.6, zorder=1))
    surface(site, "#e1e9da", "#a3b9b2")
    if green_layer is not None:
        park_geom = green_layer[green_layer.kind.isin(["park", "wood", "grass", "garden"])
                                & green_layer.intersects(site)].geometry.union_all()
        if not park_geom.is_empty:
            surface(park_geom, "#cfe0c4", "#a9c29e", order=2)
    surface(water, "#8fc0da", "#6d9db7", order=3)
    for geom in roads[roads.highway.isin(["primary", "secondary", "tertiary", "residential"])
                      & roads.intersects(site)].geometry:
        trace(geom, "#adb6c2", 4, 4)

    for geom in buildings[buildings.intersects(site)].geometry:
        clipped = geom.intersection(site)
        for poly in parts(clipped):
            if poly.geom_type != "Polygon":
                continue
            ring = list(orient(poly, sign=1.0).exterior.coords)
            for a, b in zip(ring, ring[1:]):
                if project(*a[:2])[0] < project(*b[:2])[0]:
                    ax.add_patch(DrawingPolygon([project(*a[:2]), project(*b[:2]),
                                 project(*b[:2], 6), project(*a[:2], 6)],
                                 facecolor="#afbdca", edgecolor="#8092a3", lw=0.55, zorder=5))
            surface(poly, "#f5f7f9", "#9aa9b7", z=6, order=6)
    for geom, color in paths:
        trace(geom, "white", 7, 7)
        trace(geom, color, 4, 8)
    if furniture:
        rest, sign = furniture
        def draw_part(vertices, color, width):
            ax.plot(*zip(*(project(*pt) for pt in vertices)), color=color, lw=width,
                    solid_capstyle="round", zorder=9)
        for (start, end, height, width) in ((-1.05, -0.05, 0.65, 4), (0.05, 1.05, 0.95, 2.8)):
            for y in (rest.y + start + 0.1, rest.y + end - 0.1):
                draw_part([(rest.x, y, 0), (rest.x, y, height)], "#506174", 1.4)
            draw_part([(rest.x, rest.y + start, height), (rest.x, rest.y + end, height)], "#a46c35", width)
        draw_part([(sign.x, sign.y, 0), (sign.x, sign.y, 2.0)], "#25496e", 1.4)
        vertices = [project(sign.x, sign.y + dy, z) for dy, z in
                    ((-1.0, 1.0), (1.0, 1.0), (1.0, 2.1), (-1.0, 2.1))]
        ax.add_patch(DrawingPolygon(vertices, facecolor="#386491", edgecolor="#1b3452", lw=0.7, zorder=10))
    for text, pt, color in labels:
        x, y = project(pt.x, pt.y)
        ax.text(x, y, text, ha="center", va="center", color=color, weight="bold",
                size=12, path_effects=maptools.HALO, zorder=11)
    for i, point in enumerate(points, start=1):
        assert site.covers(point), (name, point.wkt)
        x, y = project(point.x, point.y)
        ax.plot([x, x], [y, y + 14], color=INK, lw=1.5, zorder=9)
        ax.scatter(x, y + 14, s=290, facecolor=INK, edgecolor="white", lw=1.2, zorder=10)
        ax.text(x, y + 14, str(i), ha="center", va="center", color="white", weight="bold", size=13, zorder=11)
    gx, gy = zip(*(project(x, y) for x, y in site.exterior.coords))
    ax.set_xlim(min(gx) - 12, max(gx) + 12)
    ax.set_ylim(min(gy) - 22, max(gy) + 28)
    fig.savefig(OUT / f"{name}-axon.jpg", dpi=155)
    plt.close(fig)


def aerial(center, filename, half_width=103, half_height=72):
    """Геопривязанный исходный снимок для визуализации."""
    import contextily as ctx
    import xyzservices.providers as xyz

    fig, ax = plt.subplots(figsize=(8.5, 6))
    fig.subplots_adjust(left=0, bottom=0, right=1, top=1)
    ax.set_axis_off()
    ax.set_xlim(center.x - half_width, center.x + half_width)
    ax.set_ylim(center.y - half_height, center.y + half_height)
    ctx.add_basemap(ax, crs=f"EPSG:{CRS}", source=xyz.Esri.WorldImagery, zoom=19, attribution=False)
    fig.savefig(OUT / filename, dpi=150)
    plt.close(fig)


def river_context(center, approach, bank):
    """Привязка предложения на исходной аэрофотосъемке у стыка дорожек."""
    from PIL import Image, ImageDraw, ImageFont

    filename = "okkervil-context-source.jpg"
    half_width, half_height = 119, 84
    aerial(center, filename, half_width=half_width, half_height=half_height)
    with Image.open(OUT / filename) as original:
        image = original.convert("RGB")
    w, h = image.size
    drawing = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 29)

    def pixels(point):
        return w / 2 + (point.x - center.x) * w / (2 * half_width), h / 2 - (point.y - center.y) * h / (2 * half_height)

    for path, color in ((approach, "#246fbc"), (bank, "#39886e")):
        vertices = [pixels(Point(pair)) for pair in path.coords]
        drawing.line(vertices, fill="white", width=14, joint="curve")
        drawing.line(vertices, fill=color, width=9, joint="curve")
    x, y = pixels(center)
    drawing.ellipse((x - 14, y - 14, x + 14, y + 14), fill=INK, outline="white", width=3)
    drawing.line([(x, y), (x + 66, y - 44)], fill="white", width=3)
    drawing.text((x + 67, y - 45), "Стык дорожек", fill="white", font=font, stroke_width=2, stroke_fill=INK)
    image.save(OUT / "okkervil-context.jpg", quality=91, optimize=True)
    (OUT / filename).unlink()


def river_plan(center, approach, bank):
    """Проектная схема обновления покрытия строго по реальным трассам у Оккервиля."""
    from PIL import Image, ImageDraw, ImageFont

    filename = "okkervil-plan-source.jpg"
    half_width, half_height = 119, 84
    aerial(center, filename, half_width=half_width, half_height=half_height)
    with Image.open(OUT / filename) as original:
        image = original.convert("RGB")
    w, h = image.size
    drawing = ImageDraw.Draw(image)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 26)

    def pixels(point):
        return w / 2 + (point.x - center.x) * w / (2 * half_width), h / 2 - (point.y - center.y) * h / (2 * half_height)

    for path in (approach, bank):
        vertices = [pixels(Point(pair)) for pair in path.coords]
        drawing.line(vertices, fill="#8f8676", width=18, joint="curve")
        drawing.line(vertices, fill="#e5ddd0", width=12, joint="curve")
    x, y = pixels(center)
    drawing.ellipse((x - 16, y - 16, x + 16, y + 16), fill="#e5ddd0", outline="#246fbc", width=4)
    drawing.line([(x, y), (x + 56, y - 42)], fill="white", width=3)
    drawing.text((x + 58, y - 46), "Стык покрытий\nбез перепада",
                 fill="white", font=font, stroke_width=2, stroke_fill=INK)
    sign_base = pixels(bank.interpolate(0.32, normalized=True))
    sign_x, sign_y = sign_base[0] + 14, sign_base[1] - 14
    drawing.rounded_rectangle((sign_x - 8, sign_y - 8, sign_x + 8, sign_y + 8),
                              radius=2, fill="#1c4c7d", outline="white", width=2)
    drawing.line([(sign_x, sign_y), (sign_x + 48, sign_y - 44)], fill="white", width=3)
    drawing.text((sign_x + 50, sign_y - 54), "Низкий указатель\n(вне зоны сети 116)",
                 fill="white", font=font, stroke_width=2, stroke_fill=INK)
    mid_pt = pixels(bank.interpolate(0.14, normalized=True))
    drawing.line([mid_pt, (mid_pt[0] - 42, mid_pt[1] + 42)], fill="white", width=3)
    drawing.text((mid_pt[0] - 320, mid_pt[1] + 25), "Обновленное покрытие\nв существующей трассе",
                 fill="white", font=font, stroke_width=2, stroke_fill=INK)
    image.save(OUT / "okkervil-aerial-plan.jpg", quality=91, optimize=True)
    (OUT / filename).unlink()


def main():
    plt.rcParams["font.family"] = "DejaVu Sans"
    boundary = layer("boundary_versions").query("version == 'v2'")
    both = layer("boundary_versions").query("version == 'v3'")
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

    def named_center(ax, point, name, size=13):
        ax.text(point.x, point.y, name, ha="center", va="center", color=INK,
                weight="bold", fontsize=size, zorder=30, path_effects=maptools.HALO)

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
    ax.scatter(palace.x, palace.y, color=INK, edgecolors="white", s=45, zorder=25)
    label(ax, palace, "Дворцовая\nплощадь", (-9, 3), 12)
    named_center(ax, xy(30.410, 59.9307), "Малая Охта", 12)
    named_center(ax, xy(30.457, 59.969), "Красногвардейский\nрайон", 12)
    label(ax, xy(30.377, 59.953), "Нева", (0, 0), 12)
    # Резерв слева для подписи ориентира в центре Петербурга.
    xmin, ymin, xmax, ymax = extent(gpd.GeoSeries([palace, district.geometry.iloc[0]], crs=CRS), 650)
    finish(fig, ax, (xmin - 1550, ymin, xmax, ymax),
           [Patch(facecolor="#d2dce3", edgecolor="#617582", label="Административный район"),
            Patch(facecolor="#79aae1", edgecolor=BLUE, label="Муниципальный округ"),
            symbol(INK, "Дворцовая площадь")], "context", use_basemap=True)

    fig, ax = base()
    houses = layer("house_age")
    area = both.geometry.iloc[0]
    known = houses.centroid.within(area) & houses.isApartmentBuilding.eq(1) & houses.year.notna()
    years = houses[known].copy()
    years["period"] = pd.cut(years.year, [0, 1945, 1964, 1991, float("inf")], labels=[v for v, _ in AGES])
    assert len(years) == 510 and years["period"].notna().all()
    gray = "#aab2ba"
    for source in (buildings, houses[~known]):
        footprints = source[source.intersects(area)]
        footprints.plot(ax=ax, color=gray, edgecolor="#f4f6f8", linewidth=0.17, zorder=7)
    for name, color in AGES:
        years[years.period.eq(name)].plot(ax=ax, facecolor=color, edgecolor=color,
                                         linewidth=0.35, zorder=12)
    outline = "#1b3f68"
    both.boundary.plot(ax=ax, color=outline, lw=1.7, ls="--", zorder=18)
    boundary.boundary.plot(ax=ax, color=outline, lw=1.7, ls="--", zorder=18)
    named_center(ax, xy(30.412, 59.9342), "Малая Охта")
    named_center(ax, xy(30.430, 59.9532), "Большая Охта")
    name_water(ax, neva, (30.395, 59.933), "Нева", (-18, 16))
    name_water(ax, okhta, (30.4276, 59.9428), "Охта", (13, 19))
    name_water(ax, river, (30.4331, 59.9293), "Оккервиль", (18, 14))
    age_keys = [Patch(facecolor=color, label=name) for name, color in AGES]
    age_keys += [Patch(facecolor=gray, label="Прочие здания"),
                 Line2D([], [], color=outline, lw=2, ls="--", label="Границы округов")]
    finish(fig, ax, extent(both, 200), age_keys, "ages", OSM + " · © how-old-is-this.house, ODbL")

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
           [Line2D([], [], color=color, lw=3, label=name) for _, color, name in focus_paths]
           + [Line2D([], [], color=outline, lw=1.5, ls="--", label="Граница МО Малая Охта")],
           "modules")

    focus = extent(gpd.GeoSeries([quarter.iloc[0], places["library"], places["metro"], station], crs=CRS), 205)
    route = routes[routes.key.eq("okkervil")]
    for mode in ("pilots", "quarter", "routes"):
        fig, ax = base(True)
        quarter.plot(ax=ax, facecolor="#dce9d1", edgecolor="none", alpha=0.5, zorder=6)
        quarter.boundary.plot(ax=ax, color=GREEN, linewidth=1.9, zorder=11)
        waters(ax)
        named_center(ax, quarter.iloc[0].centroid, "Квартал 31")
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
            marked(ax, places["quarter"], "1  Выход из дворов", shift=(-20, 28))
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
            yard_links = gpd.clip(roads[roads.highway.isin(["service", "footway", "path"])], quarter)
            yard_links.plot(ax=ax, color="#6f8294", linewidth=0.9, zorder=8)
            bank_zone = river.buffer(45)
            bank_walks = gpd.clip(roads[roads.highway.isin(["footway", "path"])], bank_zone)
            bank_walks.plot(ax=ax, color="#1f6e50", linewidth=2.1, zorder=12)
            marked(ax, places["metro"], "Новочеркасская", INK, (6, 9))
            marked(ax, station, "Ладожская", INK, (-6, 11))
            keys += [Line2D([], [], color="#6f8294", lw=1.2, label="Дворовые проезды"),
                     Line2D([], [], color="#1f6e50", lw=2.1, label="Береговая дорожка"),
                     symbol(INK, "Станция метро")]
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
    label(ax, rest, "Тихая зона двора", (-18, -18), 12, GREEN)
    for id_, number, shift in ((1248, "12", (8, 1)), (451, "10", (6, -3)), (1890, "8", (-15, 8))):
        label(ax, addressed.loc[id_].geometry.representative_point(), f"дом {number}", shift, 12)
    aerial(xy(30.4262, 59.92604), "kazanskaya-aerial.jpg")
    yard_axonometry(addressed, yard_path, rest, [substring(edges[5], max(0, edges[5].project(rest) - 85),
                    min(edges[5].length, edges[5].project(rest) + 85))])
    label(ax, nearest_points(edges[5], xy(30.42635, 59.92549))[0], "Казанская улица", (13, -15), 12, GREEN)
    finish(fig, ax, extent(gpd.GeoSeries([*addressed.geometry, *yard_path.geometry], crs=CRS), 43),
           [Patch(facecolor="#bcc6c8", edgecolor="#52666e", label="Жилые дома"),
            Line2D([], [], color=BLUE, lw=3, ls="--", label="Предлагаемый проход"),
            symbol(GREEN, "Предлагаемая тихая зона")], "yard", OSM + " · © how-old-is-this.house, ODbL")

    fig, ax = base(True)
    # Юго-западный берег Оккервиля (сторона Квартала 31 и ЗНОП № 7084)
    bank_path = by_id[1444137225]
    approach_link = by_id[1444137224]
    service_path = by_id[602043465]
    junction = nearest_points(bank_path, approach_link)[0]
    assert junction.distance(bank_path) < 1.0
    conn_pt = nearest_points(service_path, approach_link)[0]
    conn_pos = service_path.project(conn_pt)
    service_seg = substring(service_path, max(0, conn_pos - 70), min(service_path.length, conn_pos + 70))
    approach = linemerge([service_seg, approach_link])
    road_axis = street(438398868, 438398865)
    _, on_road = nearest_points(junction, road_axis)
    road_at = road_axis.project(on_road)
    road_detail = substring(road_axis, max(0, road_at - 65), min(road_axis.length, road_at + 55))
    along = bank_path.project(junction)
    shore_walk = substring(bank_path, max(0, along - 90), min(bank_path.length, along + 90))
    river_context(junction, approach_link, shore_walk)
    river_plan(junction, approach_link, shore_walk)
    bank_axonometry("okkervil", junction, river.buffer(7), roads, buildings,
                    [(approach, BLUE), (shore_walk, GREEN)],
                    [approach_link.interpolate(0.45, normalized=True), shore_walk.interpolate(0.32, normalized=True)],
                    half=(110, 82), green_layer=green,
                    labels=[("Оккервиль", Point(junction.x + 28, junction.y + 18), "#316782"),
                            ("Квартал 31", Point(junction.x - 45, junction.y - 25), "#4f5e6e")])
    road_color = "#655a6f"
    for geom, color in ((road_detail, road_color), (shore_walk, GREEN), (approach, BLUE)):
        trace = gpd.GeoSeries([geom], crs=CRS)
        trace.plot(ax=ax, color="white", lw=9, zorder=13)
        trace.plot(ax=ax, color=color, lw=5.1, zorder=14)
    ax.scatter(junction.x, junction.y, s=153, facecolor=INK, edgecolors="white", linewidth=1.6, zorder=29)
    label(ax, junction, "Стык дорожек", (20, -18), 15, INK)
    label(ax, approach_link.interpolate(0.5, normalized=True), "Подход от квартала", (-16, -18), 13, BLUE)
    label(ax, on_road, "Гранитная улица", (-15, -14), 14, road_color)
    label(ax, shore_walk.interpolate(0.18, normalized=True), "Дорожка вдоль берега", (-12, 22), 13, GREEN)
    name_water(ax, river, gpd.GeoSeries([junction], crs=CRS).to_crs(4326).iloc[0].coords[0],
               "Оккервиль", (18, 18))
    finish(fig, ax, extent(gpd.GeoSeries([approach, shore_walk, road_detail], crs=CRS), 63),
           [Line2D([], [], color=road_color, lw=4, label="Гранитная улица"),
            Line2D([], [], color=BLUE, lw=4, label="Подход от квартала"),
            Line2D([], [], color=GREEN, lw=4, label="Дорожка вдоль берега"),
            symbol(INK, "Стык дорожек")], "shore", OSM + " · СПб ГБУ «Мостотрест»")

    fig, ax = base(True)
    neva_route = routes.loc[routes.key.eq("neva"), "geometry"].iloc[0]
    promenade = substring(neva_route, neva_route.length - 1200, neva_route.length)
    view = promenade.interpolate(promenade.length)
    second = promenade.interpolate(promenade.length - 37)
    # Точки типовых предметов привязаны к краям покрытия на аэрофотосъемке.
    rest_edge = Point(view.x + 0.6, view.y)
    guide = Point(second.x + 2.4, second.y)
    assert not neva.covers(rest_edge) and not neva.covers(guide)
    bank_axonometry("neva", view, neva, roads, buildings, [(promenade, BLUE)], [rest_edge, guide],
                    furniture=(rest_edge, guide), half=(72, 54), green_layer=green,
                    labels=[("Нева", Point(view.x - 36, view.y - 10), "#316782"),
                            ("Малоохтинская наб.", Point(view.x + 44, view.y - 12), "#4f5e6e")])
    aerial(view, "neva-aerial.jpg", half_width=85, half_height=60)
    center = Point(view.x - 64, view.y - 21)
    aerial(center, "neva-context-source.jpg", half_width=255, half_height=180)
    from PIL import Image, ImageDraw, ImageFont

    with Image.open(OUT / "neva-aerial.jpg") as original:
        photo = original.convert("RGB")
    w, h = photo.size
    scale = w / 170
    marks = ImageDraw.Draw(photo)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    for i, point in enumerate((rest_edge, guide), start=1):
        x, y = w / 2 + (point.x - view.x) * scale, h / 2 - (point.y - view.y) * scale
        if i == 1:
            marks.line([(x - 1, y - 15), (x + 5, y + 15)], fill="#673f22", width=11)
            marks.line([(x - 1, y - 15), (x + 5, y + 15)], fill="#ddb078", width=7)
        else:
            marks.rounded_rectangle((x - 9, y - 9, x + 9, y + 9), radius=2,
                                    fill="#1c4c7d", outline="white", width=2)
        tip = (x - 78, y - 47)
        marks.line([(x, y), tip], fill="white", width=4)
        marks.ellipse((x - 2, y - 2, x + 2, y + 2), fill="white")
        marks.ellipse((tip[0] - 24, tip[1] - 24, tip[0] + 24, tip[1] + 24), fill=INK, outline="white", width=3)
        marks.text(tip, str(i), fill="white", font=font, anchor="mm")
    photo.save(OUT / "neva-aerial-annotated.jpg", quality=91, optimize=True)
    with Image.open(OUT / "neva-context-source.jpg") as original:
        photo = original.convert("RGB")
    w, h = photo.size
    marks = ImageDraw.Draw(photo)
    def across(point):
        return w / 2 + (point.x - center.x) * w / 510, h / 2 - (point.y - center.y) * h / 360
    # Пространственная выноска на реальном снимке. Геометрию снимка не меняем.
    photo_trace = [across(Point(xy)) for xy in substring(promenade, promenade.length - 196, promenade.length).coords]
    marks.line(photo_trace, fill="white", width=11)
    marks.line(photo_trace, fill="#1967ae", width=7)
    for i, point in enumerate((rest_edge, guide), start=1):
        x, y = across(point)
        tip = (x - 83, y + (37 if i == 2 else -34))
        marks.line([(x, y), tip], fill="white", width=4)
        marks.ellipse((tip[0] - 25, tip[1] - 25, tip[0] + 25, tip[1] + 25), fill=INK, outline="white", width=3)
        marks.text(tip, str(i), fill="white", font=font, anchor="mm")
    marks.text(across(Point(view.x - 125, view.y - 35)), "Нева", fill="white", font=font,
               stroke_width=2, stroke_fill=INK)
    photo.save(OUT / "neva-context.jpg", quality=91, optimize=True)
    (OUT / "neva-context-source.jpg").unlink()
    trace = gpd.GeoSeries([promenade], crs=CRS)
    trace.plot(ax=ax, color="white", lw=8, zorder=15)
    trace.plot(ax=ax, color=BLUE, lw=4.3, zorder=16)
    for distance, name, shift in (
        (10, "1  Вход на маршрут", (10, -17)),
        (320, "2  Поворот к Неве", (-12, -10)),
        (1200, "3  Вид на Неву", (-10, 15)),
    ):
        marked(ax, promenade.interpolate(distance), name, shift=shift)
    name_water(ax, neva, (30.3935, 59.9278), "Нева", (0, 0))
    for street_name, approx, shift in (
        ("Таллинская улица", (30.4112, 59.9230), (14, 14)),
        ("мост Александра Невского", (30.3964, 59.9282), (-4, -26)),
    ):
        lines = roads[roads.name.eq(street_name)]
        near = nearest_points(lines.geometry.union_all(), xy(*approx))[0]
        label(ax, near, street_name[:1].upper() + street_name[1:], shift, 11.5, "#536474")
    finish(fig, ax, extent(trace, 120), [Line2D([], [], color=BLUE, lw=4, label="Путь по существующим тротуарам"),
           symbol(INK, "Точки навигации и остановки")], "neva", OSM + " · СПб ГБУ «Мостотрест»")

    fig, ax = base(True)
    path = library[library.key.eq("path")]
    path.plot(ax=ax, color="white", linewidth=6, zorder=13)
    path.plot(ax=ax, color=AMBER, linewidth=3.5, zorder=14)
    marked(ax, places["metro"], "Выход «Новочеркасской»", INK, (5, 10))
    marked(ax, places["library"], "«Малоохтинская»", AMBER, (18, 10))
    for street_name, approx, shift in (
        ("Новочеркасский проспект", (30.41515, 59.92725), (-17, 15)),
        ("Таллинская улица", (30.41468, 59.92496), (-14, -22)),
    ):
        lines = roads[roads.name.eq(street_name)]
        anchor = nearest_points(lines.geometry.union_all(), xy(*approx))[0]
        lines.plot(ax=ax, color="#79899a", linewidth=2, zorder=6)
        label(ax, anchor, street_name, shift, 12, "#536474")
    finish(fig, ax, extent(path, 205), [Line2D([], [], color=AMBER, lw=3, label="Путь по улицам"),
           symbol(AMBER, "Библиотека"), symbol(INK, "Выход метро")], "access", OSM + " · районная ЦБС")


if __name__ == "__main__":
    main()
