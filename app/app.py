from contextlib import closing

import pandas as pd
import pyodbc
import streamlit as st

from analyses import (
    afficher_fertilisation,
    afficher_irrigation,
    afficher_maladies,
    afficher_mesure,
    afficher_rendement,
    afficher_vue_ensemble,
)
from audit_pesticides import CHAMPS_CONTROLE, CLES_SOURCE, auditer_registre, bilan_blocs, exporter_controles
from entrepot import connexion_sql, lire_historique, lire_previsions_rendement, lire_table, table_existe
from previsions import afficher_previsions_rendement


REQUETE_TRAITEMENTS = """
SELECT f.id_lot, f.id_ligne_brute, t.date_complete AS date_application, t.annee AS campagne,
       u.code_bloc AS bloc, c.code_culture AS culture, p.code_produit AS produit,
       f.cible, f.quantite_source, f.unite_source, f.dose_kg_ha,
       f.cout_intrant_eur_m2, f.cout_main_oeuvre_eur_m2, {fiche} AS fiche_ephy
FROM dw.FACT_TRAITEMENT AS f
JOIN dw.DIM_TEMPS AS t ON t.id_temps = f.id_temps
JOIN dw.DIM_UNITE_SUIVI AS u ON u.id_unite_suivi = f.id_unite_suivi
JOIN dw.DIM_CULTURE AS c ON c.id_culture = f.id_culture
JOIN dw.DIM_PESTICIDE AS p ON p.id_pesticide = f.id_pesticide
{jointure_fiche}
WHERE u.code_station = N'ALENYA'
"""

REQUETE_REGISTRE = """
SELECT id_lot, id_ligne_brute, [DATE] AS date_brute, [BLOCK] AS bloc_brut,
       CROP AS culture_brute, [INPUT] AS produit_brut, AMOUNT AS dose_brute,
       AMOUNT_UNIT AS unite_brute
FROM stg.PratiquesBrutes
WHERE INTERVENTION = N'pesticide_application'
"""

SAISONS = {
    12: "Hiver", 1: "Hiver", 2: "Hiver",
    3: "Printemps", 4: "Printemps", 5: "Printemps",
    6: "Été", 7: "Été", 8: "Été",
    9: "Automne", 10: "Automne", 11: "Automne",
}
STATUTS = {"CONFORME": "Conforme", "NON_CONFORME": "Non conforme", "NON_EVALUABLE": "Non évaluable"}


@st.cache_data(ttl=60)
def lire_donnees():
    colonnes_controles = CLES_SOURCE + CHAMPS_CONTROLE
    with connexion_sql() as connexion:
        with closing(connexion.cursor()) as curseur:
            registre = lire_table(curseur, REQUETE_REGISTRE)
            if table_existe(curseur, "dw.REF_FICHE_EPHY"):
                requete = REQUETE_TRAITEMENTS.format(
                    fiche="ep.fiche_ephy",
                    jointure_fiche="LEFT JOIN dw.REF_FICHE_EPHY AS ep ON ep.id_pesticide = p.id_pesticide",
                )
            else:
                requete = REQUETE_TRAITEMENTS.format(fiche="CAST(NULL AS nvarchar(2048))", jointure_fiche="")
            traitements = lire_table(curseur, requete)
            if table_existe(curseur, "dw.FACT_CONTROLE_TRAITEMENT"):
                controles = lire_table(
                    curseur, f"SELECT {', '.join(colonnes_controles)} FROM dw.FACT_CONTROLE_TRAITEMENT"
                )
            else:
                controles = pd.DataFrame(columns=colonnes_controles)

    traitements["date_application"] = pd.to_datetime(traitements["date_application"])
    traitements["saison"] = traitements["date_application"].dt.month.map(SAISONS)
    for colonne in (
        "quantite_source",
        "dose_kg_ha",
        "cout_intrant_eur_m2",
        "cout_main_oeuvre_eur_m2",
    ):
        traitements[colonne] = pd.to_numeric(traitements[colonne])
    return registre, traitements, controles


