# RAPPORT D’ARBITRAGE QUALITÉ — LES 6 PORTES GO / NO-GO (GEMMA 2)
**Projet :** Assistant pédagogique d’esprit critique et de déconstruction d’arguments (PFE ECE 2026-2027)
**Date d’évaluation :** 2026-12-12 17:23:59
**Modèle Évalué :** Google Gemma 2 (`gemma2-9b-it`)
**Jeu évalué :** Split `test` (15 textes argumentatifs annotés)
**Version du Prompt :** `v2.1.0-gemma-accessible-catalog`

---

## 1. Synthèse de l’Arbitrage

| Porte Qualité | Critère / Objectif | Valeur Mesurée | Seuil Go/No-Go | Statut |
| :--- | :--- | :---: | :---: | :---: |
| **Porte 1** | **Conformité Schéma JSON** (Validation Pydantic 5 blocs) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 2** | **Ancrage Textuel des Failles Logiques** (Passages cités entre guillemets) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 2b** | **Liste Fermée 15 Pièges d'Argumentation** (fallacy_id F001–F015 présent) | **100.0%** | $\ge 80\%$ | **GO** |
| **Porte 3** | **Fact-Checking Statistique** (API Banque Mondiale / Insee) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 4** | **Neutralité & Question Réflexive** (Tuteur sans verdict partisan) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 5** | **Latence Opérationnelle** (P95 de réponse) | **8254.8 ms** | $< 8000$ ms | **NO-GO** |
| **Porte 6** | **Traçabilité & Audit SQLite** (Enregistrements horodatés) | **100.0%** | $= 100\%$ | **GO** |

> **Verdict d'Arbitrage Global :** **NO-GO — Corrections Requises**
> *« La démo finale doit être la conséquence d’un système évalué, pas son substitut. »* (Badr TAJINI)

---

## 2. Métriques Détaillées de Performance
- **Textes argumentatifs évalués :** 15
- **Latence moyenne :** 6538.99 ms
- **Latence P95 :** 8254.77 ms
- **Base de données de journalisation :** `logs_interactions.db` (605 logs enregistrés avec la version v2.1.0-gemma-accessible-catalog)

---

## 3. Détail par Texte Évalué
| ID | Thème | JSON Valide | Ancrage Cité | Piège F001-F015 | Données Factuelles | Neutralité Tuteur | Latence (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| TEST-01 | dette_publique | OUI | OUI | OUI | OUI | OUI | 7959.6 |
| TEST-02 | dette_publique | OUI | OUI | OUI | OUI | OUI | 6813.2 |
| TEST-03 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 6419.7 |
| TEST-04 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 8254.8 |
| TEST-05 | transition_energie | OUI | OUI | OUI | OUI | OUI | 5665.1 |
| TEST-06 | transition_energie | OUI | OUI | OUI | OUI | OUI | 7691.4 |
| TEST-07 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 6365.1 |
| TEST-08 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 7395.1 |
| TEST-09 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 4977.7 |
| TEST-10 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 6209.7 |
| TEST-11 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 5797.4 |
| TEST-12 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 6554.3 |
| TEST-13 | securite_routiere | OUI | OUI | OUI | OUI | OUI | 5869.5 |
| TEST-14 | alimentation | OUI | OUI | OUI | OUI | OUI | 5395.6 |
| TEST-15 | fiscalite_entreprises | OUI | OUI | OUI | OUI | OUI | 6716.6 |
