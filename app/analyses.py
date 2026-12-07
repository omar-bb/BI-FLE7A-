import altair as alt
import pandas as pd
import streamlit as st


PERIODE_BLOC = ["campagne", "bloc"]
EAU = ["aspersion_l_m2", "goutte_a_goutte_l_m2"]
METEO = ["temperature_moyenne_c", "humidite_relative_moyenne_pct"]
RENDEMENTS = [
    "rendement_commercialisable_kg_m2",
    "rendement_non_commercialisable_kg_m2",
]
APPORTS = ["dose_kg_ha", "cout_intrant_eur_m2", "cout_main_oeuvre_eur_m2"]
COULEUR = "#20634f"


def afficher_mesure(valeur, decimales, unite):
    if pd.isna(valeur):
        return "—"
    texte = f"{valeur:,.{decimales}f}".replace(",", "\u202f").replace(".", ",")
    return f"{texte} {unite}"


def bilans_recoltes(recoltes):
    """Cumule uniquement les récoltes d’une même modalité, culture, campagne et bloc."""
    return (
        recoltes.groupby(PERIODE_BLOC + ["modalite", "culture"])[RENDEMENTS]
        .sum(min_count=1)
        .mul(10)
        .set_axis(["commercialisable_t_ha", "non_commercialisable_t_ha"], axis=1)
        .reset_index()
    )


def taux_presence(donnees, groupes):
    connues = donnees.loc[donnees["valeur"].isin([0, 1])]
    return connues.groupby(groupes)["valeur"].mean().mul(100)


def afficher_vue_ensemble(historique, traitements):
    eau = historique["irrigation"].groupby(PERIODE_BLOC)[EAU].sum(min_count=1)
    eau["eau_l_m2"] = eau[EAU].sum(axis=1, min_count=2)
    meteo = historique["meteo"].groupby(PERIODE_BLOC)[METEO].mean()
    poivron = historique["rendement"].loc[lambda d: d["culture"].eq("sweet_pepper")]
    bilans_poivron = bilans_recoltes(poivron)
    rendement = bilans_poivron.groupby(PERIODE_BLOC)["commercialisable_t_ha"].mean()
    cout = historique["fertilisation"].groupby(PERIODE_BLOC)["cout_intrant_eur_m2"].sum(min_count=1)
    oidium = historique["maladies"].loc[lambda d: d["code_indicateur"].eq("POWDERY_MILDEW")]
    taux = taux_presence(oidium, PERIODE_BLOC)
    applications = traitements.groupby(PERIODE_BLOC).size()

    cartes = st.columns(4)
    cartes[0].metric(
        "Eau apportée",
        afficher_mesure(eau["eau_l_m2"].mean(), 1, "L/m²"),
        help="Cumul par bloc et campagne, puis moyenne des cumuls disponibles.",
    )
    cartes[1].metric(
        "Rendement du poivron",
        afficher_mesure(bilans_poivron["commercialisable_t_ha"].mean(), 1, "t/ha"),
        help="Rendement commercialisable cumulé par bloc, campagne et modalité, puis moyenne.",
    )
    cartes[2].metric(
        "Feuilles avec oïdium",
        afficher_mesure(oidium.loc[oidium["valeur"].isin([0, 1]), "valeur"].mean() * 100, 2, "%"),
        help="Part des observations foliaires positives parmi celles qui sont renseignées.",
    )
    cartes[3].metric("Applications phytosanitaires", len(traitements))

    st.subheader("Synthèse par campagne et par bloc")
    synthese = pd.concat(
        [
            eau["eau_l_m2"].rename("Eau apportée (L/m²)"),
            meteo[METEO[0]].rename("Température moy. (°C)"),
            meteo[METEO[1]].rename("Humidité moy. (%)"),
            rendement.rename("Poivron (t/ha)"),
            cout.rename("Intrants d’engrais (€/m²)"),
            taux.rename("Oïdium foliaire (%)"),
            applications.rename("Applications phytosanitaires"),
        ],
        axis=1,
    ).sort_index().reset_index()
    if synthese.empty:
        st.info("Aucun fait chargé pour cette sélection.")
        return
    st.dataframe(
        synthese.rename(columns={"campagne": "Campagne", "bloc": "Bloc"}).round(3),
        hide_index=True,
    )
    st.caption("Les mesures d’eau et de coût sont cumulées dans chaque bloc. Le rendement du poivron est moyenné entre les modalités.")


