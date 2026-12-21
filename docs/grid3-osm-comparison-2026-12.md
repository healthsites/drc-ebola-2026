# GRID3 and OpenStreetMap health facility data in DRC: comparison by health zone

**Date:** 21 December 2026
**Status:** working analysis, open for review. Matches are estimates from names and locations, not field checks. Comments and corrections are welcome through [issues](https://github.com/healthsites/drc-ebola-2026/issues) or a pull request.
**Script:** [`scripts/compare_grid3_osm.py`](../scripts/compare_grid3_osm.py)
**Outputs:** [`data/outputs/`](../data/outputs/)

---

## 1. Summary

- **OpenStreetMap is not a substitute for GRID3.** Only 5.1% of GRID3's health facilities (1,746 of 34,252) have a match in the healthsites.io export. In the 69 health zones with confirmed Ebola cases the figure is 7.6% (317 of 4,181).
- **OpenStreetMap holds facilities GRID3 does not appear to list.** 1,138 of the 2,887 OpenStreetMap health facilities (39%) have no GRID3 match, nearly half of them in Kinshasa (552). Most are private doctors, clinics and hospitals. The export also holds 523 pharmacies, which GRID3 does not cover. These are candidates to check, not confirmed gaps in GRID3.
- **In the outbreak zones, the open layer is thin.** 21 of the 69 zones with confirmed cases have no OpenStreetMap health facility. Only 2 have an OpenStreetMap match for at least half of their GRID3 facilities.
- **The epidemic dashboard's facility inputs date from May 2026.** The INRB-UMIE build of 21 December 2026 uses GRID3 v8.0 and the healthsites.io point extract of 20 May 2026. It counts points only, so 93 facilities in the affected zones that are mapped as building outlines are not counted.
- **Neither source holds Ebola service information.** GRID3 carries immunisation and cold chain fields and DHIS2 identifiers. The OpenStreetMap records carry almost no service or status attributes: 22 have an emergency tag and none has an operational status.

**What this means.** The two sources do different jobs. GRID3 is the wider, Ministry-linked list. OpenStreetMap adds private facilities and pharmacies, and is a layer that responders can update and anyone can reuse under the ODbL. Linking the two through shared identifiers, and adding service and status information, is the work the [data pipeline](pipeline.md) (planned) is designed for.

---

## 2. Data used

| Source | File | Records | Period |
|---|---|---|---|
| GRID3 COD Health Facilities v9.0 | grid3_cod_health_facilities_v9_0.gpkg | 38,957 | Data to 28 Feb 2026 |
| GRID3 COD Ituri geospatial data layers | grid3_cod_it_geospatial_data_layers.gpkg (facilities layer) | 2,281 | Data to 31 Aug 2026 |
| GRID3 COD Nord-Kivu geospatial data layers | grid3_cod_nk_geospatial_data_layers.gpkg (facilities layer) | 2,156 | Data to 31 Aug 2026 |
| GRID3 COD Health Zones v9.0 | grid3_cod_health_zones_v9_0.gpkg | 519 zones | Data to 28 Feb 2026 |
| healthsites.io DRC export (OpenStreetMap) | democratic-republic-of-the-congo_hxl.geojson | 3,738 (2,848 points, 890 building outlines) | Last edits to 29 Sep 2026 |
| INRB-UMIE BDBV2026 dashboard data | build/drc_health_zones.geojson, build of 21 Dec 2026 | 519 zones | Confirmed cases to 18 Dec 2026 |

The Ituri and Nord-Kivu layers replace those provinces in the national file. They add 10 facilities in Ituri (2,271 to 2,281) and 28 in Nord-Kivu (2,128 to 2,156). The combined GRID3 set holds 38,995 records.

The dashboard's zone codes match GRID3's v9.0 zone codes for all 519 zones, so the two join without name matching.

Downloads:

- GRID3 DRC geodata on HDX: <https://data.humdata.org/organization/grid3?groups=cod&organization=grid3&vocab_Topics=geodata>
- healthsites.io DRC data on HDX: <https://data.humdata.org/dataset/democratic-republic-of-the-congo-healthsites>
- INRB-UMIE dashboard data: <https://github.com/INRB-UMIE/BDBV2026-Data>

---

## 3. Method

1. **What counts as a health facility.**
   - GRID3: all records except 4,439 community care sites (sites de soins communautaires) and 304 health zone offices (bureaux centraux). That leaves 34,252.
   - OpenStreetMap: all records except 523 pharmacies, 282 traditional practitioners (tagged healthcare=alternative or named tradipraticien) and 46 laboratories, dentists, optometrists and one school. That leaves 2,887.
2. **Zones.** Each OpenStreetMap record is placed in a GRID3 v9.0 health zone by location (building outlines by an interior point). GRID3 records carry their own zone code.
3. **Matching.** Names are cleaned of accents and facility type words (CS, PS, HGR, centre de santé, clinique and similar), then compared. A pair counts as a match if:
   - the names are essentially the same (similarity of 85 or more) and the facilities are within 2 km; or
   - the facilities are within 500 m and one name contains the other or the names are close (similarity of 75 or more).

   Each facility is matched at most once, best pair first. This gives 1,749 pairs: 1,377 with the same name within 2 km and 372 with a similar name within 500 m.
4. **Zones with confirmed cases.** Zones with at least one confirmed case in the INSP situation report data compiled in the dashboard build: 69 zones. Case counts are not reproduced here; see the [dashboard](https://inrb-umie.github.io/BDBV2026-Epidemic_Dashboard/).

---

## 4. Results

### National, outbreak zones and the two main provinces

| | DRC | 69 zones with confirmed cases | Ituri | Nord-Kivu |
|---|---|---|---|---|
| GRID3 records | 38,995 | 4,863 | 2,281 | 2,156 |
| GRID3 health facilities | 34,252 | 4,181 | 1,666 | 2,118 |
| GRID3 community care sites | 4,439 | 639 | 578 | 23 |
| OpenStreetMap records | 3,738 | 729 | 284 | 705 |
| OpenStreetMap health facilities | 2,887 | 530 | 278 | 374 |
| OpenStreetMap traditional practitioners | 282 | 118 | 0 | 253 |
| OpenStreetMap pharmacies | 523 | 44 | 4 | 42 |
| GRID3 facilities with an OpenStreetMap match | 1,746 (5.1%) | 317 (7.6%) | 151 (9.1%) | 273 (12.9%) |
| OpenStreetMap facilities with a GRID3 match | 1,749 (60.6%) | 320 (60.4%) | 154 (55.4%) | 273 (73.0%) |
| OpenStreetMap facilities with no GRID3 match | 1,138 | 210 | 124 | 101 |

### Provinces with the most OpenStreetMap facilities

| Province | GRID3 facilities | OpenStreetMap facilities | GRID3 with a match | OpenStreetMap with no match |
|---|---|---|---|---|
| Kinshasa | 5,020 | 1,353 | 801 (16.0%) | 552 |
| Nord-Kivu | 2,118 | 374 | 273 (12.9%) | 101 |
| Ituri | 1,666 | 278 | 151 (9.1%) | 124 |
| Sud-Kivu | 1,180 | 233 | 144 (12.2%) | 89 |
| Haut-Katanga | 2,760 | 109 | 55 (2.0%) | 54 |
| Equateur | 370 | 92 | 44 (11.9%) | 48 |

In 21 of the 26 provinces, fewer than 5% of GRID3 facilities have an OpenStreetMap match. All 519 zones are in [`data/outputs/grid3_osm_zones.csv`](../data/outputs/grid3_osm_zones.csv).

### Twenty of the most affected zones

The 20 zones with the most confirmed cases in the dashboard build, listed by province.

| Health zone | Province | GRID3 facilities | OpenStreetMap facilities | GRID3 with a match | OpenStreetMap with no match | Dashboard count (May) |
|---|---|---|---|---|---|---|
| Wamba | Haut-Uele | 68 | 0 | 0 | 0 | 0 |
| Bambu | Ituri | 29 | 22 | 11 (38%) | 10 | 12 |
| Bunia | Ituri | 176 | 42 | 23 (13%) | 21 | 57 |
| Komanda | Ituri | 106 | 2 | 2 (2%) | 0 | 3 |
| Lita | Ituri | 29 | 1 | 1 (3%) | 0 | 1 |
| Mambasa | Ituri | 51 | 9 | 4 (8%) | 5 | 4 |
| Mandima | Ituri | 110 | 27 | 13 (12%) | 15 | 23 |
| Mangala | Ituri | 29 | 0 | 0 | 0 | 0 |
| Mongbwalu | Ituri | 73 | 5 | 4 (5%) | 1 | 2 |
| Nia Nia | Ituri | 100 | 1 | 1 (1%) | 0 | 1 |
| Nizi | Ituri | 38 | 5 | 3 (8%) | 2 | 4 |
| Rwampara | Ituri | 58 | 20 | 9 (16%) | 9 | 0 |
| Beni | Nord-Kivu | 236 | 26 | 9 (4%) | 17 | 81 |
| Butembo | Nord-Kivu | 132 | 8 | 6 (5%) | 2 | 41 |
| Kalunguta | Nord-Kivu | 108 | 3 | 2 (2%) | 1 | 55 |
| Katwa | Nord-Kivu | 223 | 26 | 16 (7%) | 10 | 120 |
| Mabalako | Nord-Kivu | 116 | 3 | 2 (2%) | 1 | 23 |
| Musienene | Nord-Kivu | 81 | 43 | 37 (46%) | 6 | 39 |
| Mutwanga | Nord-Kivu | 102 | 4 | 4 (4%) | 0 | 18 |
| Oicha | Nord-Kivu | 57 | 7 | 4 (7%) | 3 | 16 |

The dashboard count is the dashboard's own figure from the 20 May extract. It includes traditional practitioners, which this analysis excludes, and leaves out building outlines. The rest of the difference reflects edits to OpenStreetMap between May and September.

---

## 5. What the dashboard uses today

- **GRID3 v8.0**, retrieved 20 May 2026, not v9.0 or the August provincial layers.
- **The healthsites.io point extract of 20 May 2026.** Building outlines are not read, so 93 health facilities in the affected zones (747 nationally) are missing from its counts.
- **Its filter keeps traditional practitioners.** In Nord-Kivu they are about a third of OpenStreetMap health records (253 of 705 in the September export).

A refresh with the September export, building outlines included, would add facilities in 10 affected zones that currently show none (Rwampara among them). It would lower the count in 19 others, mostly in Nord-Kivu.

---

## 6. What each source carries

| Attribute | GRID3 v9.0 (38,957 records) | OpenStreetMap (3,738 records) |
|---|---|---|
| Ownership or operator type | 25,565 | 169 |
| Fixed vaccination site | 38,957 (13,314 yes) | none |
| Fridge / fridge working | 24,147 / 5,661 | none |
| DHIS2 identifier | 19,435 | none |
| Phone | none | 116 |
| Staff / beds | none | 27 / 25 |
| Emergency services | none | 22 |
| Water source / electricity | none | 19 / 1 |
| Operational status | none | 0 |

**Recency is not directly comparable.** GRID3's date field is the year of the source data: in the affected zones, mostly 2018 to 2025, with 19 records from 2026. OpenStreetMap's is the last edit: 154 of the 729 records in the affected zones were last edited in 2026.

---

## 7. Open questions

These are tracked as [issues](https://github.com/healthsites/drc-ebola-2026/issues).

1. **Match quality.** How many of the automatic matches and non-matches hold up when checked by hand, starting with Kinshasa and the affected zones?
2. **Shared identifiers.** Can OpenStreetMap records carry GRID3 and DHIS2 identifiers, so the two sources stay linked as each is updated?
3. **Service and status information.** Which fields do responders need (operational status, Ebola services), and who can supply them?
4. **Dashboard inputs.** Would the INRB-UMIE team like a refreshed facility layer, building outlines included?
5. **Partner facility lists.** Which organisations can share their lists under the ODbL, and on what terms?

Any import of GRID3 or partner records into OpenStreetMap needs written permission from the data owner and the 14-day OpenStreetMap Import Review. See the [pipeline](pipeline.md).

---

## 8. Limits

- Matching is automatic. Common names in Kinshasa (Saint Luc, La Foi) can pair different facilities up to 2 km apart, and spelling differences beyond the thresholds are missed. Samples checked by eye looked right in most cases, but no match was checked in the field.
- Traditional practitioners in OpenStreetMap were identified by tag and by name, so a few may be misclassified.
- 4 GRID3 records carry zone codes not in the boundary layer, and 3 OpenStreetMap records fall outside every zone polygon.
- Health areas were not used. The Ituri and Nord-Kivu packages include them if a finer breakdown is needed.

---

## References

Mbulayi O, Akilimali P, Judge C, et al. (2026). Real-time epidemic intelligence in a public health emergency: the 2026 Bundibugyo virus outbreak. Lancet Infectious Diseases. doi:10.1016/S1473-3099(26)00330-0

## Data credits

- GRID3 COD health facilities, health zones and provincial layers: Center for Integrated Earth System Information (CIESIN), Columbia University; Ministère de la Santé Publique, Hygiène et Prévention, DRC; GRID3. CC BY 4.0 (as stated for v8.0; confirm for v9.0 on HDX).
- Health facilities from OpenStreetMap via healthsites.io: © OpenStreetMap contributors, ODbL 1.0.
- Confirmed cases by health zone: INSP situation reports, as compiled by INRB-UMIE in the BDBV2026 dashboard data.
