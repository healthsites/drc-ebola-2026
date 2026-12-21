# Contributing

Thank you for helping improve open health facility data for the DRC response. English and French are both welcome. Les contributions en français sont les bienvenues.

## Ways to contribute

- **Ask a question or flag a problem:** open an [issue](https://github.com/healthsites/drc-ebola-2026/issues).
- **Offer facility data:** open an issue describing the data (organisation, area, number of facilities, fields, date) and its licence. Do not attach the data itself until the licence is agreed.
- **Comment on a document:** open an issue, or open a pull request that changes the text.
- **Change a document or script:** create a branch (or a fork if you do not have write access), make the change and open a pull request. Keep each pull request to one topic.

## Data rules

These apply to everything committed here.

1. **Facility data only.** No personal data: no patients, no cases, no health worker names or private phone numbers. Institutional contact details only.
2. **Sensitive sites.** Treatment and isolation centres, and facilities in conflict-affected areas, are reviewed with response partners before any publication, and can be withheld.
3. **Only data you may share.** Commit data only if its licence allows public redistribution. Raw GRID3 files and partner facility lists stay out of the repository: put them in `data/raw/`, which git ignores.
4. **Imports to OpenStreetMap.** Nothing is imported to OpenStreetMap from this repository without signed ODbL authorisation from the organisation that owns the data, and only after the OpenStreetMap Import Review, including its 14-day waiting period. See [docs/pipeline.md](docs/pipeline.md).
5. **Case data.** Confirmed case counts belong to INSP. Link to the INRB-UMIE dashboard rather than copying them here.

## Code

- Python 3, with dependencies in `requirements.txt`.
- Scripts run from the repository root and write results to `data/outputs/`.
- Large inputs (over a few MB) are downloaded, not committed. GitHub rejects files over 100 MB.

## Writing

- Plain language and sentence case.
- Label anything not yet operating as planned.
- Cite sources in author-date form, for example (Mbulayi et al., 2026), with the full reference at the end.

## Contact

sharehealthdata@healthsites.io or <https://healthsites.io/contact>
