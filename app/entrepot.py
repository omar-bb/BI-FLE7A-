from contextlib import closing

import pandas as pd
import pyodbc
import streamlit as st


CONNEXION = (
    "Driver={ODBC Driver 18 for SQL Server};"
    "Server=localhost;Database=BI_AGRI_DW;Trusted_Connection=yes;"
    "Encrypt=yes;TrustServerCertificate=yes;"
)

CHAMPS_COMMUNS = ("id_lot", "date", "campagne", "bloc")

# Chaque requête conserve le grain de sa table de faits.
FAITS = {
    "irrigation": (
        "FACT_IRRIGATION", {},
        ("aspersion_l_m2", "goutte_a_goutte_l_m2"),
    ),
    "meteo": (
        "FACT_METEO", {},
        ("temperature_moyenne_c", "humidite_relative_moyenne_pct"),
    ),
    "rendement": (
        "FACT_RENDEMENT", {"modalite": "m.code_modalite", "culture": "c.code_culture"},
        ("rendement_commercialisable_kg_m2", "rendement_non_commercialisable_kg_m2", "residus_kg_m2"),
    ),
    "fertilisation": (
        "FACT_FERTILISATION", {"engrais": "e.code_engrais"},
        ("dose_kg_ha", "cout_intrant_eur_m2", "cout_main_oeuvre_eur_m2"),
    ),
    "maladies": (
        "FACT_OBSERVATION_MALADIE", {
            "fichier_source": "f.fichier_source", "modalite": "m.code_modalite",
            "code_indicateur": "s.code_indicateur", "indicateur": "s.libelle_indicateur",
            "type_mesure": "s.type_mesure",
        },
        ("valeur",),
    ),
}

JOINTURES = {
    "rendement": """
        JOIN dw.DIM_MODALITE AS m ON m.id_modalite = f.id_modalite
        JOIN dw.DIM_CULTURE AS c ON c.id_culture = f.id_culture
    """,
    "fertilisation": "JOIN dw.DIM_ENGRAIS AS e ON e.id_engrais = f.id_engrais",
    "maladies": """
        JOIN dw.DIM_MODALITE AS m ON m.id_modalite = f.id_modalite
        JOIN dw.DIM_MALADIE AS s ON s.id_maladie = f.id_maladie
    """,
}


def lire_table(curseur, requete):
    curseur.execute(requete)
    colonnes = [colonne[0] for colonne in curseur.description]
    return pd.DataFrame.from_records((tuple(ligne) for ligne in curseur), columns=colonnes)


def table_existe(curseur, nom):
    curseur.execute("SELECT OBJECT_ID(?, N'U')", (nom,))
    return curseur.fetchone()[0] is not None


def connexion_sql():
    return closing(pyodbc.connect(CONNEXION, timeout=5, autocommit=True))


@st.cache_data(ttl=60)
def lire_historique():
    historique = {}
    with connexion_sql() as connexion, closing(connexion.cursor()) as curseur:
        for cle, (table, contexte, mesures) in FAITS.items():
            if not table_existe(curseur, f"dw.{table}"):
                historique[cle] = pd.DataFrame(columns=[*CHAMPS_COMMUNS, *contexte, *mesures])
                continue
            champs = [f"{colonne} AS {alias}" for alias, colonne in contexte.items()]
            champs.extend(f"f.{mesure}" for mesure in mesures)
            donnees = lire_table(curseur, f"""
                SELECT f.id_lot, t.date_complete AS [date], t.annee AS campagne,
                       u.code_bloc AS bloc, {', '.join(champs)}
                FROM dw.{table} AS f
                JOIN dw.DIM_TEMPS AS t ON t.id_temps = f.id_temps
                JOIN dw.DIM_UNITE_SUIVI AS u ON u.id_unite_suivi = f.id_unite_suivi
                {JOINTURES.get(cle, '')}
                WHERE u.code_station = N'ALENYA'
            """)
            donnees["date"] = pd.to_datetime(donnees["date"])
            for mesure in mesures:
                donnees[mesure] = pd.to_numeric(donnees[mesure])
            historique[cle] = donnees
    return historique


@st.cache_data(ttl=60)
def lire_previsions_rendement():
    mesures = (
        "rendement_prevu_t_ha", "rendement_reel_t_ha", "erreur_abs_t_ha",
        "borne_basse_t_ha", "borne_haute_t_ha", "dans_intervalle",
    )
    with connexion_sql() as connexion, closing(connexion.cursor()) as curseur:
        if not table_existe(curseur, "dw.FACT_PREVISION_RENDEMENT"):
            return pd.DataFrame(columns=[*CHAMPS_COMMUNS, "modalite", "culture", "version_modele", "k_recoltes", *mesures])
        donnees = lire_table(curseur, """
            SELECT f.id_lot, t.date_complete AS [date], f.campagne_cible AS campagne,
                   u.code_bloc AS bloc, m.code_modalite AS modalite, c.code_culture AS culture,
                   f.version_modele, f.k_recoltes, f.rendement_prevu_t_ha, f.rendement_reel_t_ha,
                   f.erreur_abs_t_ha, f.borne_basse_t_ha, f.borne_haute_t_ha, f.dans_intervalle
            FROM dw.FACT_PREVISION_RENDEMENT AS f
            JOIN dw.DIM_TEMPS AS t ON t.id_temps = f.id_temps_prevision
            JOIN dw.DIM_UNITE_SUIVI AS u ON u.id_unite_suivi = f.id_unite_suivi
            JOIN dw.DIM_MODALITE AS m ON m.id_modalite = f.id_modalite
            JOIN dw.DIM_CULTURE AS c ON c.id_culture = f.id_culture
            WHERE u.code_station = N'ALENYA' AND c.code_culture = N'sweet_pepper'
        """)
    donnees["date"] = pd.to_datetime(donnees["date"])
    for mesure in mesures:
        donnees[mesure] = pd.to_numeric(donnees[mesure])
    return donnees
