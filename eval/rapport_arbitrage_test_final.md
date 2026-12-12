# RAPPORT D’ARBITRAGE QUALITÉ — LES 7 PORTES GO / NO-GO (GEMMA 2)
**Projet :** Assistant pédagogique d’esprit critique et de déconstruction d’arguments (PFE ECE 2026-2027)
**Date d’évaluation :** 2026-12-12 14:50:27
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
| **Porte 5** | **Latence Opérationnelle** (P95 de réponse) | **105.6 ms** | $< 8000$ ms | **GO** |
| **Porte 6** | **Traçabilité & Audit SQLite** (Enregistrements horodatés) | **100.0%** | $= 100\%$ | **GO** |

> **Verdict d'Arbitrage Global :** **GO — Système Validé pour Déploiement**
> *« La démo finale doit être la conséquence d’un système évalué, pas son substitut. »* (Badr TAJINI)

---

## 2. Métriques Détaillées de Performance
- **Textes argumentatifs évalués :** 15
- **Latence moyenne :** 34.08 ms
- **Latence P95 :** 105.61 ms
- **Base de données de journalisation :** `logs_interactions.db` (446 logs enregistrés avec la version v2.1.0-gemma-accessible-catalog)

---

## 3. Détail par Texte Évalué
| ID | Thème | JSON Valide | Ancrage Cité | Piège F001-F015 | Données Factuelles | Neutralité Tuteur | Latence (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| TEST-01 | dette_publique | OUI | OUI | OUI | OUI | OUI | 105.6 |
| TEST-02 | dette_publique | OUI | OUI | OUI | OUI | OUI | 80.6 |
| TEST-03 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 0.8 |
| TEST-04 | immigration_economie | OUI | OUI | OUI | OUI | OUI | 0.6 |
| TEST-05 | transition_energie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| TEST-06 | transition_energie | OUI | OUI | OUI | OUI | OUI | 84.0 |
| TEST-07 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 0.5 |
| TEST-08 | reforme_retraites | OUI | OUI | OUI | OUI | OUI | 1.7 |
| TEST-09 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 79.8 |
| TEST-10 | salaire_minimum | OUI | OUI | OUI | OUI | OUI | 0.4 |
| TEST-11 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 0.4 |
| TEST-12 | ia_emploi | OUI | OUI | OUI | OUI | OUI | 81.9 |
| TEST-13 | securite_routiere | OUI | OUI | OUI | OUI | OUI | 2.4 |
| TEST-14 | alimentation | OUI | OUI | OUI | OUI | OUI | 0.6 |
| TEST-15 | fiscalite_entreprises | OUI | OUI | OUI | OUI | OUI | 71.4 |
