"""Дистанционная оценка пешеходных подходов. Запуск в .venv-objectnat."""
import json
from pathlib import Path

import geopandas as gpd
import networkx as nx
from iduedu.graph.urban_graph import UrbanGraph
from objectnat import get_graph_isochrones
from pyproj import Transformer
from shapely.geometry import LineString, Point

PROC = Path(__file__).resolve().parents[1] / "data/processed"
CRS = 32636
PROJECT = Transformer.from_crs(4326, CRS, always_xy=True)
LOCAL = {"footway", "path", "steps", "pedestrian", "living_street", "residential",
         "service", "unclassified", "track"}
PUBLIC = {"yes", "designated", "permissive"}
DENIED = {"no", "private", "customers", "permit", "destination"}
GATES = {"gate", "lift_gate", "swing_gate", "fence", "wall", "turnstile", "block"}


def barred(tags):
    foot = tags.get("foot")
    if foot in PUBLIC:
        return False
    return (foot in DENIED or tags.get("access") in DENIED
            or tags.get("barrier") in GATES)


def walkable(tags):
    if barred(tags):
        return False
    if tags.get("foot") in PUBLIC or tags["highway"] in LOCAL:
        return True
    # Магистраль включается только при прямо обозначенном тротуаре.
    return any(tags.get(k) in {"yes", "both", "left", "right"}
               for k in ("sidewalk", "sidewalk:both", "sidewalk:left", "sidewalk:right"))


def build_network(osm):
    coords = {int(n): PROJECT.transform(*xy) for n, xy in osm["nodes"].items()}
    points = {int(n): tags for n, (_, tags) in osm["points"].items()}
    graph = nx.Graph()
    for way, ids, tags in osm["ways"]:
        if not walkable(tags):
            continue
        for a, b in zip(ids, ids[1:]):
            if a == b or barred(points.get(a, {})) or barred(points.get(b, {})):
                continue
            geometry = LineString([coords[a], coords[b]])
            if geometry.length <= 0:
                continue
            if graph.has_edge(a, b):
                # Общий отрезок может быть описан несколькими OSM ways.
                old = graph[a][b]
                if old["tags"].get("highway") == "footway" and tags.get("highway") != "footway":
                    continue
            graph.add_edge(a, b, way=way, tags=tags, length_meter=geometry.length,
                           geometry=geometry)
    return graph, coords, points


def closest(graph, coords, xy, max_m=15):
    mark = Point(PROJECT.transform(*xy))
    n = min(graph, key=lambda i: mark.distance(Point(coords[i])))
    distance = mark.distance(Point(coords[n]))
    if distance > max_m:
        raise ValueError(f"Нет связанного пешеходного узла до {max_m} м от {xy}: {distance:.1f} м")
    return n


def smoke_check():
    osm = {"nodes": {"1": [30.4, 59.92], "2": [30.401, 59.92], "3": [30.402, 59.92],
                     "4": [30.401, 59.92], "5": [30.402, 59.921]},
           "ways": [[1, [1, 2, 3], {"highway": "footway"}],
                    [2, [4, 5], {"highway": "footway"}]],
           "points": {"2": [[], {"highway": "crossing"}],
                      "3": [[], {"barrier": "gate", "access": "private"}]}}
    graph, _, _ = build_network(osm)
    assert graph.has_edge(1, 2) and not graph.has_edge(2, 3)
    assert not nx.has_path(graph, 2, 4)
    assert not walkable({"highway": "primary", "sidewalk": "separate"})
    assert walkable({"highway": "service", "access": "private", "foot": "yes"})


