import sqlite3
import unittest

from race_names import VISIT_COLUMNS, race_display_name


class RaceNamesTest(unittest.TestCase):
    def test_visits_are_per_venue_sport_and_year(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.execute("CREATE TABLE races (RaceID, SportID, Year, TrackID, Round, RaceDate)")
        db.executemany("INSERT INTO races VALUES (?, ?, ?, ?, ?, NULL)", [
            (1, 1, 2005, 96, 5), (2, 1, 2005, 96, 1), (3, 1, 2005, 96, 3),
            (4, 1, 2006, 96, 2), (5, 2, 2005, 96, 2), (6, 1, 2005, 97, 2),
            (7, 1, 2005, None, 4), (8, 1, 2005, None, 6),
        ])
        rows = db.execute(f"SELECT rt.*, {VISIT_COLUMNS} FROM races rt ORDER BY RaceID")
        names = [race_display_name(dict(row, City="Anaheim", TrackName="Angel Stadium")) for row in rows]
        self.assertEqual(names, ["Anaheim 3", "Anaheim 1", "Anaheim 2", "Anaheim",
                                 "Angel Stadium", "Anaheim", "Anaheim", "Anaheim"])
