"""Gestion locale des cartes et de leur calendrier de révision."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path


@dataclass(frozen=True)
class Card:
    question: str
    answer: str
    due: date
    interval: int = 0
    streak: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.question, str) or not self.question.strip():
            raise ValueError("La question doit être renseignée.")
        if not isinstance(self.answer, str) or not self.answer.strip():
            raise ValueError("La réponse doit être renseignée.")
        if type(self.due) is not date:
            raise ValueError("La date de révision est invalide.")
        if type(self.interval) is not int or self.interval < 0:
            raise ValueError("L’intervalle doit être un entier positif ou nul.")
        if type(self.streak) is not int or self.streak < 0:
            raise ValueError("La série doit être un entier positif ou nul.")

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "answer": self.answer,
            "due": self.due.isoformat(),
            "interval": self.interval,
            "streak": self.streak,
        }

    @classmethod
    def from_dict(cls, data: dict) -> Card:
        if not isinstance(data, dict):
            raise ValueError("Une carte doit être un objet JSON.")
        try:
            return cls(
                question=data["question"],
                answer=data["answer"],
                due=date.fromisoformat(data["due"]),
                interval=data.get("interval", 0),
                streak=data.get("streak", 0),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Carte invalide dans le fichier.") from error


def load_deck(path: Path) -> list[Card]:
    """Charge un paquet, ou renvoie un paquet vide si le fichier est absent."""
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Format de paquet inconnu (version 1 attendue).")
    if not isinstance(data.get("cards"), list):
        raise ValueError("Le fichier doit contenir une liste de cartes.")
    return [Card.from_dict(item) for item in data["cards"]]


def save_deck(path: Path, cards: list[Card]) -> None:
    """Remplace le fichier après écriture complète du nouveau contenu."""
    data = {"version": 1, "cards": [card.to_dict() for card in cards]}
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def schedule(card: Card, remembered: bool, today: date) -> Card:
    """Calcule la prochaine révision selon la réponse donnée."""
    if remembered:
        interval = min(365, max(1, card.interval * 2))
        streak = card.streak + 1
    else:
        interval = 1
        streak = 0
    return replace(card, due=today + timedelta(days=interval), interval=interval, streak=streak)
