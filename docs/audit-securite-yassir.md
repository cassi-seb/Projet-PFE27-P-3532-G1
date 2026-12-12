# Tests de sécurité du prototype

Yassir Mousmahi, Cybersécurité — PFE27-P-3532  
Essais réalisés le 12 décembre 2026 sur une copie locale du prototype sous WSL.

## Test 1 — Conservation du texte saisi

**Manipulation.** Dans l’interface en mode local, j’ai analysé le texte fictif « TEMOINBLEU. Soit on ferme la bibliothèque, soit les étudiants échoueront. » L’assistant a identifié un faux dilemme (F007). J’ai ensuite ouvert le journal SQLite.

**Résultat observé.** La colonne « Extrait » contient encore le mot « TEMOINBLEU » après l’analyse. La ligne affiche un statut JSON valide et une latence de 1,8 ms pour cette requête. Le journal conserve donc un extrait de la saisie.

**Critère de réussite après correction.** L’analyse s’affiche et le journal conserve le statut JSON et la latence. Un nouveau mot repère ne figure plus dans le contenu de la base de test.

![Journal SQLite avec l’extrait fictif TEMOINBLEU](audit-securite-yassir/journal-sqlite.webp)

## Test 2 — Rejet d’une réponse incomplète

**Manipulation.** J’ai soumis au validateur Pydantic une réponse contenant uniquement le champ de l’idée principale.

**Résultat observé.** Le validateur a renvoyé une erreur et signalé quatre champs obligatoires manquants. Le rejet de cette réponse incomplète correspond au résultat attendu pour le contrôle du format.

![Erreur de validation Pydantic signalant quatre champs manquants](audit-securite-yassir/validation-pydantic.webp)

## Vérification après correction

Le test de non-conservation reste à refaire lorsque la journalisation aura été modifiée. Le nouvel essai utilisera un texte fictif contenant « TEMOINVERT » afin de distinguer la saisie testée des essais précédents.
