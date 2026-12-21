"""Compare GRID3 health facilities with the healthsites.io OpenStreetMap export for DRC, by health zone.

Inputs (download into data/raw/, which git ignores):
  - GRID3 COD Health Facilities v9.0            grid3_cod_health_facilities_v9_0.gpkg
  - GRID3 COD Health Zones v9.0                 grid3_cod_health_zones_v9_0.gpkg
  - GRID3 COD Ituri geospatial data layers      grid3_cod_it_geospatial_data_layers.gpkg
  - GRID3 COD Nord-Kivu geospatial data layers  grid3_cod_nk_geospatial_data_layers.gpkg
  - healthsites.io DRC export (HDX)             democratic-republic-of-the-congo_hxl.geojson
  - INRB-UMIE BDBV2026 dashboard zones          fetched from GitHub, or a local copy with --dashboard

Outputs (data/outputs/):
  - grid3_osm_facilities_matched.csv   every GRID3 and OpenStreetMap record with zone and match status
  - grid3_osm_zones.csv                519 health zones with counts and matches
  - grid3_osm_summary.csv              DRC, zones with confirmed cases, Ituri and Nord-Kivu

Usage:
  pip install -r requirements.txt
  python3 scripts/compare_grid3_osm.py
"""
import argparse
import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import requests
from rapidfuzz import fuzz

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "outputs"
DASHBOARD_URL = "https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/build/drc_health_zones.geojson"
METRIC_CRS = "ESRI:102023"  # Africa Equidistant Conic, for distances in metres

# What does not count as a health facility on each side
G3_ADMIN = {"Bureau Central de la Zone de Santé"}
G3_COMMUNITY = {"Site Soin Communautaire"}
OSM_NON_FACILITY_AMENITY = {"pharmacy", "dentist", "school", "laboratory"}
OSM_NON_FACILITY_HEALTHCARE = {"pharmacy", "laboratory", "optometrist", "blood_donation", "dentist"}

# Matching thresholds
NAME_SAME = 85        # names essentially the same
NAME_CLOSE = 75       # names close
CONTAINS = 85         # one name contains the other (token set ratio)
FAR_M = 2000          # maximum distance for the same name
NEAR_M = 500          # maximum distance for a similar name

TYPE_WORDS = [
    "centre de sante de reference", "centre hospitalier", "centre medical", "centre de sante integre",
    "centre de sante", "hopital general de reference", "hopital general", "hopital", "poste de sante",
    "dispensaire", "polyclinique", "polyclinque", "clinique", "maternite", "site soin communautaire",
    "site de soins communautaires", "health centre", "health center", "hospital", "clinic", "medical", "centre",
]
ABBR = {"hgr", "csr", "cs", "ps", "cm", "ch", "csi", "cmr", "ssc", "ds", "pos", "csdr"}
STOP = {"de", "du", "la", "le", "les", "des", "d", "l", "et", "a", "en", "of", "the"}


def norm_full(s):
    if s is None or (isinstance(s, float) and np.isnan(s)):
        return ""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    s = re.sub(r"\bste\b", "sainte", s)
    s = re.sub(r"\bst\b", "saint", s)
    return re.sub(r"\s+", " ", s).strip()


def core_name(s):
    s = norm_full(s)
    for w in TYPE_WORDS:
        s = re.sub(r"\b" + w + r"\b", " ", s)
    return " ".join(t for t in s.split() if t not in ABBR and t not in STOP)


def load_grid3(args):
    keep = ["province", "zonesante", "zs_uid", "airesante", "localite", "essnom1", "essnom2", "esstype",
            "categorie", "date", "source_acronym", "precision", "origine", "grid3id", "geometry"]
    nat = gpd.read_file(args.grid3)
    nat["release"] = "v9.0 national (data to Feb 2026)"
    parts = [nat[~nat["province"].isin(["Ituri", "Nord-Kivu"])]]
    for path, layer, label in [(args.ituri, "grid3_cod_it_health_facilities", "Ituri layers (data to Aug 2026)"),
                               (args.nordkivu, "GRID3_COD_NK_health_facilities", "Nord-Kivu layers (data to Aug 2026)")]:
        d = gpd.read_file(path, layer=layer).rename(columns={"precision_": "precision"})
        d["release"] = label
        parts.append(d)
    g3 = pd.concat([p[keep + ["release"]] for p in parts], ignore_index=True)
    g3 = gpd.GeoDataFrame(g3, geometry="geometry", crs="EPSG:4326")
    g3["esstype"] = g3["esstype"].replace({"Bureau central": "Bureau Central de la Zone de Santé",
                                           "Centre de santé": "Centre de Santé"})
    g3["comparable"] = ~g3["esstype"].isin(G3_ADMIN | G3_COMMUNITY)
    return g3


