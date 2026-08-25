# Rapport qualité — NYC 311 (avant / après)

Extrait de 50,000 lignes. Généré par `src/run_pipeline.py`.

## Indicateurs qualité

| Indicateur | Avant | Après |
|---|---:|---:|
| Lignes | 50000 | 50000 |
| Villes en MAJUSCULES | 46621 | 0 |
| borough 'Unspecified' | 51 | 0 |
| Clôture avant création | 36 | 0 |
| Coordonnées hors NYC | 0 | 0 |
| city manquante (%) | 6.8 | 0.1 |
| lignes dupliquées | 0 | 0 |

## Tests de qualité automatisés (sortie)

| Test | Résultat | Détail |
|---|:--:|---|
| unique_key non nul | ✅ |  |
| unique_key unique | ✅ |  |
| created_date valide (non nulle) | ✅ |  |
| aucune clôture avant création | ✅ | 0 anomalies |
| city en Title Case (pas de MAJUSCULES) | ✅ | 0 en majuscules |
| borough sans placeholder 'Unspecified' | ✅ |  |
| latitude dans les bornes NYC ou nulle | ✅ |  |
| code postal à 5 chiffres ou nul | ✅ |  |

**8/8 tests passent.**