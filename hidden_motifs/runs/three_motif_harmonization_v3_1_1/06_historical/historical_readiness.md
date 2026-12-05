# Historical and corpus readiness audit

## Scope and method

The existing bounded audit covers 24 frozen cases: two per family × four operational periods × two retrieval strata where feasible. It checks accessible witnesses for the sampled text/version, separates composition from first located publication, and records whether the evidence would move a case across an operational period boundary. The 24-case source worksheet is summarized in `date_audit_24_cases_public.csv`; its opaque case-ID join key is withheld from this shareable package until review locks. No cases were resampled.

This is a bounded witness audit, not an exhaustive search of every periodical or a validation of all 12,123 corpus records. An edition containing a poem establishes a latest-by date, not necessarily first publication. Unresolved first-publication history remains unresolved. Operational year is a sampling field and must not be described as the verified publication date of the sampled text.

## Material results

The existing audit found confirmed or likely chronology differences that cross period boundaries: Keats's sampled "To" is associated with an 1817 composition date but was found in the 1848 posthumous volume; Shelley’s "Bigotry’s Victim" is assigned a composition range around 1809–1810 but the untitled poem first appeared in 1858; Whitman’s "Soon Shall the Winter’s Foil Be Here" first appeared in 1888 despite an operational 1855 year; Whitman’s "Portals" first appeared in 1871 despite an operational 1855 year. Dickinson’s "Victory comes late" has manuscript/composition evidence in the 1860s and a substantially edited 1891 print text. These are different date variables and, for Dickinson, different versions.

The audit also corrected dates without changing bins: Whitman’s "Mannahatta" version is dated to its 1860 publication; Carman’s "The Shadow Boatswain" was located in an August 1893 periodical. Still unresolved are exact first-publication or text-version questions including Whittier’s "How the Robin Came" (a confirmed 1886 witness does not establish earliest appearance), Henley’s "Romance" (1888 scan is OCR-only and has not been collated against the later corpus version), Lowell’s "The Blue Scarf" (RPO gives a 1912 citation while the sampled 1914 book text and 1914 magazine witness require exact variant collation), Dunbar poems with 1903 collection witnesses, and Dickinson items with undated or multiple manuscript witnesses. Collection witnesses for the other audited cases are documented in the CSV, with search limits retained.

## Period and eligibility policy for the next proposal revision

Keep the four current bins as operational sampling strata; they are not canonical literary periods. Report them as operational-year bins. For any historical trend analysis, create a separately adjudicated eligibility subset whose period variable is the first publication of the exact text version being analyzed. Retain composition date, first publication date, first collection date, and corpus/operational year as separate fields. If the exact version or first-publication period is unresolved, exclude that case from period-trend denominators while retaining it in the frozen computational panel and reporting its disposition.

Use original-English composition as the primary language eligibility criterion. Exclude translations and adaptations from the main original-English historical trend subset; report them separately if useful. The current operational corpus is not certified against this criterion (for example, the sampled Shelley translation of a Plato epigram makes the issue concrete). This policy is a recommendation for the proposal’s historical analysis, not a retroactive resampling or relabeling of the locked panel.

The corpus snapshot has 12,123 unique poem IDs and 12,123 unique exact text hashes, which does not rule out near-duplicate versions, attribution problems or source extraction errors. The source register’s operational years are not individually authenticated first-publication dates. The existing baseline reports D-ETM availability among lexical candidates (bells 954/989, flowers 3,518/3,747, birds 3,038/3,273); these counts are coverage, never missing-as-zero. The common-panel D-ETM intersection is now computed by local ID join: profiles are available for 38/40 bells, 39/40 flowers and 35/40 birds (112/120 total). Existing lexical, recurrence, author-balance and matched-budget results are retained without a corpus-wide rerun.

## Readiness decision

The 24-case audit is complete as a bounded check with unresolved items explicitly retained; historical readiness is conditional. Do not claim verified corpus-wide historical change, and do not treat operational dates as publication dates. The locked sample remains intact. Core bibliography metadata and scoped relevance claims for all 16 listed records were checked against publisher, journal, archive, or ACL records; see `bibliography_verification_v31.csv`. Full-text limits and the Dickinson record’s undated status remain explicit. The 24-case date audit still contains unresolved version/first-publication cases, so date-verified historical claims remain conditional. Existing literature notes support treating period boundaries as porous; topic-selection sources are context, not corpus evidence. Human literary review is pending and no thematic/function crosswalk is prepared before reader locks.

## Additional source verification

- The 1848 Keats volume’s publication record is available in the [Library of Congress / Internet Archive scan metadata](https://commons.wikimedia.org/wiki/File:Life,_letters,_and_literary_remains_(IA_lifelettersliter01keat).pdf); this supports the edition year, not by itself the first appearance of every poem within it.
- Whittier’s digital 1886 collection includes "How the Robin Came" ([Project Gutenberg edition](https://www.gutenberg.org/ebooks/9567)); this confirms a witness, not first publication.
- Lowell’s bibliography conflict persists: the [Representative Poetry Online record](https://rpo.library.utoronto.ca/bibcite/contributor/1744) lists the poem under 1912, while the sampled edition and [Century August 1914 contents](https://www.unz.com/print/Century-1914aug/) show a 1914 witness. Exact versions need collation.
- Whitman’s periodical record for ["Soon Shall the Winter’s Foil Be Here"](https://whitmanarchive.org/item/per.00096) identifies the February 1888 publication; the [Whitman Archive entry for "Mannahatta"](https://whitmanarchive.org/item/encyclopedia_entry534) identifies the relevant 1860 version.

## Remaining work

- Preserve the completed D-ETM-available intersection by family/period without zero imputation.
- Keep historical eligibility unresolved for records with uncollated versions or incomplete first-publication searches.
- Reconcile the verified core bibliography against the final proposal after human review; three records have full-text or archival-date limitations documented in `bibliography_verification_v31.csv`.

The direct case-ID join has now been completed locally without exporting the join key: D-ETM profiles are available for 38/40 bells, 39/40 flowers and 35/40 birds (112/120 total). By period the counts are bells 9/10, 9/10, 10/10, 10/10; flowers 10/10, 9/10, 10/10, 10/10; birds 10/10, 8/10, 7/10, 10/10. These are profile-availability counts only; missing profiles remain missing and must not be treated as zero. See `detm_common_panel_coverage.csv`.


## v3.1.1 closure status

The closure preserves the bounded 24-case source audit, the 16-entry bibliography record and D-ETM availability of 112/120. No new historical source claims were introduced. Exact first-publication and text-version dates remain unresolved for some cases; operational years remain sampling bins. Literary reader status remains 0/48.
