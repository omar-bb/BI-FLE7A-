import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from analyses import afficher_mesure


ARTEFACTS = Path(__file__).resolve().parent / "artefacts_rendement"
MODELE_KARIM = "ridge_reste_cadence"
UNITE = ["campagne", "bloc", "modalite", "culture"]


def afficher_comparaison(previsions):
    k_disponibles = sorted(previsions["k_recoltes"].unique())
    k = st.select_slider("Récoltes déjà réalisées", k_disponibles, value=6 if 6 in k_disponibles else k_disponibles[0])
    ligne = previsions.loc[previsions["k_recoltes"].eq(k)].sort_values("date").drop_duplicates(UNITE, keep="last")
    unites, erreur, couverture = st.columns(3)
    unites.metric("Unités prévues", len(ligne))
    erreur.metric("Erreur absolue moyenne", afficher_mesure(ligne["erreur_abs_t_ha"].mean(), 2, "t/ha"))
    couverture.metric("Réels dans les bornes", afficher_mesure(100 * ligne["dans_intervalle"].mean(), 0, "%"))

    comparables = ligne.dropna(subset=["rendement_reel_t_ha"])
    if not comparables.empty:
        min_max = comparables[["rendement_reel_t_ha", "rendement_prevu_t_ha"]]
        bas, haut = min_max.min().min() - 1, min_max.max().max() + 1
        diagonale = alt.Chart(pd.DataFrame({"reel": [bas, haut], "prevu": [bas, haut]})).mark_line(
            color="#65756d", strokeDash=[4, 4]
        ).encode(x="reel:Q", y="prevu:Q")
        points = alt.Chart(comparables).mark_circle(size=100).encode(
            x=alt.X("rendement_reel_t_ha:Q", title="Rendement observé (t/ha)", scale=alt.Scale(domain=[bas, haut])),
            y=alt.Y("rendement_prevu_t_ha:Q", title="Rendement prévu (t/ha)", scale=alt.Scale(domain=[bas, haut])),
            color=alt.Color("modalite:N", title="Modalité"),
            tooltip=["bloc", "modalite", "rendement_reel_t_ha", "rendement_prevu_t_ha", "erreur_abs_t_ha"],
        )
        st.altair_chart((diagonale + points).properties(height=360), width="stretch")

    champs = ["bloc", "modalite", "date", "rendement_prevu_t_ha", "rendement_reel_t_ha", "erreur_abs_t_ha",
              "borne_basse_t_ha", "borne_haute_t_ha"]
    st.dataframe(ligne.sort_values(["bloc", "modalite"])[champs], hide_index=True, column_config={
        "date": st.column_config.DateColumn("Date de prévision", format="DD/MM/YYYY"),
        "rendement_prevu_t_ha": st.column_config.NumberColumn("Prévu (t/ha)", format="%.2f"),
        "rendement_reel_t_ha": st.column_config.NumberColumn("Observé (t/ha)", format="%.2f"),
        "erreur_abs_t_ha": st.column_config.NumberColumn("Erreur absolue (t/ha)", format="%.2f"),
        "borne_basse_t_ha": st.column_config.NumberColumn("Borne basse (t/ha)", format="%.2f"),
        "borne_haute_t_ha": st.column_config.NumberColumn("Borne haute (t/ha)", format="%.2f"),
    })


def afficher_trajectoire(previsions):
    choix_bloc, choix_modalite = st.columns(2)
    bloc = choix_bloc.selectbox("Bloc de la trajectoire", sorted(previsions["bloc"].unique()))
    par_bloc = previsions.loc[previsions["bloc"].eq(bloc)]
    modalite = choix_modalite.selectbox("Modalité de la trajectoire", sorted(par_bloc["modalite"].unique()))
    courbe = (par_bloc.loc[par_bloc["modalite"].eq(modalite)]
              .sort_values("date").drop_duplicates("k_recoltes", keep="last").sort_values("k_recoltes"))
    base = alt.Chart(courbe).encode(x=alt.X("k_recoltes:Q", title="Récoltes déjà réalisées", scale=alt.Scale(zero=False)))
    intervalle = base.mark_area(color="#20826a", opacity=0.2).encode(
        y=alt.Y("borne_basse_t_ha:Q", title="Rendement final (t/ha)"), y2="borne_haute_t_ha:Q"
    )
    ligne = base.mark_line(point=True, color="#20826a").encode(
        y=alt.Y("rendement_prevu_t_ha:Q", title="Rendement final (t/ha)"),
        tooltip=["k_recoltes", alt.Tooltip("date:T", format="%d/%m/%Y"), "rendement_prevu_t_ha"],
    )
    reel = base.mark_line(color="#b24d3b", strokeDash=[5, 3]).encode(y="rendement_reel_t_ha:Q")
    st.altair_chart((intervalle + ligne + reel).properties(height=360), width="stretch")
    st.caption("La ligne pointillée indique le rendement réel final. La zone ombrée représente les bornes indicatives du modèle.")