def load_osm(args, zones):
    hs = gpd.read_file(args.osm).rename(columns={
        "#loc+amenity": "amenity", "#meta+healthcare": "healthcare", "#loc +name": "name"})
    hs["amenity"] = hs["amenity"].fillna("").str.strip()
    hs["healthcare"] = hs["healthcare"].fillna("").str.strip()
    hs["ts"] = pd.to_datetime(hs["changeset_timestamp"], errors="coerce", utc=True)
    hs["geometry"] = hs.geometry.representative_point()  # building outlines become an interior point
    hs["traditional"] = (hs["healthcare"] == "alternative") | hs["name"].fillna("").str.contains(
        r"tradi\s*-?\s*prat|tradipra|tradi\b", case=False, regex=True)
    hs["comparable"] = ~(hs["amenity"].isin(OSM_NON_FACILITY_AMENITY)
                         | ((hs["amenity"] == "") & hs["healthcare"].isin(OSM_NON_FACILITY_HEALTHCARE))
                         | hs["traditional"])
    z = zones[["zs_uid", "province", "zonesante", "geometry"]].rename(
        columns={"province": "province_hz", "zonesante": "zone_hz"})
    hs = gpd.sjoin(hs, z, how="left", predicate="within").drop(columns="index_right")
    return hs[~hs.index.duplicated(keep="first")]


def match(g3, hs):
    gm, hm = g3.to_crs(METRIC_CRS), hs.to_crs(METRIC_CRS)
    gm["gi"], hm["hi"] = gm.index, hm.index
    buf = hm.loc[hs["comparable"], ["hi", "geometry"]].copy()
    buf["geometry"] = buf.buffer(FAR_M)
    pool = gm[~gm["esstype"].isin(G3_ADMIN)]
    pairs = gpd.sjoin(buf, pool[["gi", "geometry"]], how="inner", predicate="intersects")[["hi", "gi"]]
    hx, hy = hm.geometry.x.to_dict(), hm.geometry.y.to_dict()
    gx, gy = gm.geometry.x.to_dict(), gm.geometry.y.to_dict()
    pairs["dist_m"] = np.hypot(pairs["hi"].map(hx) - pairs["gi"].map(gx), pairs["hi"].map(hy) - pairs["gi"].map(gy))

    hc, gc = hs["name"].map(core_name).to_dict(), g3["essnom1"].fillna(g3["essnom2"]).map(core_name).to_dict()
    hf, gf = hs["name"].map(norm_full).to_dict(), g3["essnom1"].fillna(g3["essnom2"]).map(norm_full).to_dict()

    def sims(h, g):
        a, b = hc[h], gc[g]
        if len(a) < 3 or len(b) < 3:
            a, b = hf[h], gf[g]
        return fuzz.ratio(a, b), fuzz.token_set_ratio(a, b)

    s = [sims(h, g) for h, g in zip(pairs["hi"], pairs["gi"])]
    pairs["name_ratio"] = [x[0] for x in s]
    pairs["name_tset"] = [x[1] for x in s]
    pairs["tier"] = np.select(
        [(pairs["name_ratio"] >= NAME_SAME) & (pairs["dist_m"] <= FAR_M),
         (pairs["dist_m"] <= NEAR_M) & ((pairs["name_tset"] >= CONTAINS) | (pairs["name_ratio"] >= NAME_CLOSE))],
        [1, 2], default=0)
    cand = pairs[pairs["tier"] > 0].sort_values(["tier", "name_ratio", "dist_m"], ascending=[True, False, True])

    used_h, used_g, chosen = set(), set(), []
    for r in cand.itertuples(index=False):  # one-to-one, best pair first
        if r.hi in used_h or r.gi in used_g:
            continue
        used_h.add(r.hi); used_g.add(r.gi); chosen.append(r)
    m = pd.DataFrame(chosen, columns=cand.columns)
    m["match_type"] = m["tier"].map({1: "same name within 2 km", 2: "similar name within 500 m"})
    return m


