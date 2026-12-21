# DRC Health Facility Data Pipeline

**Project overview, OSM import methods & priority backlog**

`healthsites.io`

This page moved here from the repository wiki on 21 December 2026, so that changes can be proposed and reviewed through pull requests.

> - **Project board:** <https://github.com/orgs/healthsites/projects/7/views/1>
> - **Issues (epics & user stories):** <https://github.com/healthsites/drc-ebola-2026/issues>
> - **healthsites.io API:** <https://github.com/healthsites/healthsites/wiki/API>
> - <https://healthsites.io/map?country=Democratic%20Republic%20of%20the%20Congo>
> - **healthsites.io DRC data on HDX:** <https://data.humdata.org/dataset/democratic-republic-of-the-congo-healthsites>
> - **GRID3 DRC geodata on HDX:** <https://data.humdata.org/organization/grid3?groups=cod&organization=grid3&vocab_Topics=geodata>
> - **GRID3 and OpenStreetMap comparison (December 2026):** [grid3-osm-comparison-2026-12.md](grid3-osm-comparison-2026-12.md)
> - Get in contact if you have health facility data that you'd like to share to OSM - <https://healthsites.io/contact>

> **Status (21 December 2026):** designed, not operating. Before it can run, the pipeline needs signed ODbL authorisation from each organisation that shares data (INSP included), funding, and a cleared OpenStreetMap Import Review. Import Review post: not yet submitted.

---

## Contents

