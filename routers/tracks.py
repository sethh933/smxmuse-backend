from contextlib import closing
from fastapi import APIRouter, HTTPException
from sqlalchemy import text

from db import engine, fetch_all
from race_names import VISIT_COLUMNS, race_display_name
from error_utils import raise_http_error


router = APIRouter()


@router.get("/api/track-profile")
def get_track_profile(track_id: int, sport_id: int, class_id: int):

    if sport_id == 1:
        query = """
        DECLARE @TrackID INT = ?;
        DECLARE @ClassID INT = ?;

        IF OBJECT_ID('tempdb..#FilteredMains') IS NOT NULL
            DROP TABLE #FilteredMains;

        SELECT
            sm.RiderID,
            sm.FullName,
            sm.Result,
            sm.RaceID,
            sm.Brand
        INTO #FilteredMains
        FROM SX_MAINS sm
        JOIN Race_Table rt
            ON rt.RaceID = sm.RaceID
        WHERE rt.TrackID = @TrackID
          AND rt.SportID = 1
          AND sm.ClassID = @ClassID;

        SELECT
            rt.TrackName,
            rt.RaceID,
            rt.RaceDate,
            tt.City,
            tt.State,
            fm.RiderID,
            fm.FullName AS Winner,
            fm.Brand
        FROM #FilteredMains fm
        JOIN Race_Table rt
            ON rt.RaceID = fm.RaceID
        LEFT JOIN TrackTable tt
            ON tt.TrackID = rt.TrackID
        WHERE fm.Result = 1
        ORDER BY rt.RaceDate DESC, rt.RaceID DESC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Wins
        FROM #FilteredMains fm
        WHERE fm.Result = 1
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Wins DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Podiums
        FROM #FilteredMains fm
        WHERE fm.Result <= 3
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Podiums DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Starts
        FROM #FilteredMains fm
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Starts DESC, fm.FullName ASC;
        """
    elif sport_id == 2:
        query = """
        DECLARE @TrackID INT = ?;
        DECLARE @ClassID INT = ?;

        IF OBJECT_ID('tempdb..#FilteredMains') IS NOT NULL
            DROP TABLE #FilteredMains;

        SELECT
            mo.RiderID,
            mo.FullName,
            mo.Result,
            mo.RaceID,
            mo.Brand
        INTO #FilteredMains
        FROM MX_OVERALLS mo
        JOIN Race_Table rt
            ON rt.RaceID = mo.RaceID
        WHERE rt.TrackID = @TrackID
          AND rt.SportID = 2
          AND mo.ClassID = @ClassID;

        SELECT
            rt.TrackName,
            rt.RaceID,
            rt.RaceDate,
            tt.City,
            tt.State,
            fm.RiderID,
            fm.FullName AS Winner,
            fm.Brand
        FROM #FilteredMains fm
        JOIN Race_Table rt
            ON rt.RaceID = fm.RaceID
        LEFT JOIN TrackTable tt
            ON tt.TrackID = rt.TrackID
        WHERE fm.Result = 1
        ORDER BY rt.RaceDate DESC, rt.RaceID DESC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Wins
        FROM #FilteredMains fm
        WHERE fm.Result = 1
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Wins DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Podiums
        FROM #FilteredMains fm
        WHERE fm.Result <= 3
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Podiums DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Starts
        FROM #FilteredMains fm
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Starts DESC, fm.FullName ASC;
        """
    elif sport_id == 3:
        query = """
        DECLARE @TrackID INT = ?;
        DECLARE @ClassID INT = ?;

        IF OBJECT_ID('tempdb..#FilteredMains') IS NOT NULL
            DROP TABLE #FilteredMains;

        SELECT
            so.RiderID,
            so.FullName,
            so.Result,
            so.RaceID,
            so.Brand
        INTO #FilteredMains
        FROM SMX_OVERALLS so
        JOIN Race_Table rt
            ON rt.RaceID = so.RaceID
        WHERE rt.TrackID = @TrackID
          AND rt.SportID = 3
          AND so.ClassID = @ClassID;

        SELECT
            rt.TrackName,
            rt.RaceID,
            rt.RaceDate,
            tt.City,
            tt.State,
            fm.RiderID,
            fm.FullName AS Winner,
            fm.Brand
        FROM #FilteredMains fm
        JOIN Race_Table rt
            ON rt.RaceID = fm.RaceID
        LEFT JOIN TrackTable tt
            ON tt.TrackID = rt.TrackID
        WHERE fm.Result = 1
        ORDER BY rt.RaceDate DESC, rt.RaceID DESC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Wins
        FROM #FilteredMains fm
        WHERE fm.Result = 1
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Wins DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Podiums
        FROM #FilteredMains fm
        WHERE fm.Result <= 3
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Podiums DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Starts
        FROM #FilteredMains fm
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Starts DESC, fm.FullName ASC;
        """
    elif sport_id == 4:
        query = """
        DECLARE @TrackID INT = ?;
        DECLARE @ClassID INT = ?;

        IF OBJECT_ID('tempdb..#FilteredMains') IS NOT NULL
            DROP TABLE #FilteredMains;

        SELECT
            wo.RiderID,
            wo.FullName,
            wo.Result,
            wo.RaceID,
            wo.Brand
        INTO #FilteredMains
        FROM WMX_OVERALLS wo
        JOIN Race_Table rt
            ON rt.RaceID = wo.RaceID
        WHERE rt.TrackID = @TrackID
          AND rt.SportID = 4;

        SELECT
            rt.TrackName,
            rt.RaceID,
            rt.RaceDate,
            tt.City,
            tt.State,
            fm.RiderID,
            fm.FullName AS Winner,
            fm.Brand
        FROM #FilteredMains fm
        JOIN Race_Table rt
            ON rt.RaceID = fm.RaceID
        LEFT JOIN TrackTable tt
            ON tt.TrackID = rt.TrackID
        WHERE fm.Result = 1
        ORDER BY rt.RaceDate DESC, rt.RaceID DESC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Wins
        FROM #FilteredMains fm
        WHERE fm.Result = 1
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Wins DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Podiums
        FROM #FilteredMains fm
        WHERE fm.Result <= 3
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Podiums DESC, fm.FullName ASC;

        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC, fm.FullName ASC) AS Rank,
            fm.RiderID,
            fm.FullName,
            COUNT(*) AS Starts
        FROM #FilteredMains fm
        GROUP BY fm.RiderID, fm.FullName
        ORDER BY Starts DESC, fm.FullName ASC;
        """
    else:
        raise HTTPException(status_code=400, detail="Invalid sport_id")

    try:
        with engine.connect() as conn, closing(conn.connection.cursor()) as cursor:
            cursor.execute(query, track_id, class_id)

            def fetch_with_columns(cur):
                while cur.description is None:
                    if not cur.nextset():
                        return []

                columns = [col[0] for col in cur.description]
                rows = cur.fetchall()
                return [dict(zip(columns, row)) for row in rows]

            race_winners = fetch_with_columns(cursor)
            cursor.nextset()

            wins = fetch_with_columns(cursor)
            cursor.nextset()

            podiums = fetch_with_columns(cursor)
            cursor.nextset()

            starts = fetch_with_columns(cursor)

            return {
                "race_winners": race_winners,
                "wins": wins,
                "podiums": podiums,
                "starts": starts
            }

    except Exception as e:
        raise_http_error("Failed to load track profile.", e)


