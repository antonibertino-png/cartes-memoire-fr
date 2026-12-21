import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class CliTests(unittest.TestCase):
    def test_add_list_and_review(self):
        with tempfile.TemporaryDirectory() as directory:
            deck = Path(directory) / "deck.json"

            def run(*args, input_text=None):
                return subprocess.run(
                    [sys.executable, "-m", "cartes_memoire", "--deck", str(deck), *args],
                    input=input_text,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    check=False,
                )

            added = run("add", "--question", "Capitale ?", "--answer", "Paris")
            self.assertEqual(added.returncode, 0, added.stderr)
            listed = run("list")
            self.assertIn("Paris", listed.stdout)
            reviewed = run("review", input_text="\nb\n")
            self.assertEqual(reviewed.returncode, 0, reviewed.stderr)
            self.assertIn("Prochaine révision", reviewed.stdout)
            self.assertIn("Aucune carte", run("review").stdout)

    def test_blank_input_fails_without_creating_file(self):
        with tempfile.TemporaryDirectory() as directory:
            deck = Path(directory) / "deck.json"
            result = subprocess.run(
                [sys.executable, "-m", "cartes_memoire", "--deck", str(deck),
                 "add", "--question", " ", "--answer", "R"],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertFalse(deck.exists())


if __name__ == "__main__":
    unittest.main()
