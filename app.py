
from pathlib import Path
import joblib
import pandas as pd
import streamlit as st

st.title("Défaut de paiement — Démonstration")
st.info("Données de Taïwan, 2005. Utiliser uniquement des clients fictifs.")

# Charger le Pipeline déjà entraîné
modele = joblib.load(Path(__file__).with_name("model.joblib"))
bornes = {'LIMIT_BAL': [10000, 1000000], 'SEX': [1, 2], 'EDUCATION': [1, 4], 'MARRIAGE': [1, 3], 'AGE': [21, 75], 'PAY_1': [-2, 8], 'PAY_2': [-2, 7], 'PAY_3': [-2, 8], 'PAY_4': [-2, 8], 'PAY_5': [-2, 8], 'PAY_6': [-2, 8], 'BILL_AMT1': [-165580, 964511], 'BILL_AMT2': [-69777, 983931], 'BILL_AMT3': [-157264, 1664089], 'BILL_AMT4': [-81334, 891586], 'BILL_AMT5': [-61372, 927171], 'BILL_AMT6': [-339603, 961664], 'PAY_AMT1': [0, 873552], 'PAY_AMT2': [0, 1684259], 'PAY_AMT3': [0, 896040], 'PAY_AMT4': [0, 621000], 'PAY_AMT5': [0, 417990], 'PAY_AMT6': [0, 528666]}
colonnes = ['LIMIT_BAL', 'SEX', 'EDUCATION', 'MARRIAGE', 'AGE', 'PAY_1', 'PAY_2', 'PAY_3', 'PAY_4', 'PAY_5', 'PAY_6', 'BILL_AMT1', 'BILL_AMT2', 'BILL_AMT3', 'BILL_AMT4', 'BILL_AMT5', 'BILL_AMT6', 'PAY_AMT1', 'PAY_AMT2', 'PAY_AMT3', 'PAY_AMT4', 'PAY_AMT5', 'PAY_AMT6']

# Un champ numérique dont les limites viennent du train
def champ(nom, titre, valeur=0):
    minimum, maximum = bornes[nom]
    valeur = min(max(valeur, minimum), maximum)
    return st.number_input(titre, min_value=minimum, max_value=maximum,
                           value=valeur, step=1, key=nom)

client = {}
with st.form("client"):
    st.subheader("Profil du client")
    client["AGE"] = champ("AGE", "Âge", 35)
    client["LIMIT_BAL"] = champ("LIMIT_BAL", "Plafond de crédit (NT$)", 100000)
    client["SEX"] = st.selectbox("Sexe (1 = homme, 2 = femme)", [1, 2])
    client["EDUCATION"] = st.selectbox("Études (1 = études supérieures, 2 = université, 3 = lycée, 4 = autres)", [1, 2, 3, 4])
    client["MARRIAGE"] = st.selectbox("Situation familiale (1 = marié, 2 = célibataire, 3 = autres)", [1, 2, 3])

    st.subheader("Historique de paiement")
    st.caption("Mois 1 = le plus récent. Valeurs positives : mois de retard. -2, -1 et 0 : pas de retard déclaré.")
    for mois in range(1, 7):
        st.markdown(f"**Mois {mois}**")
        client[f"PAY_{mois}"] = champ(f"PAY_{mois}", f"Statut de paiement M{mois}")
        client[f"BILL_AMT{mois}"] = champ(f"BILL_AMT{mois}", f"Facture M{mois} (NT$)")
        client[f"PAY_AMT{mois}"] = champ(f"PAY_AMT{mois}", f"Montant payé M{mois} (NT$)")

    envoyer = st.form_submit_button("Prédire")

if envoyer:
    x = pd.DataFrame([client], columns=colonnes)
    if x.isna().any().any():
        st.error("Veuillez compléter tous les champs.")
    else:
        prediction = modele.predict(x)[0]
        if prediction == 1:
            st.warning("Défaut prédit : examen humain recommandé.")
        else:
            st.success("Pas de défaut prédit. Le paiement n'est pas garanti.")
    st.caption("Le modèle peut se tromper. Ne pas utiliser pour refuser automatiquement un crédit.")
