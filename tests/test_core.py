import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from cartes_memoire.core import Card, load_deck, save_deck, schedule


class CardTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 1, 10)
        self.card = Card("Capitale de la France ?", "Paris", self.today)

    def test_round_trip(self):
        self.assertEqual(Card.from_dict(self.card.to_dict()), self.card)

    def test_blank_question_or_answer_is_rejected(self):
        for question, answer in [("  ", "oui"), ("oui", "")]:
            with self.subTest(question=question, answer=answer):
                with self.assertRaises(ValueError):
                    Card(question, answer, self.today)

    def test_remembered_cards_get_longer_intervals(self):
        first = schedule(self.card, True, self.today)
        second = schedule(first, True, first.due)
        self.assertEqual((first.interval, first.streak), (1, 1))
        self.assertEqual((second.interval, second.streak), (2, 2))
        self.assertEqual(second.due, date(2026, 1, 13))
        self.assertEqual(self.card.interval, 0)

    def test_missed_card_resets_streak(self):
        old = Card("Q", "R", self.today, 20, 5)
        updated = schedule(old, False, self.today)
        self.assertEqual((updated.interval, updated.streak), (1, 0))
        self.assertEqual(updated.due, date(2026, 1, 11))

    def test_interval_is_capped(self):
        old = Card("Q", "R", self.today, 300, 9)
        self.assertEqual(schedule(old, True, self.today).interval, 365)


class DeckTests(unittest.TestCase):
    def test_save_and_load_unicode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deck.json"
            self.assertEqual(load_deck(path), [])
            cards = [Card("Où ?", "À Paris", date(2026, 1, 1))]
            save_deck(path, cards)
            self.assertEqual(load_deck(path), cards)
            self.assertEqual(list(Path(directory).iterdir()), [path])

    def test_invalid_deck_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deck.json"
            path.write_text(json.dumps({"version": 1, "cards": [{"question": "Q"}]}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_deck(path)

    def test_unknown_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "deck.json"
            path.write_text('{"version": 2, "cards": []}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_deck(path)


if __name__ == "__main__":
    unittest.main()
