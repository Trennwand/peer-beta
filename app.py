import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Peer-Group Beta Rechner", layout="centered")

st.title("Peer-Group Beta Rechner")
st.markdown("""
Diese App berechnet:
- Asset-Betas von bis zu 10 Peers (FK-Beta = 0)
- Mittelwert und Median des Asset-Betas der Peer-Group
- Equity-Beta eines Zielunternehmens basierend auf der Zielkapitalstruktur
""")

st.header("1. Eingabe der Peer-Daten")

default_data = {
    "Peer": [f"Peer {i+1}" for i in range(10)],
    "Equity Beta": [np.nan]*10,
    "Fremdkapital (FK)": [np.nan]*10,
    "Eigenkapital (EK)": [np.nan]*10,
}

df_input = pd.DataFrame(default_data)

df_edit = st.data_editor(
    df_input,
    num_rows="fixed",
    use_container_width=True,
    key="peer_table"
)

st.subheader("Berechnete Kennzahlen je Peer")

df_calc = df_edit.copy()

df_calc["D/E"] = df_calc["Fremdkapital (FK)"] / df_calc["Eigenkapital (EK)"]

df_calc["Asset Beta"] = df_calc["Equity Beta"] / (1 + df_calc["D/E"])

st.dataframe(df_calc, use_container_width=True)

valid_rows = df_calc.dropna(subset=["Equity Beta", "Fremdkapital (FK)", "Eigenkapital (EK)", "Asset Beta"])

st.header("2. Peer-Group Asset-Beta")

if len(valid_rows) == 0:
    st.warning("Bitte mindestens einen Peer vollständig ausfüllen (Equity Beta, FK, EK).")
else:
    mean_asset_beta = valid_rows["Asset Beta"].mean()
    median_asset_beta = valid_rows["Asset Beta"].median()

    st.write(f"**Mittelwert Asset-Beta der Peer-Group:** {mean_asset_beta:.3f}")
    st.write(f"**Median Asset-Beta der Peer-Group:** {median_asset_beta:.3f}")

    st.header("3. Zielunternehmen: Equity-Beta mit Zielkapitalstruktur")

    target_de_ratio = st.number_input("Ziel D/E des Zielunternehmens (FK/EK)", min_value=0.0, value=0.7, step=0.05)
    target_debt_beta = st.number_input("FK-Beta des Zielunternehmens", min_value=0.0, value=0.2, step=0.05)

    beta_E_target_mean = mean_asset_beta * (1 + target_de_ratio) + target_debt_beta * target_de_ratio
    beta_E_target_median = median_asset_beta * (1 + target_de_ratio) + target_debt_beta * target_de_ratio

    st.write(f"**Equity-Beta (auf Basis Mittelwert Asset-Beta):** {beta_E_target_mean:.3f}")
    st.write(f"**Equity-Beta (auf Basis Median Asset-Beta):** {beta_E_target_median:.3f}")
