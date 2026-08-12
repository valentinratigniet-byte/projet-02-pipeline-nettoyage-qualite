-- =====================================================================
-- Nettoyage NYC 311 côté base (SQL) — pour le gros volume.
-- Même logique que le module Pandas : le SQL est idéal pour profiler et
-- nettoyer en masse, Pandas pour le fin. Chargement brut en TEXT puis vue propre.
-- =====================================================================
CREATE SCHEMA IF NOT EXISTS nyc311;

DROP TABLE IF EXISTS nyc311.raw CASCADE;
CREATE TABLE nyc311.raw (
    unique_key text, created_date text, closed_date text,
    agency text, agency_name text, complaint_type text, descriptor text,
    incident_zip text, city text, borough text, status text,
    latitude text, longitude text
);
-- Chargement : \copy nyc311.raw FROM 'data/nyc311_raw.csv' CSV HEADER  (voir README)

-- Vue nettoyée : règles appliquées en SQL sur l'ensemble du volume.
CREATE OR REPLACE VIEW nyc311.v_clean AS
SELECT
    unique_key,
    NULLIF(created_date, '')::timestamp                                   AS created_date,
    -- anomalie logique : clôture avant création -> NULL
    CASE WHEN NULLIF(closed_date, '')::timestamp
              >= NULLIF(created_date, '')::timestamp
         THEN NULLIF(closed_date, '')::timestamp END                     AS closed_date,
    trim(agency)          AS agency,
    trim(agency_name)     AS agency_name,
    trim(complaint_type)  AS complaint_type,
    trim(descriptor)      AS descriptor,
    -- code postal : 5 chiffres valides sinon NULL
    substring(incident_zip from '^\d{5}')                                AS incident_zip,
    -- casse normalisée + ville manquante repliée sur le borough
    COALESCE(initcap(NULLIF(trim(city), '')),
             initcap(NULLIF(trim(borough), 'Unspecified')))              AS city,
    -- placeholder 'Unspecified' traité comme manquant
    initcap(NULLIF(trim(borough), 'Unspecified'))                        AS borough,
    trim(status)          AS status,
    -- coordonnées hors NYC -> NULL
    CASE WHEN NULLIF(latitude, '')::numeric BETWEEN 40.4 AND 41.0
         THEN NULLIF(latitude, '')::numeric END                         AS latitude,
    CASE WHEN NULLIF(longitude, '')::numeric BETWEEN -74.3 AND -73.6
         THEN NULLIF(longitude, '')::numeric END                        AS longitude
FROM nyc311.raw;

-- --- Profilage rapide (avant/après) ---
-- Avant : SELECT count(*) FILTER (WHERE city = upper(city)) AS villes_majuscules,
--                count(*) FILTER (WHERE borough='Unspecified') AS unspecified FROM nyc311.raw;
-- Après : SELECT count(*) FILTER (WHERE city = upper(city)) FROM nyc311.v_clean;  -- doit être 0