def serie_meteo(meteo, variable, titre):
    serie = meteo[["date", "campagne", "bloc", variable]].sort_values("date").copy()
    # Sépare les campagnes et les segments de valeurs manquantes pour laisser visibles les coupures.
    serie["segment"] = serie[variable].isna().groupby([serie["campagne"], serie["bloc"]]).cumsum()
    serie = serie.dropna(subset=[variable])
    if serie.empty:
        st.info(f"Aucun relevé disponible pour « {titre} ».")
        return
    st.altair_chart(
        alt.Chart(serie).mark_line(strokeWidth=2).encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%d/%m/%y")),
            y=alt.Y(f"{variable}:Q", title=titre, scale=alt.Scale(zero=False)),
            color=alt.Color(
                "bloc:N", title="Bloc",
                scale=alt.Scale(domain=["I", "II", "III"], range=[COULEUR, "#926100", "#335d9e"]),
            ),
            detail=[alt.Detail("campagne:N"), alt.Detail("segment:N")],
            tooltip=[
                alt.Tooltip("date:T", title="Date", format="%d/%m/%Y"),
                alt.Tooltip("bloc:N", title="Bloc"),
                alt.Tooltip(f"{variable}:Q", title=titre, format=".1f"),
            ],
        ).properties(height=235),
        width="stretch",
    )


def afficher_irrigation(irrigation, meteo):
    st.header("Irrigation et météo")
    eau = irrigation.groupby(PERIODE_BLOC)[EAU].sum(min_count=1).reset_index()
    if eau.empty:
        st.info("Aucun relevé d’irrigation pour cette sélection.")
    else:
        aspersion, goutte, relevés = st.columns(3)
        aspersion.metric("Aspersion", afficher_mesure(eau[EAU[0]].mean(), 1, "L/m²"))
        goutte.metric("Goutte-à-goutte", afficher_mesure(eau[EAU[1]].mean(), 1, "L/m²"))
        relevés.metric("Relevés d’irrigation", len(irrigation))
        st.caption("Les deux apports affichés sont des moyennes des cumuls par bloc et campagne.")
        st.subheader("Apports d’eau par méthode")
        periodes = eau.assign(période=eau["campagne"].astype(str) + " · " + eau["bloc"])
        apports = periodes.rename(columns={EAU[0]: "Aspersion", EAU[1]: "Goutte-à-goutte"}).melt(
            id_vars=["période"], value_vars=["Aspersion", "Goutte-à-goutte"],
            var_name="Méthode", value_name="Apport (L/m²)",
        )
        st.bar_chart(apports, x="période", y="Apport (L/m²)", color="Méthode", stack=False, height=265)

    st.subheader("Relevés météo par bloc")
    temperature, humidite = st.columns(2)
    with temperature:
        serie_meteo(meteo, METEO[0], "Température moyenne (°C)")
    with humidite:
        serie_meteo(meteo, METEO[1], "Humidité relative moyenne (%)")
    if not meteo.empty:
        st.caption(
            f"Relevés manquants sur la sélection · {meteo[METEO[0]].isna().sum()} pour la température "
            f"et {meteo[METEO[1]].isna().sum()} pour l’humidité."
        )


def afficher_rendement(recoltes):
    st.header("Rendement")
    if recoltes.empty:
        st.info("Aucune récolte pour cette sélection.")
        return
    cultures = sorted(recoltes["culture"].dropna().unique())
    culture = st.selectbox("Culture", cultures, index=cultures.index("sweet_pepper") if "sweet_pepper" in cultures else 0)
    selection = recoltes.loc[recoltes["culture"].eq(culture)]
    modalites = st.multiselect("Modalités", sorted(selection["modalite"].unique()), placeholder="Toutes les modalités")
    if modalites:
        selection = selection.loc[selection["modalite"].isin(modalites)]
    bilans = bilans_recoltes(selection)
    compte, commercialisable, ecarts = st.columns(3)
    compte.metric("Relevés de récolte", len(selection))
    commercialisable.metric("Commercialisable", afficher_mesure(bilans["commercialisable_t_ha"].mean(), 2, "t/ha"))
    ecarts.metric("Non commercialisable", afficher_mesure(bilans["non_commercialisable_t_ha"].mean(), 2, "t/ha"))
    st.caption("Cumul par bloc et modalité sur chaque campagne, puis moyenne des bilans de la culture choisie.")

    st.subheader("Rendement commercialisable par modalité")
    comparatif = (
        bilans.groupby(["campagne", "modalite"])["commercialisable_t_ha"]
        .mean().reset_index().assign(campagne=lambda d: d["campagne"].astype(str))
        .rename(columns={"modalite": "Modalité", "campagne": "Campagne", "commercialisable_t_ha": "Rendement (t/ha)"})
    )
    st.bar_chart(comparatif, x="Modalité", y="Rendement (t/ha)", color="Campagne", stack=False, height=300)
    st.dataframe(bilans.round(2), hide_index=True, column_config={
        "campagne": "Campagne", "bloc": "Bloc", "culture": "Culture", "modalite": "Modalité",
        "commercialisable_t_ha": "Commercialisable (t/ha)",
        "non_commercialisable_t_ha": "Non commercialisable (t/ha)",
    })


