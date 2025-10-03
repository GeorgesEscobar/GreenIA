import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="📊 Green AI Dashboard", layout="wide")

st.title("📊 Green AI – Benchmark & Exploration")

# === Upload du fichier ===
uploaded_file = st.file_uploader("📂 Import the Excel or CSV file", type=["xlsx", "csv"])

if uploaded_file:
    # Charger le dataset
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file, sep=";", decimal=",")
    else:
        df = pd.read_excel(uploaded_file)

    # Nettoyer colonnes + ajout des unités
    df.columns = [c.strip() for c in df.columns]
    df.rename(columns={
        "Model qualiy": "Model_size",
        "Answer quality": "Quality (score 1–5)",
        "Execution time / latency(s)": "Latency (sec)",
        "CO2 emmision(g)": "Energy (kWh)",
        "Cost per task (wh)": "Cost (€ / $)"
    }, inplace=True)

    st.success("✅ Data loaded")

    # Aperçu
    st.subheader("👀 Data Overview")
    st.dataframe(df.head())

    # ======================
    #  PART 1: REQUESTED GRAPHS
    # ======================
    st.header("📌 Requested Graphs")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Quality vs Energy")
        fig1 = px.scatter(df, x="Energy (kWh)", y="Quality (score 1–5)", color="Model",
                          size="Quality (score 1–5)", hover_data=df.columns,
                          title="⚡ Response quality based on energy")
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("Quality vs Cost")
        fig2 = px.scatter(df, x="Cost (€ / $)", y="Quality (score 1–5)", color="Model",
                          size="Quality (score 1–5)", hover_data=df.columns,
                          title="💰 Quality of responses based on cost")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Latency vs Model size")
    fig3 = px.bar(df, x="Model", y="Latency (sec)", color="Model_size", barmode="group",
                  title="⏱️ Latence par modèle")
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Overall Ranking Table")
    ranking = df.copy()
    ranking["Score"] = ranking["Quality (score 1–5)"] / (
        ranking["Cost (€ / $)"] + ranking["Energy (kWh)"] + ranking["Latency (sec)"]
    )
    ranking = ranking.sort_values(by="Score", ascending=False)
    st.dataframe(ranking[[
        "Model", "Model_size", "Quality (score 1–5)", "Energy (kWh)",
        "Cost (€ / $)", "Latency (sec)", "Score", "Category"
    ]])

    # 🔎 Synthèse finale : Best Trade-Off Table
    st.subheader("🏆 Final Best Trade-Off Table")

    best_tradeoff = ranking.groupby("Model").agg({
        "Model_size": "first",
        "Quality (score 1–5)": "mean",
        "Latency (sec)": "mean",
        "Energy (kWh)": "mean",
        "Cost (€ / $)": "mean",
        "Score": "mean"
    }).reset_index()

    best_tradeoff = best_tradeoff.sort_values(by="Score", ascending=False)

    st.dataframe(best_tradeoff.style.format({
        "Quality (score 1–5)": "{:.2f}",
        "Latency (sec)": "{:.2f}",
        "Energy (kWh)": "{:.2f}",
        "Cost (€ / $)": "{:.2f}",
        "Score": "{:.2f}"
    }))


    # ======================
    #  PARTIE 2 : FREE EXPLORATION 
    # ======================
    st.header("🔎 Interactive exploration (free mode)")

    chart_type = st.selectbox("📊 Choose your graphic type", 
                              ["Scatter Plot", "Bar Chart", "Histogramme", "Box Plot"])

    x_axis = st.selectbox("Axe X", df.columns)
    y_axis = st.selectbox("Axe Y", df.columns)
    color = st.selectbox("Couleur (optionnel)", [None] + list(df.columns))
    size = st.selectbox("Taille (optionnel, uniquement Scatter)", [None] + list(df.columns))

    if chart_type == "Scatter Plot":
        fig = px.scatter(df, x=x_axis, y=y_axis, color=color,
                         size=None if size == "None" else size,
                         hover_data=df.columns,
                         title=f"Scatter Plot : {y_axis} vs {x_axis}")
    elif chart_type == "Bar Chart":
        fig = px.bar(df, x=x_axis, y=y_axis, color=color,
                     barmode="group", title=f"Bar Chart : {y_axis} par {x_axis}")
    elif chart_type == "Histogramme":
        fig = px.histogram(df, x=x_axis, color=color, title=f"Histogramme de {x_axis}")
    elif chart_type == "Box Plot":
        fig = px.box(df, x=x_axis, y=y_axis, color=color,
                     title=f"Box Plot : {y_axis} par {x_axis}")

    st.plotly_chart(fig, use_container_width=True)

else:
    st.info("👆 Upload an Excel/CSV file to get started.")
