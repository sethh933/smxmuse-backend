"""Race labels shared by the live header and the prerender manifest."""

# Compute before filtering to one race or limiting prerender coverage.
VISIT_COLUMNS = """
    CASE WHEN rt.TrackID IS NOT NULL AND COUNT(*) OVER (
        PARTITION BY rt.SportID, rt.[Year], rt.TrackID
    ) > 1 THEN ROW_NUMBER() OVER (
        PARTITION BY rt.SportID, rt.[Year], rt.TrackID
        ORDER BY rt.Round, rt.RaceDate, rt.RaceID
    ) END AS VenueVisit
"""


def race_display_name(row):
    name = row["City"] if row["SportID"] == 1 and row["City"] else row["TrackName"]
    visit = row.get("VenueVisit")
    return f"{name} {visit}" if name and visit else name