def afficher_fertilisation(fertilisation):
    st.header("Fertilisation")
    if fertilisation.empty:
        st.info("Aucun apport pour cette sélection.")
        return
    engrais = st.multiselect("Engrais", sorted(fertilisation["engrais"].unique()), placeholder="Tous les engrais")
    apports = fertilisation.loc[fertilisation["engrais"].isin(engrais)] if engrais else fertilisation
    cumuls = apports.groupby(PERIODE_BLOC)[APPORTS].sum(min_count=1).reset_index()
    interventions, dose, cout = st.columns(3)
    interventions.metric("Apports enregistrés", len(apports))
    dose.metric("Dose cumulée moyenne", afficher_mesure(cumuls[APPORTS[0]].mean(), 1, "kg/ha"))
    cout.metric("Coût d’intrant cumulé moyen", afficher_mesure(cumuls[APPORTS[1]].mean(), 3, "€/m²"))
    st.caption("Les doses et les coûts s’additionnent dans chaque bloc et campagne. Les cartes présentent la moyenne de ces cumuls.")

    st.subheader("Coûts de fertilisation par bloc")
    series = cumuls.assign(période=cumuls["campagne"].astype(str) + " · " + cumuls["bloc"])
    series = series.rename(columns={APPORTS[1]: "Intrants", APPORTS[2]: "Main-d’œuvre"}).melt(
        id_vars=["période"], value_vars=["Intrants", "Main-d’œuvre"],
        var_name="Poste de coût", value_name="Coût (€/m²)",
    )
    st.bar_chart(series, x="période", y="Coût (€/m²)", color="Poste de coût", stack=True, height=275)
    detail = apports[["date", "campagne", "bloc", "engrais", *APPORTS]].sort_values(["date", "bloc"])
    st.dataframe(detail, hide_index=True, column_config={
        "date": st.column_config.DateColumn("Date", format="DD/MM/YYYY"), "campagne": "Campagne",
        "bloc": "Bloc", "engrais": "Engrais", APPORTS[0]: "Dose (kg/ha)",
        APPORTS[1]: st.column_config.NumberColumn("Intrant (€/m²)", format="%.6f"),
        APPORTS[2]: st.column_config.NumberColumn("Main-d’œuvre (€/m²)", format="%.6f"),
    })


def afficher_maladies(observations):
    st.header("Santé des cultures")
    if observations.empty:
        st.info("Aucune observation pour cette sélection.")
        return
    indicateurs = (
        observations.drop_duplicates("code_indicateur")
        .set_index("code_indicateur")["indicateur"].to_dict()
    )
    codes = sorted(indicateurs)
    indicateur = st.selectbox(
        "Indicateur sanitaire", codes, format_func=indicateurs.get,
        index=codes.index("POWDERY_MILDEW") if "POWDERY_MILDEW" in codes else 0,
    )
    selection = observations.loc[observations["code_indicateur"].eq(indicateur)]
    modalites = st.multiselect("Modalités", sorted(selection["modalite"].unique()), placeholder="Toutes les modalités")
    if modalites:
        selection = selection.loc[selection["modalite"].isin(modalites)]
    presence = selection["type_mesure"].iloc[0] == "PRESENCE"
    releves = selection.loc[selection["valeur"].isin([0, 1])] if presence else selection.dropna(subset=["valeur"])
    lectures, absence, resultat = st.columns(3)
    lectures.metric("Observations chargées", len(selection))
    absence.metric("Mesures manquantes", int(selection["valeur"].isna().sum()))
    if presence:
        positives = int(releves["valeur"].sum())
        resultat.metric("Présence observée", afficher_mesure(releves["valeur"].mean() * 100, 2, "%"),
                        help=f"{positives} mesures positives sur {len(releves)} mesures binaires interprétables.")
    else:
        resultat.metric("Indice moyen", afficher_mesure(releves["valeur"].mean(), 2, "/ 10"))

    cle = PERIODE_BLOC + ["modalite"]
    indicateur_agrege = releves.groupby(cle)["valeur"].mean()
    if presence:
        indicateur_agrege = indicateur_agrege.mul(100)
    libelle = "Présence (%)" if presence else "Indice moyen (/ 10)"
    detail = selection.groupby(cle).size().rename("Observations").to_frame()
    detail["Mesures valides"] = releves.groupby(cle).size().reindex(detail.index, fill_value=0)
    detail[libelle] = indicateur_agrege
    st.subheader("Résultats par bloc et modalité")
    st.dataframe(
        detail.reset_index().rename(columns={"campagne": "Campagne", "bloc": "Bloc", "modalite": "Modalité"}).round(2),
        hide_index=True,
    )
    if presence:
        st.caption("Le taux correspond aux mesures positives divisées par les mesures binaires renseignées.")
