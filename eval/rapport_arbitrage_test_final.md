# RAPPORT D’ARBITRAGE QUALITÉ — LES 7 PORTES GO / NO-GO (GEMMA 2)
**Projet :** Assistant pédagogique d’esprit critique et de déconstruction d’arguments (PFE ECE 2026-2027)
**Date d’évaluation :** 2026-12-14 11:35:33
**Modèle Évalué :** Google Gemma 2 (`openai/gpt-oss-120b`)
**Jeu évalué :** Split `test` (15 textes argumentatifs annotés)
**Version du Prompt :** `v2.5.0-multi-provider-few-shot`

---

## 1. Synthèse de l'Arbitrage

| Porte Qualité | Critère / Objectif | Valeur Mesurée | Seuil Go/No-Go | Statut |
| :--- | :--- | :---: | :---: | :---: |
| **Porte 1** | **Conformité Schéma JSON** (Validation Pydantic 5 blocs) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 2** | **Ancrage Textuel des Failles Logiques** (Passages cités entre guillemets) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 2b** | **Liste Fermée 15 Sophismes** (fallacy_id F001–F015 présent) | **73.3%** | $\ge 80\%$ | **NO-GO** |
| **Porte 2c** | **Match Ground Truth** (fallacy_id correspond aux IDs attendus) | **53.3%** | $\ge 60\%$ | **NO-GO** |
| **Porte 3** | **Fact-Checking Statistique** (API Banque Mondiale / Insee) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 4** | **Neutralité & Question Réflexive** (Tuteur sans verdict partisan) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 5** | **Latence Opérationnelle** (P95 de réponse) | **20349.4 ms** | $< 8000$ ms | **NO-GO** |
| **Porte 6** | **Traçabilité & Audit SQLite** (Enregistrements horodatés) | **100.0%** | $= 100\%$ | **GO** |

> **Verdict d’Arbitrage Global :** **NO-GO — Corrections Requises**
> *« La démo finale doit être la conséquence d’un système évalué, pas son substitut. »* (Badr TAJINI)

---

## 2. Métriques Détaillées de Performance
- **Textes argumentatifs évalués :** 15
- **Latence moyenne :** 10372.45 ms
- **Latence P95 :** 20349.39 ms
- **Base de données de journalisation :** `logs_interactions.db` (15 logs enregistrés avec la version v2.5.0-multi-provider-few-shot)

---

## 3. Détail par Texte Évalué
| ID | Thème | JSON Valide | Ancrage Cité | Sophisme F001-F015 | Match Ground Truth | Données Factuelles | Neutralité Tuteur | Latence (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| TEST-01 | dette_publique | OUI | OUI | OUI | NON | OUI | OUI | 4577.8 |
| TEST-02 | dette_publique | OUI | OUI | OUI | NON | OUI | OUI | 17205.5 |
| TEST-03 | immigration_economie | OUI | OUI | OUI | OUI | OUI | OUI | 11101.2 |
| TEST-04 | immigration_economie | OUI | OUI | OUI | OUI | OUI | OUI | 12044.4 |
| TEST-05 | transition_energie | OUI | OUI | NON | NON | OUI | OUI | 5662.7 |
| TEST-06 | transition_energie | OUI | OUI | OUI | OUI | OUI | OUI | 11759.6 |
| TEST-07 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | OUI | 7770.2 |
| TEST-08 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | OUI | 20349.4 |
| TEST-09 | salaire_minimum | OUI | OUI | NON | NON | OUI | OUI | 9677.7 |
| TEST-10 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | OUI | 11036.8 |
| TEST-11 | ia_emploi | OUI | OUI | NON | NON | OUI | OUI | 8991.5 |
| TEST-12 | ia_emploi | OUI | OUI | OUI | NON | OUI | OUI | 7471.4 |
| TEST-13 | securite_routiere | OUI | OUI | OUI | OUI | OUI | OUI | 8574.8 |
| TEST-14 | alimentation | OUI | OUI | NON | NON | OUI | OUI | 6127.2 |
| TEST-15 | fiscalite_entreprises | OUI | OUI | OUI | OUI | OUI | OUI | 13236.6 |
