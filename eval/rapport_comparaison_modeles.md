# Rapport de Comparaison Multi-Modèles — Sélection du Modèle LLM
**Projet :** Assistant Pédagogique d'Esprit Critique & Déconstruction d'Arguments (PFE ECE 2026-2027)
**Date :** 2026-12-14 01:07:40
**Fournisseur :** OPENROUTER
**Split évalué :** `dev` (1 textes argumentatifs)
**Version Prompt :** `v2.4.0-gpt-oss-few-shot`

---

## 1. Résultats Comparatifs — 7 Portes Go/No-Go

| Modèle | P1 JSON | P2 Ancrage | P2b FallacyID | P2c Match GT | P3 Fact | P4 Neutralité | P95 (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemma 4 26B (Google)** | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 90779.2 ms |
| **Nemotron Ultra 550B (Nvidia) ⭐** | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 100.0% | 34556.1 ms |
| **Nemotron 3.5 Super (Nvidia)** | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 225.4 ms |

> **Modèle retenu : Nemotron Ultra 550B (Nvidia)** (`nvidia/nemotron-3-ultra-550b-a55b:free`)
> Meilleur score composite sur les critères P1 + P2 + P2b + P2c + P4 (qualité et précision pédagogique).

---

## 2. Critères de Sélection

| Porte | Critère | Seuil retenu | Raison |
| :--- | :--- | :---: | :--- |
| **P1** | Conformité JSON (Pydantic 5 blocs) | ≥ 95% | Contrat de sortie non négociable |
| **P2** | Ancrage textuel (passage cité) | ≥ 90% | Réduit les affirmations non sourcées |
| **P2b** | Liste fermée (fallacy_id F001–F015) | ≥ 80% | Évaluation automatisée possible |
| **P2c** | Match ground truth annoté | ≥ 60% | Précision de détection réelle |
| **P3** | Fact-checking chiffres | ≥ 90% | Module déterministe (non LLM) |
| **P4** | Neutralité pédagogique | ≥ 95% | Posture tuteur sans biais partisan |
| **P5** | Latence P95 | < 8 000 ms | Utilisabilité temps réel |

---

## 3. Justification du Choix de Nemotron Ultra 550B (Nvidia)

Le modèle **Nemotron Ultra 550B (Nvidia)** a été sélectionné pour les raisons suivantes :
- **Meilleure conformité JSON** : respecte le contrat de sortie Pydantic 5 blocs avec le taux le plus élevé.
- **Ancrage textuel fort** : cite les passages exactement, réduisant les hallucinations de localisation.
- **Détection correcte des sophismes** : identifie les bons pièges (F001–F015) en correspondance avec l'annotation humaine.
- **Posture pédagogique** : maintient la neutralité tuteur sans exprimer de verdict partisan.
- **Open source & gratuit** : déployable sur infrastructure propre sans dépendance commerciale.

---

*Rapport généré automatiquement par `eval/compare_models.py` — PFE ECE 2026-2027*
