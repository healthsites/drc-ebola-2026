# healthsites.io DRC Ebola 2026: health facility data

Working repository for open health facility data in the 2026 Bundibugyo virus (Ebola) response in the Democratic Republic of the Congo.

healthsites.io data from OpenStreetMap is one of two facility sources, alongside GRID3, in the INRB-UMIE BDBV2026 epidemic intelligence dashboard (Mbulayi et al., 2026). This repository holds the design of the DRC health facility data pipeline (planned, not yet operating), a comparison of GRID3 and OpenStreetMap facility data by health zone, and the scripts behind both.

**En français.** Ce dépôt rassemble le travail sur les données ouvertes des établissements de santé pour la riposte à la maladie à virus Bundibugyo (Ebola) en RDC en 2026. Les données healthsites.io, issues d'OpenStreetMap, sont l'une des deux sources d'établissements de santé, avec GRID3, du tableau de bord épidémiologique BDBV2026 de l'INRB-UMIE. Vous y trouverez la conception du pipeline d'import des données (prévu, pas encore opérationnel), la comparaison entre GRID3 et OpenStreetMap par zone de santé, et les scripts. Les questions, corrections et contributions en français sont les bienvenues dans les [issues](https://github.com/healthsites/drc-ebola-2026/issues).

---

## What is here

| Path | Contents |
|---|---|
| [`docs/pipeline.md`](docs/pipeline.md) | DRC health facility data pipeline: import methods, decision gates and priority epics (planned) |
| [`docs/grid3-osm-comparison-2026-12.md`](docs/grid3-osm-comparison-2026-12.md) | GRID3 and OpenStreetMap facility data compared by health zone, December 2026 |
| [`scripts/compare_grid3_osm.py`](scripts/compare_grid3_osm.py) | Runs the comparison |
| [`scripts/healthsites_ituri_export.py`](scripts/healthsites_ituri_export.py) | Exports Ituri facilities from the healthsites.io v3 API as GeoJSON |
| [`scripts/package_ituri_data.py`](scripts/package_ituri_data.py) | Zips the Ituri GeoJSON with a licence file for distribution |
| [`data/ituri/`](data/ituri/) | Ituri facility export of 1 June 2026 |
| [`data/outputs/`](data/outputs/) | Comparison outputs: facility matches, zone table and summary |
| [`data/raw/`](data/raw/) | Where to put downloaded input files (not committed) |

## Links

- BDBV2026 epidemic intelligence dashboard: <https://inrb-umie.github.io/BDBV2026-Epidemic_Dashboard/>
- Dashboard data: <https://github.com/INRB-UMIE/BDBV2026-Data>
- healthsites.io DRC data on HDX: <https://data.humdata.org/dataset/democratic-republic-of-the-congo-healthsites>
- GRID3 DRC geodata on HDX: <https://data.humdata.org/organization/grid3?groups=cod&organization=grid3&vocab_Topics=geodata>
- DRC campaign page: <https://campaigns.healthsites.io/campaigns/drc/>
- healthsites.io API: <https://github.com/healthsites/healthsites/wiki/API>
- Project board: <https://github.com/orgs/healthsites/projects/7/views/1>

---

## Run the GRID3 and OpenStreetMap comparison

Tested on Ubuntu with Python 3.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Download the input files listed in [`data/raw/README.md`](data/raw/README.md) into `data/raw/`, then:

```bash
python3 scripts/compare_grid3_osm.py
```

The script fetches the dashboard's health zone file from GitHub and writes its results to `data/outputs/`. Run `python3 scripts/compare_grid3_osm.py --help` for options.

## Export Ituri facilities from the healthsites.io API

1. Register for an API token at <https://healthsites.io/enrollment/form> with your OpenStreetMap account.
2. Run:

```bash
export HEALTHSITES_API_KEY="your_v3_token"
python3 scripts/healthsites_ituri_export.py
python3 scripts/package_ituri_data.py
```

The export queries all facilities within the Ituri bounding box `extent=27.4298,0.5196,31.3057,3.6835` and writes `data/ituri/healthsites_ituri_drc.geojson`. The packaging script writes `data/ituri/healthsites_ituri_drc.zip`, which git ignores.

Each GeoJSON feature includes (flat-properties=true): `osm_id`, `osm_type`, `name`, `amenity`, `healthcare`, `operator`, `operator_type`, `source`, `speciality`, `contact_number`, `operational_status`, `opening_hours`, `beds`, `staff_doctors`, `staff_nurses`, `dispensing`, `completeness`.

API documentation: <https://healthsites.io/api/docs/>

---

## Contributing

Questions, corrections and data offers are welcome as [issues](https://github.com/healthsites/drc-ebola-2026/issues), in English or French. To change a document or script, open a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md), including the rules on what data may be shared here.

## Data and licences

- **Code:** FreeBSD licence (BSD 2-Clause), see [LICENSE](LICENSE).
- **healthsites.io and OpenStreetMap data:** © OpenStreetMap contributors, [Open Database Licence (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/). See the [healthsites.io licence page](https://github.com/healthsites/healthsites/wiki/healthsites.io-license).
- **GRID3 data:** CIESIN, Columbia University; Ministère de la Santé Publique, Hygiène et Prévention, DRC; GRID3. CC BY 4.0. Raw GRID3 files are not stored here; download them from HDX.
- **Comparison outputs:** see [`data/outputs/README.md`](data/outputs/README.md).
- **Case data:** confirmed cases by health zone come from INSP situation reports as compiled by INRB-UMIE. Case counts are not reproduced in this repository.

## Contact

sharehealthdata@healthsites.io or <https://healthsites.io/contact>

## References

Mbulayi O, Akilimali P, Judge C, et al. (2026). Real-time epidemic intelligence in a public health emergency: the 2026 Bundibugyo virus outbreak. Lancet Infectious Diseases. doi:10.1016/S1473-3099(26)00330-0
