"""Applique les notes de a_traiter.json au deck avec l'algorithme FSRS."""
import json
import pathlib
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from fsrs import Scheduler, Card, Rating

RACINE = pathlib.Path(__file__).resolve().parent.parent
PARIS = ZoneInfo("Europe/Paris")


def lire(nom, defaut):
    p = RACINE / nom
    if not p.exists() or not p.read_text(encoding="utf-8").strip():
        return defaut
    return json.loads(p.read_text(encoding="utf-8"))


def ecrire(nom, data):
    (RACINE / nom).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def quand(item):
    d = item.get("date")
    if not d:
        return datetime.now(timezone.utc)
    t = datetime.fromisoformat(d)
    if t.tzinfo is None:
        t = t.replace(tzinfo=PARIS)
    return t.astimezone(timezone.utc)


def main():
    deck = lire("deck.json", {"cartes": {}})
    lot = lire("a_traiter.json", [])
    if not lot:
        print("Rien à traiter")
        return

    sched = Scheduler(desired_retention=0.9, learning_steps=(),
                      relearning_steps=(), enable_fuzzing=False)
    cartes = deck["cartes"]
    lignes = []

    for item in sorted(lot, key=quand):
        cid = item["id"]
        if cid not in cartes:
            cartes[cid] = {"fr": item.get("fr", ""), "en": item.get("en", ""),
                           "piege": item.get("piege", ""),
                           "fsrs": Card().to_dict()}
        else:
            for champ in ("piege",):
                if item.get(champ):
                    cartes[cid][champ] = item[champ]
        if "note" not in item:
            continue
        carte = Card.from_dict(cartes[cid]["fsrs"])
        carte, _ = sched.review_card(carte, Rating(int(item["note"])), quand(item))
        cartes[cid]["fsrs"] = carte.to_dict()
        lignes.append({"id": cid, "note": int(item["note"]),
                       "date": quand(item).isoformat(),
                       "prochaine": carte.due.isoformat()})

    ecrire("deck.json", deck)
    ecrire("a_traiter.json", [])
    with open(RACINE / "historique.jsonl", "a", encoding="utf-8") as f:
        for l in lignes:
            f.write(json.dumps(l, ensure_ascii=False) + "\n")

    def due(c):
        return datetime.fromisoformat(c[1]["fsrs"]["due"])

    sortie = ["# Échéances", ""]
    for cid, c in sorted(cartes.items(), key=due):
        jour = due((cid, c)).astimezone(PARIS).strftime("%d/%m/%Y")
        sortie.append(f"- {jour} | {cid} | {c['fr']} | {c['en']}")
    (RACINE / "echeances.md").write_text("\n".join(sortie) + "\n", encoding="utf-8")
    print(f"{len(lignes)} révision(s) appliquée(s), {len(cartes)} carte(s)")


if __name__ == "__main__":
    main()
