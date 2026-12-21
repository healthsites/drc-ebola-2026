# Comparison outputs

Produced by [`scripts/compare_grid3_osm.py`](../../scripts/compare_grid3_osm.py) on 21 December 2026. The method and findings are in [`docs/grid3-osm-comparison-2026-12.md`](../../docs/grid3-osm-comparison-2026-12.md).

| File | Contents |
|---|---|
| `grid3_osm_facilities_matched.csv` | Every GRID3 and OpenStreetMap record (42,733 rows) with its health zone, whether it counts as a health facility, and its match in the other source with distance and name similarity |
| `grid3_osm_zones.csv` | All 519 health zones: records, facilities and matches on each side, whether the zone has confirmed cases, and the dashboard's own facility counts |
| `grid3_osm_summary.csv` | Totals for DRC, the zones with confirmed cases, Ituri and Nord-Kivu |

## Columns in the facility table

| Column | Meaning |
|---|---|
| `source` | GRID3, or OpenStreetMap (healthsites.io) |
| `id` | GRID3 `grid3id`, or OpenStreetMap `node/<id>` or `way/<id>` |
| `counts_as_facility` | False for GRID3 community care sites and zone offices, and for OpenStreetMap pharmacies, traditional practitioners, laboratories, dentists and optometrists |
| `match_type` | `same name within 2 km`, `similar name within 500 m` or `no match` |
| `matched_id`, `matched_name` | The matched record in the other source |
| `source_year_or_last_edit` | GRID3: year of the source data. OpenStreetMap: date of the last edit |
| `zone_has_confirmed_cases` | The record's health zone has at least one confirmed case in the dashboard build of 21 December 2026 |

Matches are estimates from names and locations, not field checks.

## Licence and credits

These files combine data from two sources:

- **OpenStreetMap via healthsites.io:** © OpenStreetMap contributors, ODbL 1.0.
- **GRID3:** CIESIN, Columbia University; Ministère de la Santé Publique, Hygiène et Prévention, DRC; GRID3. CC BY 4.0.

Because they contain OpenStreetMap data, the combined tables are shared under the [Open Database Licence (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/), with credit to both sources as above.