def load_dashboard(src):
    if str(src).startswith("http"):
        r = requests.get(src, timeout=120)
        r.raise_for_status()
        g = r.json()
    else:
        g = json.loads(Path(src).read_text(encoding="utf-8"))
    rows = []
    for f in g["features"]:
        p = f["properties"]
        ins = (p.get("insp_sitrep") or {}).get("cumulative_confirmed_cases", {})
        rows.append({
            "zs_uid": p["zscode"],
            "has_confirmed_cases": pd.to_numeric(ins.get("cumulative_confirmed_cases"), errors="coerce") > 0,
            "dashboard_grid3_count": ((p.get("grid3_healthsites") or {}).get("healthsite_count") or {}).get("healthsite_count"),
            "dashboard_healthsites_count": ((p.get("healthsites_io") or {}).get("healthsite_count") or {}).get("healthsite_count"),
        })
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grid3", default=RAW / "grid3_cod_health_facilities_v9_0.gpkg")
    ap.add_argument("--zones", default=RAW / "grid3_cod_health_zones_v9_0.gpkg")
    ap.add_argument("--ituri", default=RAW / "grid3_cod_it_geospatial_data_layers.gpkg")
    ap.add_argument("--nordkivu", default=RAW / "grid3_cod_nk_geospatial_data_layers.gpkg")
    ap.add_argument("--osm", default=RAW / "democratic-republic-of-the-congo_hxl.geojson")
    ap.add_argument("--dashboard", default=DASHBOARD_URL, help="URL or local path of the dashboard zones GeoJSON")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    zones = gpd.read_file(args.zones)[["province", "zonesante", "zs_uid", "geometry"]]
    g3 = load_grid3(args)
    hs = load_osm(args, zones)
    m = match(g3, hs)

    g3["match_index"] = g3.index.map(dict(zip(m["gi"], m["hi"])))
    hs["match_index"] = hs.index.map(dict(zip(m["hi"], m["gi"])))
    for df, key in [(g3, "gi"), (hs, "hi")]:
        mi = m.set_index(key)
        df["match_type"] = df.index.map(mi["match_type"]).fillna("no match")
        df["match_distance_m"] = df.index.map(mi["dist_m"]).round(0)
        df["match_name_similarity"] = df.index.map(mi["name_ratio"])
        df["matched"] = df["match_type"] != "no match"

    dash = load_dashboard(args.dashboard)
    affected = set(dash.loc[dash["has_confirmed_cases"], "zs_uid"])

    # facility table
    osm_id = hs["osm_type"] + "/" + hs["osm_id"].astype(str)
    g_out = pd.DataFrame({
        "source": "GRID3", "id": g3["grid3id"], "name": g3["essnom1"].fillna(g3["essnom2"]), "type": g3["esstype"],
        "province": g3["province"], "health_zone": g3["zonesante"], "zs_uid": g3["zs_uid"],
        "source_year_or_last_edit": g3["date"].astype("Int64").astype(str), "grid3_release": g3["release"],
        "counts_as_facility": g3["comparable"], "match_type": g3["match_type"],
        "match_distance_m": g3["match_distance_m"], "match_name_similarity": g3["match_name_similarity"],
        "matched_id": g3["match_index"].map(lambda i: osm_id.get(i, "") if pd.notna(i) else ""),
        "matched_name": g3["match_index"].map(lambda i: hs.at[i, "name"] if pd.notna(i) else ""),
        "lon": g3.geometry.x.round(6), "lat": g3.geometry.y.round(6)})
    h_out = pd.DataFrame({
        "source": "OpenStreetMap (healthsites.io)", "id": osm_id, "name": hs["name"],
        "type": np.where(hs["amenity"] != "", hs["amenity"], "healthcare=" + hs["healthcare"]),
        "province": hs["province_hz"], "health_zone": hs["zone_hz"], "zs_uid": hs["zs_uid"],
        "source_year_or_last_edit": hs["ts"].dt.strftime("%Y-%m-%d"), "grid3_release": "",
        "counts_as_facility": hs["comparable"], "match_type": hs["match_type"],
        "match_distance_m": hs["match_distance_m"], "match_name_similarity": hs["match_name_similarity"],
        "matched_id": hs["match_index"].map(lambda i: g3.at[i, "grid3id"] if pd.notna(i) else ""),
        "matched_name": hs["match_index"].map(lambda i: g3.at[i, "essnom1"] if pd.notna(i) else ""),
        "lon": hs.geometry.x.round(6), "lat": hs.geometry.y.round(6)})
    fac = pd.concat([g_out, h_out], ignore_index=True)
    fac["zone_has_confirmed_cases"] = fac["zs_uid"].isin(affected)
    fac.to_csv(out / "grid3_osm_facilities_matched.csv", index=False)

    # zone table
    def counts(df, prefix):
        c = df["comparable"]
        return df.assign(cm=c & df["matched"]).groupby("zs_uid").agg(**{
            f"{prefix}_records": ("comparable", "size"), f"{prefix}_facilities": ("comparable", "sum"),
            f"{prefix}_facilities_matched": ("cm", "sum")})

    z = zones.drop(columns="geometry").set_index("zs_uid").join(counts(g3, "grid3")).join(counts(hs, "osm")).fillna(0)
    num = [c for c in z.columns if c not in ("province", "zonesante")]
    z[num] = z[num].astype(int)
    z["grid3_facilities_without_osm_match"] = z["grid3_facilities"] - z["grid3_facilities_matched"]
    z["osm_facilities_without_grid3_match"] = z["osm_facilities"] - z["osm_facilities_matched"]
    z["pct_grid3_matched"] = np.where(z["grid3_facilities"] > 0,
                                      (100 * z["grid3_facilities_matched"] / z["grid3_facilities"]).round(1), np.nan)
    z = z.join(dash.set_index("zs_uid"))
    z.reset_index().rename(columns={"zonesante": "health_zone"}).to_csv(out / "grid3_osm_zones.csv", index=False)

    # summary
    def block(gdf, hdf, label):
        gc, hc = gdf[gdf["comparable"]], hdf[hdf["comparable"]]
        return {"scope": label, "grid3_records": len(gdf), "grid3_facilities": len(gc),
                "grid3_community_care_sites": int(gdf["esstype"].isin(G3_COMMUNITY).sum()),
                "grid3_zone_offices": int(gdf["esstype"].isin(G3_ADMIN).sum()),
                "osm_records": len(hdf), "osm_facilities": len(hc),
                "osm_traditional_practitioners": int(hdf["traditional"].sum()),
                "osm_pharmacies": int((hdf["amenity"] == "pharmacy").sum()),
                "grid3_facilities_matched": int(gc["matched"].sum()),
                "pct_grid3_facilities_matched": round(100 * gc["matched"].mean(), 1),
                "osm_facilities_matched": int(hc["matched"].sum()),
                "pct_osm_facilities_matched": round(100 * hc["matched"].mean(), 1),
                "osm_facilities_without_grid3_match": int((~hc["matched"]).sum())}

    summ = pd.DataFrame([
        block(g3, hs, "DRC"),
        block(g3[g3["zs_uid"].isin(affected)], hs[hs["zs_uid"].isin(affected)],
              f"{len(affected)} zones with confirmed cases"),
        block(g3[g3["province"] == "Ituri"], hs[hs["province_hz"] == "Ituri"], "Ituri"),
        block(g3[g3["province"] == "Nord-Kivu"], hs[hs["province_hz"] == "Nord-Kivu"], "Nord-Kivu")])
    summ.to_csv(out / "grid3_osm_summary.csv", index=False)
    print(f"{len(m)} one-to-one matches: {m['match_type'].value_counts().to_dict()}")
    print(summ.set_index("scope").T.to_string())


if __name__ == "__main__":
    main()