def afficher_validation():
    st.caption("Résultats du notebook de Karim sur les campagnes entières, indépendants des filtres de la page.")
    try:
        metriques = pd.read_csv(ARTEFACTS / "metriques_modeles.csv", sep=";")
        coefficients = pd.read_csv(ARTEFACTS / "coefficients_modele.csv", sep=";")
    except FileNotFoundError:
        st.info("Le dossier artefacts_rendement doit accompagner l’application pour afficher la validation.")
        return

    en_saison = metriques.loc[metriques["FAMILLE"].eq("en_saison")]
    principal = en_saison.loc[en_saison["SENS"].eq("2021->2022")].groupby("MODELE")["MAE_t_ha"].mean()
    modele, reference = st.columns(2)
    modele.metric("MAE du modèle sur 2022", afficher_mesure(principal[MODELE_KARIM], 2, "t/ha"))
    reference.metric("MAE de la moyenne historique", afficher_mesure(principal["reference_moyenne"], 2, "t/ha"))
    sens = st.radio("Validation", ["2021->2022", "2022->2021 (controle)"], horizontal=True)
    mesures = en_saison.loc[en_saison["SENS"].eq(sens)]
    graphique = alt.Chart(mesures).mark_line(point=True).encode(
        x=alt.X("K_RECOLTES:O", title="Récoltes déjà réalisées"),
        y=alt.Y("MAE_t_ha:Q", title="Erreur absolue moyenne (t/ha)"),
        color=alt.Color("MODELE:N", title="Modèle"),
        tooltip=["MODELE", "K_RECOLTES", "MAE_t_ha"],
    )
    st.altair_chart(graphique.properties(height=250), width="stretch")
    st.dataframe(coefficients, hide_index=True)
    st.caption("Le modèle principal est entraîné sur 2021 et testé sur 2022. Les résultats couvrent une seule station et deux campagnes.")


@st.cache_resource
def charger_simulateur():
    import joblib

    return joblib.load(ARTEFACTS / "model_reste_2021_2022.joblib")


def afficher_simulateur():
    st.caption("Simulation exploratoire avec le modèle de Karim entraîné sur 2021 et 2022.")
    with st.form("simulation_rendement"):
        a, b, c = st.columns(3)
        k = a.number_input("Récoltes réalisées", min_value=3, max_value=10, value=6)
        dap = b.number_input("Jours après plantation", min_value=60, max_value=190, value=100)
        cumul = c.number_input("Rendement déjà récolté (t/ha)", min_value=0.0, value=12.0)
        a, b = st.columns(2)
        derniere = a.number_input("Dernière récolte (t/ha)", min_value=0.0, value=1.5)
        trois = b.number_input("Somme des trois dernières récoltes (t/ha)", min_value=0.0, value=4.0)
        soumettre = st.form_submit_button("Calculer la prévision")
    if not soumettre:
        return
    if not derniere <= trois <= cumul:
        st.error("Vérifie les quantités. La dernière récolte est comprise dans les trois dernières, elles-mêmes comprises dans le cumul.")
        return

    try:
        meta = json.loads((ARTEFACTS / "meta.json").read_text(encoding="utf-8"))
        modele = charger_simulateur()
    except (OSError, ImportError):
        st.error("Installe les dépendances de requirements.txt et vérifie le dossier artefacts_rendement.")
        return
    entree = pd.DataFrame([{"REC3": trois, "RUN": derniere * (meta["dap_cycle"] - dap) / 7, "DAP": dap}])
    reste = max(float(modele.predict(entree[meta["features"]])[0]), 0.0)
    final = cumul + reste
    marge = meta["marges_t_ha"][str(k)]
    a, b, c = st.columns(3)
    a.metric("Reste à produire", afficher_mesure(reste, 1, "t/ha"))
    b.metric("Rendement final prévu", afficher_mesure(final, 1, "t/ha"))
    c.metric("Bornes indicatives", f"{final - marge:.1f} à {final + marge:.1f} t/ha")


def afficher_previsions_rendement(previsions, table_chargee):
    st.header("Prévisions du rendement")
    st.caption("Rendement commercialisable final du poivron estimé en cours de saison à partir des récoltes réalisées.")
    if previsions.empty:
        message = "Aucune prévision pour les campagnes et blocs sélectionnés." if table_chargee else (
            "Charge les prévisions de Karim avec SSIS dans dw.FACT_PREVISION_RENDEMENT pour comparer prévu et observé."
        )
        st.info(message)
        validation, simulateur = st.tabs(["Validation du modèle", "Simulateur"])
    else:
        gauche, droite = st.columns(2)
        campagne = gauche.selectbox("Campagne cible", sorted(previsions["campagne"].unique(), reverse=True))
        previsions = previsions.loc[previsions["campagne"].eq(campagne)]
        version = droite.selectbox("Version du modèle", sorted(previsions["version_modele"].unique()))
        selection = previsions.loc[previsions["version_modele"].eq(version)]
        st.caption(f"{len(selection)} prévisions chargées dans BI_AGRI_DW pour cette sélection.")
        comparaison, trajectoire, validation, simulateur = st.tabs([
            "Prévu et observé", "Trajectoire", "Validation du modèle", "Simulateur"
        ])
        with comparaison:
            afficher_comparaison(selection)
        with trajectoire:
            afficher_trajectoire(selection)
    with validation:
        afficher_validation()
    with simulateur:
        afficher_simulateur()
