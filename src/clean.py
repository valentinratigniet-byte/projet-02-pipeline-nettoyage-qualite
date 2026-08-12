"""
Module de nettoyage réutilisable — NYC 311.
Chaque règle est isolée et justifiée. `clean(df)` applique tout le pipeline ;
`run_checks(df)` vérifie la qualité en sortie (asserts). Rejouable sur tout
extrait 311 partageant le même schéma.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

# Bornes géographiques de New York (rejet des coordonnées aberrantes)
NYC_LAT = (40.40, 41.00)
NYC_LON = (-74.30, -73.60)

TEXT_COLS = ["agency", "agency_name", "complaint_type", "descriptor",
             "city", "borough", "status"]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Applique toutes les règles de nettoyage et renvoie une copie propre."""
    df = df.copy()

    # 1. Typage explicite (ne jamais faire confiance aux types inférés)
    df["unique_key"] = df["unique_key"].astype("string")
    for c in ["created_date", "closed_date"]:
        df[c] = pd.to_datetime(df[c], errors="coerce")
    for c in ["latitude", "longitude"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # 2. Nettoyage des chaînes : trim des espaces parasites
    for c in TEXT_COLS:
        df[c] = df[c].astype("string").str.strip()

    # 3. Normalisation de casse : villes en MAJUSCULES -> Title Case
    df["city"] = df["city"].str.title()
    df["borough"] = df["borough"].str.title()

    # 4. Placeholders traités comme manquants ("Unspecified" n'est pas une valeur)
    df["borough"] = df["borough"].replace({"Unspecified": pd.NA})

    # 5. Imputation légère : ville manquante -> borough si disponible
    df["city"] = df["city"].fillna(df["borough"])

    # 6. Code postal : garder 5 chiffres valides, sinon NA
    df["incident_zip"] = df["incident_zip"].astype("string").str.extract(r"(\d{5})")[0]

    # 7. Coordonnées hors NYC -> NA (aberrations géographiques)
    df.loc[~df["latitude"].between(*NYC_LAT), "latitude"] = np.nan
    df.loc[~df["longitude"].between(*NYC_LON), "longitude"] = np.nan

    # 8. Anomalie logique : clôture avant création -> date de clôture invalide
    invalid_close = df["closed_date"] < df["created_date"]
    df.loc[invalid_close, "closed_date"] = pd.NaT

    # 9. Colonne dérivée : délai de résolution en heures (utile à l'analyse)
    df["resolution_hours"] = (
        (df["closed_date"] - df["created_date"]).dt.total_seconds() / 3600
    ).round(1)

    # 10. Suppression des lignes strictement dupliquées
    df = df.drop_duplicates().reset_index(drop=True)

    return df


def run_checks(df: pd.DataFrame) -> list[tuple[str, bool, str]]:
    """Tests de qualité automatisés. Renvoie [(nom, passé, détail)]."""
    out: list[tuple[str, bool, str]] = []

    def chk(name: str, ok: bool, detail: str = "") -> None:
        out.append((name, bool(ok), detail))

    chk("unique_key non nul", df["unique_key"].notna().all())
    chk("unique_key unique", not df["unique_key"].duplicated().any())
    chk("created_date valide (non nulle)", df["created_date"].notna().all())
    n_anom = int((df["closed_date"] < df["created_date"]).sum())
    chk("aucune clôture avant création", n_anom == 0, f"{n_anom} anomalies")
    n_upper = int(df["city"].dropna().str.isupper().sum())
    chk("city en Title Case (pas de MAJUSCULES)", n_upper == 0, f"{n_upper} en majuscules")
    n_unspec = int(df["borough"].fillna("").str.contains("Unspecified").sum())
    chk("borough sans placeholder 'Unspecified'", n_unspec == 0)
    lat = df["latitude"].dropna()
    chk("latitude dans les bornes NYC ou nulle", lat.between(*NYC_LAT).all())
    zip_ok = df["incident_zip"].dropna().str.match(r"^\d{5}$").all()
    chk("code postal à 5 chiffres ou nul", bool(zip_ok))
    return out
