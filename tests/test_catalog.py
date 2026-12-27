import tempfile
import unittest
from pathlib import Path

from catalog import Game, filter_games, load_games, save_games


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage_path = Path(self.temp_dir.name) / "games.json"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_missing_file_returns_empty_list(self):
        self.assertEqual(load_games(self.storage_path), [])

    def test_save_and_load_round_trip(self):
        game = Game(
            title="Hades",
            platform="Epic Games",
            status="In corso",
            notes="Finire le missioni secondarie",
        )
        save_games(self.storage_path, [game])
        self.assertEqual(load_games(self.storage_path), [game])

    def test_backlog_filter_excludes_finished_games(self):
        games = [
            Game(title="A", platform="Steam", status="Da giocare", notes=""),
            Game(title="B", platform="Steam", status="In corso", notes=""),
            Game(title="C", platform="Steam", status="Completato", notes=""),
            Game(title="D", platform="Steam", status="Abbandonato", notes=""),
        ]
        self.assertEqual(
            [game.title for game in filter_games(games)], ["A", "B"]
        )
        self.assertEqual(
            [game.title for game in filter_games(games, status_filter="Completato")],
            ["C"],
        )

    def test_search_checks_title_platform_and_notes(self):
        games = [
            Game(title="Hades", platform="Epic Games", status="Da giocare", notes=""),
            Game(
                title="Stardew Valley",
                platform="Steam",
                status="In corso",
                notes="Coltivare",
            ),
        ]
        self.assertEqual(
            [game.title for game in filter_games(games, search="epic")], ["Hades"]
        )
        self.assertEqual(
            [game.title for game in filter_games(games, search="coltivare")],
            ["Stardew Valley"],
        )

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ValueError):
            Game(title="Test", platform="", status="Forse", notes="")


if __name__ == "__main__":
    unittest.main()
