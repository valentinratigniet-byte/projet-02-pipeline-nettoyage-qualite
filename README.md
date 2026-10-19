# Projet 02 — Pipeline de nettoyage & qualité de données

[![CI](https://github.com/valentinratigniet-byte/projet-02-pipeline-nettoyage-qualite/actions/workflows/ci.yml/badge.svg)](https://github.com/valentinratigniet-byte/projet-02-pipeline-nettoyage-qualite/actions/workflows/ci.yml)

> Le nettoyage, c'est **~80 % du travail réel** en data. Ce projet prend un jeu
> public volontairement sale (**NYC 311**), le profile, le nettoie (règles
> justifiées), et **prouve** la fiabilité en sortie via des tests automatisés et un
> rapport qualité **avant/après**.

Données : **NYC 311 Service Requests** (open data), extrait de 50 000 lignes.

🗺️ **[Schéma du dépôt (GitDiagram)](https://gitdiagram.com/valentinratigniet-byte/projet-02-pipeline-nettoyage-qualite)** : vue d'ensemble générée automatiquement à partir du code.

## 🔎 Résultat — avant / après (voir [docs/rapport-qualite.md](docs/rapport-qualite.md))

| Indicateur | Avant | Après |
|---|---:|---:|
| Villes en MAJUSCULES | 46 280 | **0** |
| borough « Unspecified » (placeholder) | 54 | **0** |
| Clôture avant création (anomalie logique) | 17 | **0** |
| Ville manquante | 7,4 % | **0,1 %** |

**8/8 tests de qualité passent** en sortie (unicité, non-nul, dates cohérentes,
casse, placeholders, bornes géo, code postal).

## 🧱 Démarche

```mermaid
flowchart LR
    RAW[("CSV brut<br/>50 000 lignes")] --> PROFIL["Profilage<br/>manquants, casse, doublons"]
    PROFIL --> RULES["Règles de nettoyage<br/>Pandas + SQL"]
    RULES --> TESTS{"8 tests qualité"}
    TESTS -- "8/8 PASS" --> CLEAN[("Donnée fiable<br/>+ resolution_hours")]
    CLEAN --> REPORT["Rapport avant/après"]

    style CLEAN fill:#137A8B,color:#fff
    style RAW fill:#E4A93C,color:#1a1a1a
```

1. **Profilage** du brut : valeurs manquantes, doublons, casse, dates, coordonnées.
2. **Règles de nettoyage** (chacune justifiée) — voir [`src/clean.py`](src/clean.py) :
   typage, trim, casse Title Case, placeholders → NA, imputation ville←borough,
   code postal 5 chiffres, coordonnées bornées à NYC, correction d'anomalies de dates,
   colonne dérivée `resolution_hours`, dédoublonnage.
3. **SQL pour le gros volume** — [`sql/clean.sql`](sql/clean.sql) : mêmes règles en
   base (vue `nyc311.v_clean`), idéal pour profiler/nettoyer en masse.
4. **Tests qualité automatisés** (asserts Pandas) — `run_checks()` dans `src/clean.py`.
5. **Rapport avant/après** généré automatiquement.

Compétences : profilage · nettoyage **SQL + Pandas** · normalisation · détection
d'anomalies · tests de qualité automatisés · documentation.

## 🚀 Reproduire

```bash
pip install -r requirements.txt

# 1. Télécharger l'extrait NYC 311 (API open data, pas d'authentification)
python - <<'PY'
import urllib.request
cols="unique_key,created_date,closed_date,agency,agency_name,complaint_type,descriptor,incident_zip,city,borough,status,latitude,longitude"
url="https://data.cityofnewyork.us/resource/erm2-nwe9.csv?$select="+cols+"&$limit=50000"
urllib.request.urlretrieve(url, "data/nyc311_raw.csv")
PY

# 2. Nettoyer + tester + générer le rapport
python src/run_pipeline.py
```

Variante SQL (nettoyage en base) :
```bash
docker exec -i p07_ecommerce_db psql -U portfolio -d ecommerce < sql/clean.sql
docker exec -i p07_ecommerce_db psql -U portfolio -d ecommerce \
  -c "\copy nyc311.raw FROM 'data/nyc311_raw.csv' CSV HEADER"
# puis interroger nyc311.v_clean
```

## 🗂️ Structure

```
projet-02-pipeline-nettoyage-qualite/
├── README.md
├── requirements.txt
├── src/
│   ├── clean.py          ← module réutilisable : clean() + run_checks()
│   └── run_pipeline.py   ← brut → nettoyé + rapport avant/après
├── sql/
│   └── clean.sql         ← nettoyage en base (vue nyc311.v_clean)
└── docs/
    └── rapport-qualite.md ← rapport avant/après + tests (généré)
```

`src/clean.py` est **importable dans un notebook** (`from clean import clean, run_checks`)
pour une version narrée.

## 📄 Données & licence

**NYC 311 Service Requests** — NYC Open Data (domaine public). Les CSV ne sont pas
versionnés (voir `.gitignore`) ; le script de téléchargement ci-dessus les régénère.

---

*Projet 02 du [Portfolio Data](https://github.com/valentinratigniet-byte). La compétence « 80 % du job » : rendre une
donnée fiable et le prouver.*
