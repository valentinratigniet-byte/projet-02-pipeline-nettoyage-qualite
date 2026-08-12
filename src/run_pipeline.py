"""
Pipeline complet : brut -> profil "avant" -> nettoyage -> profil "après" +
tests qualité -> écrit le CSV propre et le rapport qualité (docs/rapport-qualite.md).

Usage : python src/run_pipeline.py
"""
from pathlib import Path
import pandas as pd

from clean import clean, run_checks, NYC_LAT

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "nyc311_raw.csv"
CLEAN = ROOT / "data" / "nyc311_clean.csv"
REPORT = ROOT / "docs" / "rapport-qualite.md"


def profile(df: pd.DataFrame) -> dict:
    """Quelques indicateurs qualité mesurables sur un état du dataset."""
    lat = pd.to_numeric(df["latitude"], errors="coerce")
    created = pd.to_datetime(df["created_date"], errors="coerce")
    closed = pd.to_datetime(df["closed_date"], errors="coerce")
    city = df["city"].astype("string")
    return {
        "Lignes": len(df),
        "Villes en MAJUSCULES": int(city.dropna().str.isupper().sum()),
        "borough 'Unspecified'": int(df["borough"].astype("string").eq("Unspecified").sum()),
        "Clôture avant création": int((closed < created).sum()),
        "Coordonnées hors NYC": int((~lat.between(*NYC_LAT) & lat.notna()).sum()),
        "city manquante (%)": round(city.isna().mean() * 100, 1),
        "lignes dupliquées": int(df.duplicated().sum()),
    }


def main() -> None:
    raw = pd.read_csv(RAW, dtype=str)
    before = profile(raw)

    cleaned = clean(raw)
    after = profile(cleaned)
    checks = run_checks(cleaned)

    cleaned.to_csv(CLEAN, index=False, encoding="utf-8")

    # --- Rapport Markdown avant/après ---
    lines = ["# Rapport qualité — NYC 311 (avant / après)\n",
             f"Extrait de {before['Lignes']:,} lignes. Généré par `src/run_pipeline.py`.\n",
             "## Indicateurs qualité\n",
             "| Indicateur | Avant | Après |", "|---|---:|---:|"]
    for k in before:
        lines.append(f"| {k} | {before[k]} | {after[k]} |")

    lines += ["\n## Tests de qualité automatisés (sortie)\n",
              "| Test | Résultat | Détail |", "|---|:--:|---|"]
    for name, ok, detail in checks:
        lines.append(f"| {name} | {'✅' if ok else '❌'} | {detail} |")

    passed = sum(1 for _, ok, _ in checks if ok)
    lines.append(f"\n**{passed}/{len(checks)} tests passent.**")
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    print(f"Nettoyé -> {CLEAN.name} ({len(cleaned):,} lignes)")
    print(f"Rapport -> {REPORT.name}")
    print(f"Tests qualité : {passed}/{len(checks)} OK")
    for name, ok, detail in checks:
        print(f"  {'OK ' if ok else 'ECHEC'} {name} {('- '+detail) if detail else ''}")


if __name__ == "__main__":
    main()
