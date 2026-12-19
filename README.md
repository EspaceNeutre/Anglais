# Jeu d'anglais — traduction orale + flashcards FSRS

## Déroulé d'une séance
1. Claude lit deck.json et vérifie la date réelle (outil horloge).
2. Révision : cartes dont fsrs.due est passé, la plus en retard d'abord, une à la fois (« Carte 3 / 17 »).
3. Traduction : 5 items FR → EN, registre conversation courante, en opposant les formes concurrentes dans la même phrase. Chaque raté devient une carte.
4. Fin de séance : Claude écrit a_traiter.json (notes + cartes nouvelles). L'action GitHub calcule les échéances.

## Règles
- Carte figée : un ID (C001…), une phrase FR, une phrase EN, définitifs. Énoncé différent = carte nouvelle.
- Notation par Claude : 1 = faux/oublié, 2 = juste après avoir ramé, 3 = juste avec hésitation, 4 = immédiat. Le joueur ne corrige que sur le ressenti.
- Seule la première réponse du jour compte. Une carte ratée revient en fin de file dans la séance, sans nouvelle note.
- Carte produite juste en traduction = note enregistrée comme une révision ; ratée en contexte = note 1.
- Réponse juste donnée immédiatement, explication courte ensuite. Juste = on passe.
- Tour « à blanc » possible : rien n'est écrit dans a_traiter.json.

## Fichiers
- deck.json : cartes et état FSRS (ne pas éditer à la main).
- a_traiter.json : liste écrite par Claude en fin de séance, vidée par l'action.
  Révision : {"id": "C001", "note": 3, "date": "2026-12-19T18:00:00+01:00"}
  Carte nouvelle : {"id": "C002", "fr": "…", "en": "…", "piege": "…", "note": 1, "date": "…"}
- historique.jsonl : une ligne par révision.
- echeances.md : cartes classées par échéance.
- scripts/fsrs_maj.py et .github/workflows/maj.yml : le calcul (algorithme FSRS, rétention visée 90 %).
