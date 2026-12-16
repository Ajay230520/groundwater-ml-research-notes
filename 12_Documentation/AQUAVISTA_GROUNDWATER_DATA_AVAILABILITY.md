# AQUAVISTA Groundwater Data Availability

**Investigation date:** 2026-12-09  
**Study area:** Vadodara District, Gujarat  
**Status:** **PROVISIONAL** — official CGWB report access was verified, but no public monthly/daily Vadodara time-series with a stable well identifier was verified.

## Findings

1. The local project has nine CGWB source PDFs and a curated 802-row Vadodara table covering 1994-05-01 through 2026-01-10. In the 2010–2025 subset, the 433 observations fall in four calendar months: 374 May, 37 August, 17 January, and 5 November. This is irregular seasonal/round-based groundwater sampling, not monthly or daily groundwater data.
2. The CGWB official website exposes a groundwater-level monitoring page and a publications repository. The official detail page for **Ground Water Year Book - India 2023-2024** contains a direct download link. The landing page verifies that the publication exists, but does not establish Vadodara-specific well identifiers, sampling cadence, or a structured time-series API. The PDF content was not imported or used to assert further data coverage.
3. The India-WRIS public landing page loaded, but its JavaScript application did not expose a verified Vadodara groundwater CSV/API in this investigation. Portal existence alone is not evidence that the required observations are downloadable.
4. Searches of data.gov.in returned HTTP 403, and the candidate Gujarat NWRWS URL could not be reached due to a transport/DNS failure. Neither failure proves that the agencies hold no data; no dataset, access price, or cadence is claimed for either source.

## Official source register

See [AQUAVISTA_DATA_SOURCE_REGISTER.csv](AQUAVISTA_DATA_SOURCE_REGISTER.csv) for the requested fields: URL, organisation, resource, geography, time period, frequency, identifier availability, access conditions, price, download status, limitations, and verification date.

Official pages reviewed:

- [CGWB Ground Water Level Monitoring](https://cgwb.gov.in/en/ground-water-level-monitoring/)
- [CGWB Publications and Media Warehouse](https://cgwb.gov.in/cgwbpnm/)
- [Ground Water Year Book - India 2023-2024 detail and download link](https://cgwb.gov.in/cgwbpnm/publication-detail/1384)
- [India-WRIS public portal](https://indiawris.gov.in/wris/)
- [data.gov.in](https://www.data.gov.in/) — search access returned HTTP 403
- [Candidate Gujarat NWRWS portal](https://guj-nwrws.gujarat.gov.in/) — could not be reached during review

The CGWB yearbook page offered a direct download without a login or payment prompt. No price was displayed on the inspected page; a formal licence or fee statement was not verified. Treat this as observed public access to a report, not a blanket claim that all CGWB data are free for all uses.

## Sampling-frequency distinction

Rainfall is daily in the existing IMD files; this does not increase groundwater observation frequency. Groundwater frequency must be derived from actual CGWB groundwater dates. The existing CGWB table is dominated by May observations (708 of 802 overall and 374 of 433 in 2010–2025). The other observed months are January, August, and November. There is no verified monthly/daily groundwater series for Vadodara in the sources successfully inspected.

## Access and limitations

- The local PDFs are present, but original per-file download URLs and licences were not retained. The official CGWB website provides a publications catalogue and a public direct download for the cited national yearbook; the source provenance of each local PDF should still be matched to an official catalogue record.
- No authenticated or unauthenticated API endpoint returning Vadodara groundwater readings and stable well IDs was confirmed.
- The CGWB report corpus and source PDFs are document-based, not a validated machine-readable station/time-series database in the current project.
- No paid services, paid APIs, or non-public sources were used.

## Recommended official request

Ask the CGWB Western Region/state office and Gujarat Water Resources Department for: (a) station IDs and coordinate crosswalks, (b) complete Vadodara monitoring histories and measurement dates, (c) observation schedule and measurement method, (d) whether automated water-level recorders or higher-frequency series exist at Vadodara sites, and (e) machine-readable files and reuse/access terms. A response should be recorded as evidence; do not infer availability from a general monitoring network description.
