"""Выделить сеть из среза OSM с исходными узлами и атрибутами прохода."""
import json

import osmium

from extract_okhta import RAW, PROC, HIGHWAY

BOUNDS = (30.386, 59.909, 30.457, 59.958)
WALK_TAGS = ("highway", "access", "foot", "sidewalk", "sidewalk:both", "sidewalk:left",
             "sidewalk:right", "footway", "surface", "incline", "wheelchair", "layer",
             "bridge", "tunnel", "name", "railway")
POINT_TAGS = ("highway", "crossing", "crossing:signals", "barrier", "access", "foot",
              "railway", "entrance", "wheelchair", "kerb", "name")
RAIL = {"rail", "light_rail", "tram"}


def inside(x, y):
    west, south, east, north = BOUNDS
    return west <= x <= east and south <= y <= north


def keep(tags, keys):
    return {k: tags[k] for k in keys if k in tags}


def main():
    source = RAW / "okhta-2026-11-29.osm"
    if not source.is_file():
        raise FileNotFoundError(source)
    nodes, ways, points, rail, rivers = {}, [], {}, [], []
    for obj in osmium.FileProcessor(str(source)).with_locations(storage="flex_mem"):
        if obj.is_node():
            if not inside(obj.location.lon, obj.location.lat):
                continue
            tags = keep(obj.tags, POINT_TAGS)
            if tags and (tags.keys() & {"barrier", "crossing", "railway", "entrance", "kerb"}
                         or tags.get("highway") == "crossing"):
                points[obj.id] = [(obj.location.lon, obj.location.lat), tags]
        elif obj.is_way():
            tags = keep(obj.tags, WALK_TAGS)
            is_rail = tags.get("railway") in RAIL
            is_river = obj.tags.get("waterway") == "river" and tags.get("name") in {"Охта", "Оккервиль"}
            if tags.get("highway") not in HIGHWAY and not is_rail and not is_river:
                continue
            if any(not n.location.valid() for n in obj.nodes):
                continue
            ns = [(n.ref, n.lon, n.lat) for n in obj.nodes]
            if len(ns) < 2 or not any(inside(x, y) for _, x, y in ns):
                continue
            if is_river:
                rivers.append([(x, y) for _, x, y in ns])
            if is_rail:
                if tags["railway"] != "tram":
                    rail.append([(x, y) for _, x, y in ns])
            if tags.get("highway") in HIGHWAY:
                ways.append([obj.id, [n for n, _, _ in ns], tags])
                nodes.update((n, (x, y)) for n, x, y in ns)
    header = osmium.io.Reader(str(source))
    timestamp = header.header().get("osmosis_replication_timestamp") or "2026-11-29"
    header.close()
    path = PROC / "walk_osm.json"
    path.write_text(json.dumps({"timestamp": timestamp, "nodes": nodes, "ways": ways,
                                "points": points, "rail": rail, "rivers": rivers},
                               ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"OSM {timestamp}: {len(ways)} путей, {len(points)} точек с атрибутами")


if __name__ == "__main__":
    main()
