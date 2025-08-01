import streamlit as st
import pandas as pd

# Configuração da página
st.set_page_config(layout="wide")
st.title("📚 Dashboard de Análise de Lucro de Livros")

# Upload do arquivo
with st.sidebar:
    st.title("Configurações")
    uploaded_file = st.file_uploader("📎 Envie seu arquivo CSV", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file, encoding="utf-8")
    df["Data"] = pd.to_datetime(df["Data"])
    df["Lucro"] = df["Quantidade Vendida"] * df["Preço Unitário"]

    with st.sidebar:
        generos = df["Gênero"].dropna().unique().tolist()
        genero_selecionado = st.selectbox("🎭 Gênero", generos)

        autores = df[df["Gênero"] == genero_selecionado]["Autor"].unique().tolist()
        autores_selecionados = st.multiselect("✍️ Autor(es)", autores, default=autores)

        data_min = df["Data"].min()
        data_max = df["Data"].max()
        datas = st.date_input("📅 Intervalo de Datas", [data_min, data_max])

        preco_min = float(df["Preço Unitário"].min())
        preco_max = float(df["Preço Unitário"].max())
        faixa_preco = st.slider(
            "💰 Faixa de Preço Unitário",
            min_value=preco_min,
            max_value=preco_max,
            value=(preco_min, preco_max),
            step=1.0
        )

    # Filtro dos dados
    df_filtrado = df[
        (df["Gênero"] == genero_selecionado) &
        (df["Autor"].isin(autores_selecionados)) &
        (df["Data"] >= pd.to_datetime(datas[0])) &
        (df["Data"] <= pd.to_datetime(datas[1])) &
        (df["Preço Unitário"] >= faixa_preco[0]) &
        (df["Preço Unitário"] <= faixa_preco[1])
    ].copy()

    # Criando abas
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Visão Geral", "📉 Gráficos", "💡 Análises", "📄 Dados"])

    with tab1:
        st.markdown(f"### 📊 Resultado para *{genero_selecionado}*")
        st.dataframe(df_filtrado, use_container_width=True)

        if not df_filtrado.empty:
            lucro_total = df_filtrado["Lucro"].sum()
            total_vendido = df_filtrado["Quantidade Vendida"].sum()

            col1, col2 = st.columns(2)
            col1.metric("💵 Lucro Total", f"R$ {lucro_total:,.2f}")
            col2.metric("📦 Quantidade Vendida", total_vendido)
        else:
            st.warning("⚠️ Nenhum dado encontrado com os filtros selecionados.")

    with tab2:
        if not df_filtrado.empty:
            st.markdown("### 📈 Lucro ao Longo do Tempo")
            lucro_diario = df_filtrado.groupby("Data")["Lucro"].sum()
            st.line_chart(lucro_diario)

            st.markdown("### 🧑‍💼 Vendas por Autor")
            vendas_autor = df_filtrado.groupby("Autor")["Quantidade Vendida"].sum().sort_values()
            st.bar_chart(vendas_autor)
        else:
            st.warning("⚠️ Nenhum dado para mostrar gráficos.")

    with tab3:
        if not df_filtrado.empty:
            st.markdown("### 🏆 Top Autores por Lucro")
            ranking = df_filtrado.groupby("Autor")["Lucro"].sum().sort_values(ascending=False).head(10)
            st.dataframe(ranking)

            csv_filtrado = df_filtrado.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Baixar dados filtrados", data=csv_filtrado, file_name="dados_filtrados.csv", mime="text/csv")
        else:
            st.warning("⚠️ Nenhum dado para análise avançada.")

    with tab4:
        st.markdown("### 🧾 Dados Originais")
        st.dataframe(df, use_container_width=True)
else:
    st.info("📁 Por favor, envie um arquivo CSV para começar.")