@router.get("/api/track-classes")
def get_track_classes(track_id: int, sport_id: int):
    query = """
    SELECT DISTINCT x.SportID, x.ClassID
    FROM Race_Table rt
    JOIN (
        SELECT RaceID, 1 AS SportID, ClassID FROM SX_MAINS
        UNION
        SELECT RaceID, 2 AS SportID, ClassID FROM MX_OVERALLS
        UNION
        SELECT RaceID, 3 AS SportID, ClassID FROM SMX_OVERALLS
        UNION
        SELECT RaceID, 4 AS SportID, 0 AS ClassID FROM WMX_OVERALLS
    ) x ON x.RaceID = rt.RaceID
    WHERE rt.TrackID = :track_id
      AND x.SportID = rt.SportID
      AND x.SportID = :sport_id
    ORDER BY x.SportID, x.ClassID
    """

    return fetch_all(query, locals())


@router.get("/api/race-header")
def get_race_header(raceid: int):
    query = f"""
    DECLARE @RaceID INT = ?;

    WITH visits AS (
        SELECT rt.RaceID, {VISIT_COLUMNS}
        FROM Race_Table rt
        JOIN Race_Table selectedRace ON selectedRace.RaceID = @RaceID
          AND selectedRace.[Year] = rt.[Year]
          AND selectedRace.SportID = rt.SportID
          AND selectedRace.TrackID = rt.TrackID
    )
    SELECT
        visits.VenueVisit,
        rt.TrackID AS TrackID,
        rt.Round,
        rt.Year,
        rt.RaceDate,
        rt.TrackName,
        tt.City,
        tt.State,
        tt.Indoors,
        rt.SportID,
        rt.CoastID,
        rt.TripleCrownID,
        rt.TemperatureHigh,
        rt.TemperatureLow,
        rt.Precipitation,
        rt.Conditions,
        maxRounds.MaxRound
    FROM Race_Table rt
    LEFT JOIN visits ON visits.RaceID = rt.RaceID
    LEFT JOIN TrackTable tt
      ON tt.TrackID = rt.TrackID
    CROSS APPLY (
        SELECT MAX(Round) AS MaxRound
        FROM Race_Table
        WHERE Year = rt.Year
          AND SportID = rt.SportID
    ) maxRounds
    WHERE rt.RaceID = @RaceID
    """

    try:
        with engine.connect() as conn:
            row = conn.exec_driver_sql(query, (raceid,)).mappings().first()
    except Exception as exc:
        raise_http_error("Failed to load race header.", exc, 503)

    if row is None:
        raise HTTPException(status_code=404, detail="Race not found")
    return {**row, "RaceDisplayName": race_display_name(row)}