- [1. The project in brief](#1-the-project-in-brief)
- [2. OSM import methods](#2-osm-import-methods)
  * [Import Review & community consultation](#import-review--community-consultation)
  * [Import approach options](#import-approach-options)
  * [Five-phase workflow](#five-phase-workflow)
  * [Validation methods](#validation-methods)
  * [Tagging & attribution schema](#tagging--attribution-schema)
  * [Conflict resolution](#conflict-resolution)
  * [Quality, licensing & handover](#quality-licensing--handover)
  * [Roles](#roles)
- [3. Priority epics](#3-priority-epics)
- [4. Priority rationale & decision gates](#4-priority-rationale--decision-gates)
- [Appendix A: Pipeline process diagram](#appendix-a--pipeline-process-diagram)

---

## 1. The project in brief

**The gap.** During the DRC Ebola Bundibugyo 2026 (**BDBV2026**) response, WHO and Health Cluster partners are identifying facilities (activated treatment centres, reactivated health posts, previously unregistered private facilities) that are not yet in OpenStreetMap. Because they are not in OSM, the healthsites.io API cannot serve them, so the BDBV2026 dashboard's facility-density layer (which feeds the SEIR model across **519 health zones**) understates real healthcare capacity in exactly the zones that matter.

<https://inrb-umie.github.io/BDBV2026-Epidemic_Dashboard/>

<https://github.com/INRB-UMIE/BDBV2026-Data/>

**What is proposed.** A managed pipeline that takes facility data from outbreak stakeholders (WHO, INSP, Health Cluster partners), publishes it to OpenStreetMap under ODbL, and makes it immediately available via the healthsites.io API for the dashboard to consume on its next build.

- **Initial focus:** Ituri Province and surrounding affected zones.
- **Operational cadence:** once the pipeline is live, each submission is sequenced through validation and expert sign-off rather than measured against a fixed turnaround time. There is no target-hours SLA; batches move as fast as validation and community review allow, and the pipeline runs continuously for the duration of the response.
- **Before go-live:** per the OSM Import Guidelines, the pipeline itself must clear a one-time Import Review and community consultation before any data is published. See [Import Review & community consultation](#import-review--community-consultation) below.
- **Three data categories handled:** new facilities (import), updates to existing facilities (status, services, coordinates), and conflicts/duplicates (human review).
- **Sources and timing:** number and timing of data sources is not fixed: they may arrive concurrently or in sequence.

**What it enables.** A real-time, not stale, capacity layer for the SEIR model; every responder-identified facility becomes findable in shared infrastructure (also consumed by WHO AccessMod, UNICEF GigaSpatial, IOM DTM); and a durable DRC baseline that persists in OSM after the outbreak, so the next response starts higher.

**Reusability.** This pipeline is a general-purpose healthsites.io service, applicable to any African country deployment. This page documents its first deployment, for DRC.

---

## 2. OSM import methods

> Per the [OSM Import Guidelines](https://wiki.openstreetmap.org/wiki/Import/Guidelines), an import is a **merge** with existing OSM data: planned, documented, and consulted with the local community, not a bulk overwrite. The methods below follow that process only.

### Import Review & community consultation

Before any DRC facility data is published under this pipeline, the import plan itself, not each individual batch, must clear OSM's own review process ([Import Guidelines](https://wiki.openstreetmap.org/wiki/Import/Guidelines), Steps 4 and 5):

1. **Community buy-in:** the pipeline's data sources, tagging schema, and conflation approach (this page) are shared with the OSM community in advance.
2. **Import Review post:** a review post, tagged `import` and `import-proposal`, is submitted to the [OSM Community Forum](https://community.openstreetmap.org/c/communities/9/none), following the [Import Guidelines review template](https://wiki.openstreetmap.org/wiki/Import/Guidelines#Import_review), and referencing this wiki page.
3. **14-day waiting period:** the import may not begin until 14 days have passed and all concerns raised have been addressed.

> This is a **one-time gate on the pipeline as a whole**, not a per-batch requirement: once the review period clears and concerns are resolved, subsequent WHO/INSP/Health Cluster submissions proceed through the five-phase workflow below without repeating the 14-day wait.

**Scope note:** expanding the pipeline's scope after consultation (new health zones, new data categories, new source organisations not covered by the original review post) can invalidate that consultation under the Guidelines. Where scope is likely to grow, the original review post should be framed broadly enough to cover the expected range, or a fresh review should be triggered. See [Priority rationale & decision gates](#4-priority-rationale--decision-gates).

**Status:** *not yet submitted. Update this line once the Import Review post is live, and again once the 14 days have cleared.*

### Import approach options

| Option  | Approach                                                                                                                                                                       | Best for                                | Pace |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------- | ---------- |
| **A**   | **MapRoulette-assisted distributed validation.** Data split into MapRoulette task sets by health zone / facility type; the OSM community reviews, validates, and flags conflicts. | Multi-source validation | Slower, paced by community review capacity |
| **B**   | **Direct bulk import with QA.** Centralised validation by the Technical lead and OSM Import Expert; single changeset per health zone.                                          | Data that is already high quality       | Fastest, centralised, no community task queue |
| **C** ⭐ | **Hybrid (recommended default).** MapRoulette for facilities with conflicts or updates; direct import for high-confidence new facilities.                                      | Balancing speed and quality             | Mixed, depends on the split between the two paths |

### Five-phase workflow

1. **Submission & consolidation**: receive from all sources (healthsites.io uploader template where possible), standardise to CSV, deduplicate (<100m), classify into new / updates / conflicts. *Owner: Data coordinator.*
2. **Authorisation & preparation**: ODbL authorisation letter signed by the source organisation providing that batch; MapRoulette tasks configured; team briefed. *Owner: Data coordinator.*

> 🚦 **Decision gate:** no publication without signed ODbL authority from the organisation sharing that data. Applies every time a new source joins.

3. **Validate & conflate**: OSM community review via MapRoulette, conflation against existing OSM data to avoid duplicates, supported by satellite/aerial imagery (Bing, Sentinel-2, Mapillary); extrinsic comparison where available (e.g. GRID3 v9.0 with the August 2026 Ituri and Nord-Kivu layers, WHO GHFD; see the [GRID3 and OpenStreetMap comparison](grid3-osm-comparison-2026-12.md)). Conflicts resolved by the OSM Import Expert. *Owner: OSM Import Expert.*
4. **OSM publishing**: one changeset per health zone (50 to 200 features), full attribution tags, final QA, submit to OSM API v0.6, verify in history. *Owner: Technical lead.*
5. **API ingestion & dashboard integration**: healthsites.io ETL detects changes via Overpass, refreshes API cache, emits change feed; downstream consumers (e.g. the BDBV2026 dashboard) ingest on next build. *Owner: Data coordinator.*

> Each phase is sequenced by validation and sign-off rather than a fixed number of hours. Actual duration will vary by batch size, source count, and OSM community response time.

### Validation methods

| Method                                   | Purpose                                                                             |
| ---------------------------------------- | ----------------------------------------------------------------------------------- |
| **Satellite / aerial imagery**           | Confirm location and footprint.                                                     |
| **Conflation against existing OSM data** | Merge with what is already mapped; prevent duplicates.                              |
| **Extrinsic data comparison**            | Cross-check against sources such as GRID3 and the WHO GHFD, where available. See the [comparison](grid3-osm-comparison-2026-12.md). |
| **Ground-truthing**                      | Local teams verify status, services, and coordinates on site, where available.      |
| **Community & expert review**            | OSM community consultation via MapRoulette, second-mapper sign-off, OSM Import Expert review for conflicts. |

### Tagging & attribution schema

Sources submit via the healthsites.io uploader template (HXL-tagged CSV/XLSX); full field list and OSM tag mapping is in the companion import template document. Core tags:

```
name
amenity / healthcare       = hospital, clinic, health_post, pharmacy, laboratory
operational_status         = operational | non_operational | reactivated | unknown
                             (never assumed)
addr:*, is_in_health_zone, is_in_health_area
healthcare:speciality
contact:phone               (institutional only)
```

**Provenance**

```
source        = [contributing organisations for this deployment]
created_by    = healthsites-io-import
```

**Changeset**

```
comment       = full attribution
campaign      = [programme/response code, if applicable]
import:uuid   = <uuid>
naming        = [COUNTRY]-[PROGRAMME]-FacilityData-[HealthZone]
```
> Reverts are **whole-changeset**.

### Conflict resolution

Triggered by coordinate divergence **>100m**, name/type mismatch, or status disagreement. The OSM Import Expert reviews against imagery and existing OSM data, makes the authoritative decision, logs it, and tags `conflict_resolved=yes`.

### Quality, licensing & handover

- ODbL compliance verified before any submission; authorisation from the organisation sharing the data, not a single blanket signer.
- PII and security-sensitive data excluded.
- ~10% aerial spot-check; MapRoulette tasks double-validated.
- **Post-import:** the OSM community maintains the data. Handover plan agreed with the OSM Import Expert at project close.

### Roles

| Role | Owner |
| --- | --- |
| Data coordinator | healthsites.io |
| Technical lead (MapRoulette, changesets) | To be confirmed |
| OSM Import Expert (oversight, validation, conflict sign-off) | External specialist, to be confirmed |

*No other roles. Community review happens via public MapRoulette tasks and the Import Guidelines' own consultation step, not a separately coordinated mapping partnership.*

---

## 3. Priority epics

Four epics, ordered by delivery priority. User stories for each are tracked as GitHub issues on the [project board](https://github.com/orgs/healthsites/projects/7/views/1) and in the [issues list](https://github.com/healthsites/drc-ebola-2026/issues), not duplicated here.

### Epic 1: Data intake & ODbL authorisation

*Gating epic, owns the licensing decision gate.* Low-friction submission from any source format, mapped to the standard schema; signed ODbL authorisation from the source organisation before any publication.

### Epic 2: Consolidation & conflict classification

Deduplication and classification of incoming data into new / updates / conflicts; authoritative conflict decisions by the OSM Import Expert, logged with rationale.

### Epic 3: OSM validation & publication

MapRoulette task sets structured by health zone and facility type for OSM community validation; one attributed, reversible changeset per health zone.

### Epic 4: API delivery & dashboard integration

New and updated facilities available via the healthsites.io API once published, and via change feed, so downstream consumers (e.g. the BDBV2026 dashboard) reflect current capacity.

---

## 4. Priority rationale & decision gates

- **The Import Review & community consultation** (14-day OSM Guidelines wait) is a separate, one-time gate ahead of the pipeline's first cycle. It is a prerequisite for Epic 1, not part of it.
- **Epic 1 is the gate.** Nothing publishes without signed ODbL authority from the organisation sharing that data, the single most important upstream dependency, and it recurs every time a new source joins, not only at kick-off.
- **Epics 2 and 3** are the operational core of each cycle.
- **Epic 4** is the proof point: live API consumption by downstream consumers is the evidence base for API partnership fees (planned) and co-investment.
- **Scope discipline:** widening the pipeline's scope after the Import Review consultation has cleared (new health zones, new data categories, new source organisations) may require a fresh consultation under the OSM Import Guidelines. Factor this into any decision to expand scope mid-response.

---

## Appendix A: Pipeline process diagram

```mermaid
flowchart TD
    A["Data sources<br/>WHO · INSP · INRB/UMIE · Health Cluster<br/><i>responder & field-collected facilities</i>"]

    G["🚦 OSM Import Review &amp; Community Consultation<br/>One-time gate, before go-live · 14-day Forum wait<br/>(OSM Import Guidelines, Steps 4 and 5)"]

    subgraph PIPE["healthsites.io import pipeline"]
        direction TB
        B["1 · Intake &amp; clean<br/>any format (CSV / Excel / GeoJSON)<br/>deduplicate · classify: new / updates / conflicts"]
        C{"2 · Authorise (ODbL)<br/>open-data authority confirmed?"}
        D["Hold: resolve licence with source"]
        E["3 · Validate &amp; conflate<br/>OSM community review (MapRoulette)<br/>satellite imagery · existing OSM data<br/>extrinsic comparison · field ground-truthing"]
        F["Conflict resolution<br/>OSM Import Expert review"]
        H["4 · Publish to OpenStreetMap<br/>one attributed changeset per health zone"]

        B --> C
        C -- no --> D
        C -- yes --> E
        E -- conflicts --> F
        F --> E
        E -- clear --> H
    end

    I["healthsites.io API<br/>live once validated &amp; published"]
    J["Downstream consumers<br/>e.g. BDBV2026 dashboard · SEIR model"]

    G -. clears once, before first cycle .-> PIPE
    A --> B
    H --> I
    I --> J

    style G fill:#fff3cd,stroke:#856404,stroke-width:2px
    style PIPE fill:#fdfde0,stroke:#999999
    style A fill:#e6e6fa,stroke:#7a7ac9
    style B fill:#e6e6fa,stroke:#7a7ac9
    style C fill:#e6e6fa,stroke:#7a7ac9
    style D fill:#e6e6fa,stroke:#7a7ac9
    style E fill:#e6e6fa,stroke:#7a7ac9
    style F fill:#e6e6fa,stroke:#7a7ac9
    style H fill:#e6e6fa,stroke:#7a7ac9
    style I fill:#e6e6fa,stroke:#7a7ac9
    style J fill:#e6e6fa,stroke:#7a7ac9
```
