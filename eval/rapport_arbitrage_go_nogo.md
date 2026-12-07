# RAPPORT D’ARBITRAGE QUALITÉ — LES 7 PORTES GO / NO-GO (GEMMA 2)
**Projet :** Assistant pédagogique d’esprit critique et de déconstruction d’arguments (PFE ECE 2026-2027)
**Date d’évaluation :** 2026-12-07 22:54:53
**Modèle Évalué :** Google Gemma 2 (`gemma2-9b-it`)
**Jeu évalué :** Split `dev` (30 textes argumentatifs annotés)
**Version du Prompt :** `v2.1.0-gemma-accessible-catalog`

---

## 1. Synthèse de l’Arbitrage

| Porte Qualité | Critère / Objectif | Valeur Mesurée | Seuil Go/No-Go | Statut |
| :--- | :--- | :---: | :---: | :---: |
| **Porte 1** | **Conformité Schéma JSON** (Validation Pydantic 5 blocs) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 2** | **Ancrage Textuel des Failles Logiques** (Passages cités entre guillemets) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 2b** | **Liste Fermée 15 Pièges d'Argumentation** (fallacy_id F001–F015 présent) | **86.7%** | $\ge 80\%$ | **GO** |
| **Porte 3** | **Fact-Checking Statistique** (API Banque Mondiale / Insee) | **100.0%** | $\ge 90\%$ | **GO** |
| **Porte 4** | **Neutralité & Question Réflexive** (Tuteur sans verdict partisan) | **100.0%** | $\ge 95\%$ | **GO** |
| **Porte 5** | **Latence Opérationnelle** (P95 de réponse) | **207.9 ms** | $< 8000$ ms | **GO** |
| **Porte 6** | **Traçabilité & Audit SQLite** (Enregistrements horodatés) | **100.0%** | $= 100\%$ | **GO** |

> **Verdict d'Arbitrage Global :** **GO — Système Validé pour Déploiement**
> *« La démo finale doit être la conséquence d’un système évalué, pas son substitut. »* (Badr TAJINI)

---

## 2. Métriques Détaillées de Performance
- **Textes argumentatifs évalués :** 30
- **Latence moyenne :** 21.31 ms
- **Latence P95 :** 207.91 ms
- **Base de données de journalisation :** `logs_interactions.db` (186 logs enregistrés avec la version v2.1.0-gemma-accessible-catalog)

---

## 3. Détail par Texte Évalué
| ID | Thème | JSON Valide | Ancrage Cité | Piège F001-F015 | Données Factuelles | Neutralité Tuteur | Latence (ms) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| DEV-01 | economie | OUI | OUI | OUI | OUI | OUI | 207.9 |
| DEV-02 | economie | OUI | OUI | OUI | OUI | OUI | 0.5 |
| DEV-03 | ecologie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-04 | societe | OUI | OUI | OUI | OUI | OUI | 0.7 |
| DEV-05 | politique | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-06 | technologie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-07 | sante | OUI | OUI | OUI | OUI | OUI | 0.7 |
| DEV-08 | economie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-09 | societe | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-10 | education | OUI | OUI | OUI | OUI | OUI | 0.5 |
| DEV-11 | energie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-12 | energie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-13 | urbanisme | OUI | OUI | OUI | OUI | OUI | 0.6 |
| DEV-14 | fiscalite | OUI | OUI | OUI | OUI | OUI | 61.5 |
| DEV-15 | politique | OUI | OUI | OUI | OUI | OUI | 294.2 |
| DEV-16 | numerique | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-17 | travail | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-18 | travail | OUI | OUI | NON | OUI | OUI | 64.2 |
| DEV-19 | ecologie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-20 | ecologie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-21 | logement | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-22 | logement | OUI | OUI | OUI | OUI | OUI | 0.7 |
| DEV-23 | sante | OUI | OUI | NON | OUI | OUI | 0.3 |
| DEV-24 | justice | OUI | OUI | OUI | OUI | OUI | 0.3 |
| DEV-25 | justice | OUI | OUI | NON | OUI | OUI | 0.6 |
| DEV-26 | culture | OUI | OUI | OUI | OUI | OUI | 0.3 |
| DEV-27 | culture | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-28 | transports | OUI | OUI | NON | OUI | OUI | 0.4 |
| DEV-29 | democratie | OUI | OUI | OUI | OUI | OUI | 0.4 |
| DEV-30 | democratie | OUI | OUI | OUI | OUI | OUI | 0.3 |