def main():
    smoke_check()
    osm = json.loads((PROC / "walk_osm.json").read_text(encoding="utf-8"))
    graph, coords, points = build_network(osm)
    marks = gpd.read_file(PROC / "pilot_places.geojson").set_index("key")
    # Координаты площадок привязаны к нанесенным пешеходным точкам, а не к центрам зданий.
    anchors = {key: closest(graph, coords, (p.x, p.y)) for key, p in marks.geometry.items()}
    routes = [("neva", "metro", "neva", False), ("okkervil_short", "quarter", "okkervil", False),
              ("okkervil", "quarter", "okkervil", True)]
    without_steps = nx.subgraph_view(graph, filter_edge=lambda a, b: graph[a][b]["tags"]["highway"] != "steps")
    rows = []
    for key, start, end, avoid_steps in routes:
        network = without_steps if avoid_steps else graph
        path = nx.shortest_path(network, anchors[start], anchors[end], weight="length_meter")
        crossing = sum(points.get(n, {}).get("highway") == "crossing"
                       or "crossing" in points.get(n, {}) for n in path)
        steps = sum(graph[a][b]["tags"]["highway"] == "steps" for a, b in zip(path, path[1:]))
        line = LineString([coords[n] for n in path])
        rows.append({"key": key, "from": start, "to": end, "length_m": round(line.length),
                     "crossings": crossing, "steps_segments": steps,
                     "first_node": path[0], "last_node": path[-1], "geometry": line})
    assert rows[0]["crossings"] > 0 and rows[1]["steps_segments"] > 0 and rows[2]["steps_segments"] == 0
    gpd.GeoDataFrame(rows, crs=CRS).to_crs(4326).to_file(
        PROC / "pilot_routes.geojson", driver="GeoJSON")

    library_path = nx.shortest_path(graph, anchors["metro"], anchors["library"], weight="length_meter")
    library_line = LineString([coords[n] for n in library_path])
    stairs = [graph[a][b]["geometry"] for a, b in zip(library_path, library_path[1:])
              if graph[a][b]["tags"]["highway"] == "steps"]
    assert stairs and library_line.is_valid
    library_features = [{"key": "path", "length_m": round(library_line.length), "geometry": library_line}]
    library_features.extend({"key": "stairs", "geometry": step} for step in stairs)
    gpd.GeoDataFrame(library_features, crs=CRS).to_crs(4326).to_file(
        PROC / "pilot_library.geojson", driver="GeoJSON")

    origins = {"metro": anchors["metro"], "library": anchors["library"]}
    # Сохраняем узловую связность OSM при преобразовании в UrbanGraph.
    component = set().union(*(nx.node_connected_component(graph, n) for n in origins.values()))
    subgraph = graph.subgraph(component)
    nodes = gpd.GeoDataFrame(
        [{"id": n, "x": coords[n][0], "y": coords[n][1], "geometry": Point(coords[n])}
         for n in subgraph], crs=CRS).set_index("id")
    edges = gpd.GeoDataFrame(
        [{"u": a, "v": b, "length_meter": d["length_meter"], "time_min": d["length_meter"] / (5000 / 60), "geometry": d["geometry"]}
         for a, b, d in subgraph.edges(data=True)], crs=CRS)
    urban = UrbanGraph(nodes, edges, is_multigraph=False, is_directed=False, crs=CRS, graph_type="walk")
    areas = []
    for name, node in origins.items():
        origin = gpd.GeoDataFrame(geometry=[nodes.loc[node, "geometry"]], crs=CRS)
        area = get_graph_isochrones(urban, gdf_origins=origin, weight_value_cutoff=400,
                                   weight_type="length_meter", geometry_type="ways",
                                   road_buffer_size=12)
        areas.append({"key": name, "distance_m": 400, "geometry": area.geometry.union_all()})
    assert all(a["geometry"].is_valid and not a["geometry"].is_empty for a in areas)
    gpd.GeoDataFrame(areas, crs=CRS).to_crs(4326).to_file(
        PROC / "pilot_access.geojson", driver="GeoJSON")
    print(f"{len(graph)} узлов, {graph.number_of_edges()} ребер; {osm['timestamp']}")
    for row in rows:
        print({k: v for k, v in row.items() if k != "geometry"})


if __name__ == "__main__":
    main()
