# Rider profile SEO

The compact career summary uses the combined career rows from the existing
profile summary tables. SX counts main events; MX, SMX, and WMX count overalls.
Average finish uses the existing career average, not an average of season averages.
Disciplines without starts are omitted. No biography or personal facts are generated.

`rider_seo.py` supplies the same totals and metadata to the profile API and the
prerender manifest. The frontend no longer fetches a full profile for each sport
just to display the summary. Initial profile HTML includes the visible summary,
navigation links, canonical URL, description, and Person structured data. A small
snapshot keeps the summary visible while React loads the complete profile.

## Release order

1. Release the frontend with the new build checks against the existing API that
   already supplies career summaries. A manifest without a coverage field uses
   the baseline limits.
2. Deploy the backend and rebuild the frontend after confirming the intended
   coverage in /seo/prerender.json. The manifest can be cached for one hour.
3. Check a deployed profile in Search Console URL Inspection (live test and
   rendered HTML). Local validation cannot confirm Google's indexing decisions.

## Updating data

After importing results or adding riders, run the existing rider-summary refresh
workflow. Live profiles use those refreshed tables on their next load. Static
HTML updates on the next successful frontend build; its existing daily scheduled
build runs at 09:17 UTC. This change does not add a database refresh schedule.

New riders receive profiles and summaries from their data without manual copy.
The frontend uses src/riderMetadata.js for both static and live page titles and
descriptions. Up to two disciplines with starts supply wins and starts. No
additional visible summary, request or calculation of racing statistics is needed.
Riders without combined totals get a general profile description. Race and points
pages have separate metadata. Most detailed tables still load in React.

## Staged rendering

Set PRERENDER_COVERAGE on the API host. The default is first. Changes take
effect on the next successful frontend build using the refreshed manifest.

| Setting | Career rank cutoff for profiles | Career rank cutoff for detail pairs | Recent races | Build file ceiling |
|---|---:|---:|---:|---:|
| baseline | 600 | 100 | 350 | 2,500 |
| first | 1,000 | 175 | 450 | 3,200 |
| medium | 3,000 | 750 | 950 | 7,000 |
| full | All eligible | 2,000 | All | 13,500 |

All stages also include the top 350 recently active riders and 50 recent detail
pairs, plus configured numeric redirect targets. Overlapping selections count
once. Full includes eligible historical qualifying-only profiles. File ceilings
include generated JSON and assets. Builds also stop over 200 MB per output.
Check combined storage across all Azure environments separately.

Use preview deployments to check distribution before raising coverage. Request
new and existing routes directly, including encoded country paths, old races and
rider detail pages. Confirm the correct canonical and content in raw HTML, then
check React navigation. Inspect response times, build duration and failures.
Local checks cannot verify Azure distribution. To roll back coverage, set
PRERENDER_COVERAGE to baseline, confirm the manifest stage, then rebuild and
redeploy the frontend. A setting change alone does not replace deployed HTML.

## Verification

`python scripts/check_rider_seo.py` performs read-only comparisons against existing
stats for Jett and one-result riders in SX, MX, SMX, and WMX, and compares static
and live metadata. Frontend `npm run build` checks the production bundle and all
prerender output; `PRERENDER_API_URL` can target the local updated API for testing.