def afficher_usage(traitements_du_lot):
    selection = traitements_du_lot
    filtres = {
        "produit": "Produits", "culture": "Cultures", "saison": "Saisons",
    }
    for (colonne, libelle), emplacement in zip(filtres.items(), st.columns(len(filtres))):
        valeurs = emplacement.multiselect(libelle, sorted(traitements_du_lot[colonne].dropna().unique()))
        if valeurs:
            selection = selection.loc[selection[colonne].isin(valeurs)]

    if selection.empty:
        st.info("Aucune application chargée pour cette sélection.")
        return

    applications, diversite, dose, cout = st.columns(4)
    applications.metric("Applications chargées", len(selection))
    diversite.metric("Produits utilisés", selection["produit"].nunique())
    dose.metric(
        "Dose massique moyenne",
        afficher_mesure(selection["dose_kg_ha"].mean(), 2, "kg/ha"),
        help="Moyenne des lignes avec une dose en kg/ha. Les doses en longueur restent dans le détail.",
    )
    cout.metric(
        "Coût intrant moyen",
        afficher_mesure(selection["cout_intrant_eur_m2"].mean(), 6, "€/m²"),
    )

    par_produit = selection.groupby("produit").size().reset_index(name="applications")
    par_campagne = selection.groupby("campagne").size().reset_index(name="applications")
    par_campagne["campagne"] = par_campagne["campagne"].astype(str)
    graphique_produits, graphique_campagnes = st.columns(2)
    with graphique_produits:
        st.subheader("Applications par produit")
        st.bar_chart(
            par_produit,
            x="produit",
            y="applications",
            horizontal=True,
            color="#237B62",
            height=260,
        )
    with graphique_campagnes:
        st.subheader("Applications par campagne")
        st.bar_chart(par_campagne, x="campagne", y="applications", color="#237B62", height=260)

    st.subheader("Applications par culture, bloc et saison")
    effectifs = selection.groupby(["culture", "bloc", "saison"]).size().reset_index(name="applications")
    st.dataframe(effectifs, hide_index=True)

    st.subheader("Doses et coûts par application")
    detail = selection.drop(columns=CLES_SOURCE + ["campagne", "fiche_ephy"]).sort_values(
        ["date_application", "bloc", "produit"]
    )
    st.dataframe(
        detail,
        hide_index=True,
        column_config={
            "date_application": st.column_config.DateColumn("Date", format="DD/MM/YYYY"),
            "bloc": "Bloc",
            "culture": "Culture",
            "produit": "Produit",
            "cible": "Cible",
            "quantite_source": "Dose d’origine",
            "unite_source": "Unité d’origine",
            "dose_kg_ha": "Dose en kg/ha",
            "cout_intrant_eur_m2": st.column_config.NumberColumn("Intrant (€/m²)", format="%.6f"),
            "cout_main_oeuvre_eur_m2": st.column_config.NumberColumn(
                "Main-d’œuvre (€/m²)", format="%.6f"
            ),
        },
    )


def ratio(numerateur, denominateur):
    if denominateur == 0:
        return "Non évaluable"
    pourcentage = afficher_mesure(100 * numerateur / denominateur, 1, "%")
    return f"{pourcentage} ({numerateur}/{denominateur})"


def afficher_qualite(audit):
    st.caption("Ces indicateurs portent sur toutes les applications enregistrées dans le lot sélectionné.")
    completude, tracabilite = st.columns(2)
    completude.metric("Complétude du registre", ratio(audit["complet"].sum(), len(audit)))
    tracabilite.metric("Traçabilité des applications enregistrées", ratio(audit["tracable"].sum(), len(audit)))
    st.caption("Champs contrôlés · date, bloc, culture, produit, quantité et unité d’origine.")
    lignes = audit[["id_ligne_brute", "date_brute", "bloc_brut", "produit_brut", "complet", "tracable"]]
    st.dataframe(lignes.sort_values("id_ligne_brute"), hide_index=True)


def afficher_conformite(audit):
    evaluees = int(audit["statut"].ne("NON_EVALUABLE").sum())
    conformes = int(audit["statut"].eq("CONFORME").sum())
    blocs = bilan_blocs(audit)
    blocs_conformes = int(blocs["statut"].eq("CONFORME").sum())
    blocs_evalues = int(blocs["statut"].ne("NON_EVALUABLE").sum())
    denominateur_blocs = len(blocs) if blocs_evalues and audit["bloc_brut"].notna().all() else 0

    statut_t, statut_b, couverture = st.columns(3)
    statut_t.metric("Conformité des applications évaluées", ratio(conformes, evaluees))
    statut_b.metric("Blocs confirmés conformes", ratio(blocs_conformes, denominateur_blocs))
    couverture.metric("Applications évaluées", f"{evaluees}/{len(audit)}")
    st.caption(f"Blocs avec un verdict · {blocs_evalues}/{len(blocs)}. Périmètre · lot sélectionné.")
    if evaluees == 0:
        st.info("Les verdicts historiques sont à documenter avant de calculer les taux de conformité.")

    blocs["statut"] = blocs["statut"].map(STATUTS)
    st.dataframe(blocs, hide_index=True)
    st.dataframe(
        audit[["id_ligne_brute", "date_brute", "bloc_brut", "produit_brut", "fiche_ephy"] + CHAMPS_CONTROLE]
        .assign(statut=audit["statut"].map(STATUTS))
        .sort_values("id_ligne_brute"),
        hide_index=True,
        column_config={"fiche_ephy": st.column_config.LinkColumn("Fiche E-Phy", display_text="Consulter")},
    )
    st.download_button(
        "Télécharger la grille de contrôle",
        exporter_controles(audit),
        file_name="controles_pesticides.csv",
        mime="text/csv",
        disabled=not audit["tracable"].any(),
    )
    st.caption(
        "Les fiches E-Phy aident à identifier les produits. Les verdicts s’appuient sur les "
        "[décisions ANSES](https://www.anses.fr/fr/decisions) applicables à la date du traitement."
    )


