"""Interface en ligne de commande de Cartes Mémoire."""

import argparse
import sys
from datetime import date
from pathlib import Path

from .core import Card, load_deck, save_deck, schedule


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Créez et révisez des cartes de mémoire.")
    parser.add_argument("--deck", type=Path, default=Path("cartes.json"), help="Fichier du paquet JSON")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="Ajouter une carte")
    add.add_argument("--question", required=True)
    add.add_argument("--answer", required=True)
    commands.add_parser("list", help="Afficher les cartes et leurs dates")
    commands.add_parser("review", help="Réviser les cartes arrivées à échéance")
    return parser


def review(cards: list[Card], path: Path, today: date) -> None:
    due = [index for index, card in enumerate(cards) if card.due <= today]
    if not due:
        print("Aucune carte à réviser aujourd’hui.")
        return
    for position, index in enumerate(due, 1):
        card = cards[index]
        print(f"\nCarte {position}/{len(due)}")
        print(f"Question : {card.question}")
        input("Appuyez sur Entrée pour voir la réponse. ")
        print(f"Réponse : {card.answer}")
        while True:
            rating = input("Retenue [b], à revoir [r], quitter [q] : ").strip().lower()
            if rating in {"b", "r", "q"}:
                break
            print("Choisissez b, r ou q.")
        if rating == "q":
            return
        cards[index] = schedule(card, rating == "b", today)
        save_deck(path, cards)
        print(f"Prochaine révision : {cards[index].due.isoformat()}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        cards = load_deck(args.deck)
        today = date.today()
        if args.command == "add":
            cards.append(Card(args.question.strip(), args.answer.strip(), today))
            save_deck(args.deck, cards)
            print("Carte ajoutée.")
        elif args.command == "list":
            if not cards:
                print("Le paquet est vide.")
            for index, card in enumerate(cards, 1):
                print(f"{index}. [{card.due.isoformat()}] {card.question} — {card.answer}")
        elif args.command == "review":
            review(cards, args.deck, today)
    except (OSError, ValueError) as error:
        print(f"Erreur : {error}", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nRévision interrompue.", file=sys.stderr)
        return 130
    return 0
