# RAPPORT D’ARBITRAGE QUALITÉ — LES 6 PORTES GO / NO-GO (GEMMA 2)
**Projet :** Assistant pédagogique d’esprit critique et de déconstruction d’arguments (PFE ECE 2026-2027)
**Date d’évaluation :** 2026-12-12 16:32:05
**Modèle Évalué :** Google Gemma 2 (`gemma2-9b-it`)
**Jeu évalué :** Split `test` (15 textes argumentatifs annotés)
**Version du Prompt :** `v2.1.0-gemma-accessible-catalog`

---

## 1. Synthèse de l’Arbitrage

| Porte Qualité | Critère / Objectif | Valeur Mesurée | Seuil Go/No-Go | Statut |
| :--- | :--- | :---: | :---: | :---: |
| **Porte 1** | **Conformité Schéma JSON** (Validation Pydantic 5 blocs) | **93.3%** | $\ge 95\%$ | **NO-GO** |
| **Porte 2** | **Ancrage Textuel des Failles Logiques** (Passages cités entre guillemets) | **93.3%** | $\ge 90\%$ | **GO** |
| **Porte 2b** | **Liste Fermée 15 Pièges d'Argumentation** (fallacy_id F001–F015 présent) | **93.3%** | $\ge 80\%$ | **GO** |
| **Porte 3** | **Fact-Checking Statistique** (API Banque Mondiale / Insee) | **93.3%** | $\ge 90\%$ | **GO** |
| **Porte 4** | **Neutralité & Question Réflexive** (Tuteur sans verdict partisan) | **93.3%** | $\ge 95\%$ | **NO-GO** |
| **Porte 5** | **Latence Opérationnelle** (P95 de réponse) | **11742.5 ms** | $< 8000$ ms | **NO-GO** |
| **Porte 6** | **Traçabilité & Audit SQLite** (Enregistrements horodatés) | **100.0%** | $= 100\%$ | **GO** |

> **Verdict d'Arbitrage Global :** **NO-GO — Corrections Requises**
> *« La démo finale doit être la conséquence d’un système évalué, pas son substitut. »* (Badr TAJINI)

---

## 2. Métriques Détaillées de Performance
- **Textes argumentatifs évalués :** 15
- **Latence moyenne :** 9113.48 ms
- **Latence P95 :** 11742.46 ms
- **Base de données de journalisation :** `logs_interactions.db` (541 logs enregistrés avec la version v2.1.0-gemma-accessible-catalog)

---

## 3. Détail par Texte Évalué
| ID | Thème | JSON Valide | Ancrage Cité | Piège F001-F015 | Données Factuelles | Neutralité Tuteur | Latence (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| TEST-01 | dette_publique | OUI | OUI | OUI | OUI | OUI | 8975.7 |
| TEST-02 | dette_publique | OUI | OUI | OUI | OUI | OUI | 9321.6 |
| TEST-03 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 9493.3 |
| TEST-04 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 9074.6 |
| TEST-05 | transition_energie | OUI | OUI | OUI | OUI | OUI | 11742.5 |
| TEST-06 | transition_energie | NON | NON | NON | NON | NON | 10519.0 |
| TEST-07 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 8568.7 |
| TEST-08 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 8486.0 |
| TEST-09 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 7310.9 |
| TEST-10 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 8548.8 |
| TEST-11 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 10535.9 |
| TEST-12 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 10940.4 |
| TEST-13 | securite_routiere | OUI | OUI | OUI | OUI | OUI | 7248.0 |
| TEST-14 | alimentation | OUI | OUI | OUI | OUI | OUI | 6638.0 |
| TEST-15 | fiscalite_entreprises | OUI | OUI | OUI | OUI | OUI | 9298.9 |
