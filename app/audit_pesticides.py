import pandas as pd


CLES_SOURCE = ["id_lot", "id_ligne_brute"]
CHAMPS_BRUTS = [
    "date_brute", "bloc_brut", "culture_brute", "produit_brut", "dose_brute", "unite_brute"
]
CHAMPS_CONTROLE = ["statut", "numero_amm", "usage_verifie", "date_decision", "reference_decision", "motif"]


def auditer_registre(registre, traitements, controles):
    champs_fait = ["date_application", "bloc", "culture", "produit", "quantite_source", "unite_source"]
    audit = registre.merge(
        traitements[CLES_SOURCE + champs_fait + ["fiche_ephy"]],
        on=CLES_SOURCE,
        how="left",
        validate="one_to_one",
    ).merge(controles, on=CLES_SOURCE, how="left", validate="one_to_one")

    valeurs_brutes = audit[CHAMPS_BRUTS].astype("string").apply(lambda colonne: colonne.str.strip())
    valeurs_brutes = valeurs_brutes.mask(valeurs_brutes.isin(["", "na", "NA", "n/a", "N/A"]))
    audit["complet"] = valeurs_brutes.notna().all(axis=1)
    audit["bloc_brut"] = valeurs_brutes["bloc_brut"]

    dates = pd.to_datetime(valeurs_brutes["date_brute"], format="%d/%m/%Y", errors="coerce")
    doses = pd.to_numeric(valeurs_brutes["dose_brute"], errors="coerce")
    correspondances = (
        dates.eq(audit["date_application"])
        & valeurs_brutes["bloc_brut"].eq(audit["bloc"].astype("string"))
        & valeurs_brutes["culture_brute"].eq(audit["culture"].astype("string"))
        & valeurs_brutes["produit_brut"].eq(audit["produit"].astype("string"))
        & doses.eq(audit["quantite_source"])
        & valeurs_brutes["unite_brute"].eq(audit["unite_source"].astype("string"))
    )
    audit["tracable"] = correspondances.fillna(False)
    audit["statut"] = audit["statut"].where(audit["tracable"]).fillna("NON_EVALUABLE")
    return audit


def bilan_blocs(audit):
    lignes = audit.assign(
        conforme=audit["statut"].eq("CONFORME"),
        non_conforme=audit["statut"].eq("NON_CONFORME"),
    )
    bilan = lignes.groupby("bloc_brut").agg(
        applications=("statut", "size"),
        conformes=("conforme", "sum"),
        non_conformes=("non_conforme", "sum"),
    )
    bilan["non_evaluables"] = bilan["applications"] - bilan["conformes"] - bilan["non_conformes"]
    bilan["statut"] = "NON_EVALUABLE"
    bilan.loc[bilan["conformes"] == bilan["applications"], "statut"] = "CONFORME"
    bilan.loc[bilan["non_conformes"] > 0, "statut"] = "NON_CONFORME"
    return bilan.rename_axis("bloc").reset_index()


def exporter_controles(audit):
    export = audit.loc[audit["tracable"], CLES_SOURCE + CHAMPS_BRUTS + CHAMPS_CONTROLE + ["fiche_ephy"]].copy()
    export["motif"] = export["motif"].fillna("Évaluation historique à documenter")
    return export.to_csv(index=False, sep=";", date_format="%Y-%m-%d", lineterminator="\r\n").encode("utf-8-sig")