def afficher_pesticides(registre, traitements, controles, campagnes, blocs):
    st.header("Pesticides")
    if registre.empty:
        st.info("Le lot du registre est à sélectionner ou à charger.")
        return
    audit = auditer_registre(registre, traitements, controles)
    usage, qualite, conformite = st.tabs(["Usage", "Qualité des données", "Conformité"])
    with usage:
        afficher_usage(filtrer(traitements, campagnes, blocs))
    with qualite:
        afficher_qualite(audit)
    with conformite:
        afficher_conformite(audit)


def filtrer(donnees, campagnes, blocs):
    for colonne, valeurs in (("campagne", campagnes), ("bloc", blocs)):
        if valeurs:
            donnees = donnees.loc[donnees[colonne].isin(valeurs)]
    return donnees


def choisir_lot(donnees, libelle, options):
    lots = sorted(donnees["id_lot"].dropna().unique())
    if len(lots) == 1:
        return lots[0]
    if lots:
        return options.selectbox(libelle, lots, index=None, placeholder="Sélectionner un lot")
    return None


def selectionner_lots(historique, registre):
    maladies = historique["maladies"]
    sources = {
        "irrigation": historique["irrigation"],
        "meteo": historique["meteo"],
        "rendement": historique["rendement"],
        "fertilisation": historique["fertilisation"],
        "maladies_feuilles": maladies.loc[maladies["fichier_source"].eq("08")],
        "maladies_racines": maladies.loc[maladies["fichier_source"].eq("09")],
        "pesticides": registre,
    }
    libelles = {
        "irrigation": "Irrigation", "meteo": "Météo", "rendement": "Rendement",
        "fertilisation": "Fertilisation", "maladies_feuilles": "Observations foliaires",
        "maladies_racines": "Observations racinaires", "pesticides": "Pesticides",
    }
    plusieurs_lots = any(source["id_lot"].nunique() > 1 for source in sources.values())
    options = st.sidebar.expander("Lots d’import", expanded=True) if plusieurs_lots else st.sidebar
    lots = {cle: choisir_lot(source, libelles[cle], options) for cle, source in sources.items()}
    selection = {
        cle: source.loc[source["id_lot"].eq(lots[cle])]
        for cle, source in sources.items()
    }
    selection["maladies"] = pd.concat(
        [selection.pop("maladies_feuilles"), selection.pop("maladies_racines")],
        ignore_index=True,
    )
    return selection, lots["pesticides"]


def afficher_dashboard():
    st.set_page_config(page_title="Suivi agricole | Alénya", layout="wide")
    st.title("Suivi agricole d’Alénya")
    page_previsions = "Prévisions du rendement"
    pages = (
        "Vue d’ensemble", "Irrigation et météo", "Rendement", page_previsions,
        "Fertilisation", "Santé des cultures", "Pesticides",
    )
    page = st.sidebar.radio("Analyse", pages)
    try:
        if page == page_previsions:
            previsions = lire_previsions_rendement()
            sources = [previsions]
        else:
            historique = lire_historique()
            registre, traitements, controles = lire_donnees()
            sources = [*historique.values(), traitements]
    except pyodbc.Error as erreur:
        st.error("Lecture de BI_AGRI_DW impossible. Vérifie la connexion SQL Server dans Windows.")
        if erreur.args:
            st.caption(f"Code ODBC {erreur.args[0]}")
        st.stop()

    st.sidebar.subheader("Filtres communs")
    campagnes = st.sidebar.multiselect(
        "Campagnes", sorted({annee for source in sources for annee in source["campagne"].dropna()}),
        placeholder="Toutes les campagnes",
    )
    blocs = st.sidebar.multiselect(
        "Blocs", sorted({bloc for source in sources for bloc in source["bloc"].dropna()}),
        placeholder="Tous les blocs",
    )
    if page != page_previsions:
        lots, lot_pesticides = selectionner_lots(historique, registre)
    st.sidebar.caption(
        "Perrin et al. (2023), données sous CC BY 4.0. [Dépôt INRAE](https://doi.org/10.57745/QXZRDX)"
    )
    if page == page_previsions:
        afficher_previsions_rendement(filtrer(previsions, campagnes, blocs), table_chargee=not previsions.empty)
        return

    registre_lot = lots.pop("pesticides")
    traitements_lot = traitements.loc[traitements["id_lot"].eq(lot_pesticides)]
    controles_lot = controles.loc[controles["id_lot"].eq(lot_pesticides)]
    donnees = {cle: filtrer(table, campagnes, blocs) for cle, table in lots.items()}
    if page == "Vue d’ensemble":
        afficher_vue_ensemble(donnees, filtrer(traitements_lot, campagnes, blocs))
    elif page == "Irrigation et météo":
        afficher_irrigation(donnees["irrigation"], donnees["meteo"])
    elif page == "Rendement":
        afficher_rendement(donnees["rendement"])
    elif page == "Fertilisation":
        afficher_fertilisation(donnees["fertilisation"])
    elif page == "Santé des cultures":
        afficher_maladies(donnees["maladies"])
    else:
        afficher_pesticides(registre_lot, traitements_lot, controles_lot, campagnes, blocs)


if __name__ == "__main__":
    afficher_dashboard()
