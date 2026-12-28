import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Climat à Paris", page_icon="🌡️", layout="wide")

ROUGE, BLEU, ORANGE, GRIS = "#d9483b", "#2a78d6", "#eb6834", "#b8b7b2"
# Bleu = plus froid que la référence, rouge = plus chaud
ECHELLE = [[0, "#104281"], [0.25, "#6da7ec"], [0.5, "#f0efec"], [0.75, "#ec835a"], [1, "#8f1d1d"]]
MOIS = ["Janv", "Févr", "Mars", "Avr", "Mai", "Juin", "Juil", "Août", "Sept", "Oct", "Nov", "Déc"]


# ---------- Style de la page ----------
st.markdown("""
<style>
[data-testid="stApp"] {background: linear-gradient(180deg, #e8f0fa 0%, #f7f5f2 45%, #fbefe9 100%);}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stSidebar"] {background: #ffffff;}
[data-testid="stMetric"] {background: #ffffff; box-shadow: 0 4px 14px rgba(20,40,80,.08);}
.banniere {background: linear-gradient(110deg, #0f2a52 0%, #2a5c99 45%, #c0503c 100%);
           padding: 2.2rem 2.4rem; border-radius: 18px; margin-bottom: 1.2rem;}
.banniere h1 {color: #ffffff; margin: 0; padding: 0; font-size: 2.3rem;}
.banniere p {color: #ffffff; margin: .6rem 0 0 0; font-size: 1.05rem;}
</style>
""", unsafe_allow_html=True)


# ---------- 1. Données ----------
@st.cache_data
def charger():
    df = pd.read_csv("meteo_brute.csv", parse_dates=["time"])
    df["annee"] = df["time"].dt.year
    df["mois"] = df["time"].dt.month
    return df


def afficher(fig, hauteur=380):
    fig.update_layout(height=hauteur, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=1.12, x=0),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig)


df = charger()

# ---------- 2. Filtres ----------
st.sidebar.header("Réglages")
debut, fin = st.sidebar.slider("Années affichées dans les graphiques", 1950, 2025, (1950, 2025))
seuil = st.sidebar.slider("Un jour est « chaud » à partir de (°C)", 25, 35, 30)

# ---------- 3. Calculs ----------
df["chaud"] = df["temperature_2m_max"] >= seuil
temp = df.groupby("annee")["temperature_2m_mean"].mean()
chauds = df.groupby("annee")["chaud"].sum()
pluie = df[df["mois"].isin([6, 7, 8])].groupby("annee")["precipitation_sum"].sum()
ecart_annuel = temp - temp.loc[1950:1979].mean()


def comparer(serie):
    avant = serie.loc[1950:1979].mean()
    recent = serie.loc[1996:2025].mean()
    return recent, recent - avant


# ---------- 4. En-tête ----------
st.markdown("""
<div class="banniere">
  <h1>🌡️ Le climat se réchauffe-t-il à Paris ?</h1>
  <p>76 ans de météo quotidienne (1950-2025) : les 30 dernières années comparées aux 30 premières.</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
valeur, diff = comparer(temp)
c1.metric("Température moyenne", f"{valeur:.1f} °C", f"{diff:+.2f} °C", delta_color="inverse",
          border=True, chart_data=temp.tolist(), chart_type="line")
valeur, diff = comparer(chauds)
c2.metric(f"Jours à {seuil} °C ou plus / an", f"{valeur:.0f}", f"{diff:+.0f} jours",
          delta_color="inverse", border=True, chart_data=chauds.tolist(), chart_type="bar")
valeur, diff = comparer(pluie)
c3.metric("Pluie en été", f"{valeur:.0f} mm", f"{diff:+.0f} mm", delta_color="off",
          border=True, chart_data=pluie.tolist(), chart_type="bar")
record = temp.idxmax()
c4.metric("Année la plus chaude", f"{record}", f"{temp.max():.1f} °C de moyenne", delta_color="off",
          delta_arrow="off", border=True, chart_data=temp.tail(20).tolist(), chart_type="area")

# Résumé rédigé automatiquement à partir des données
_, d_temp = comparer(temp)
recent_chauds, d_chauds = comparer(chauds)
_, d_pluie = comparer(pluie)
sens = "augmenté" if d_temp > 0 else "baissé"
st.info(f"**À retenir :** la température moyenne a {sens} de **{abs(d_temp):.2f} °C**. "
        f"Les jours à {seuil} °C ou plus sont passés de **{recent_chauds - d_chauds:.0f} à {recent_chauds:.0f} par an**. "
        f"La pluie en été a varié de {d_pluie:+.0f} mm.", icon="💡")

# Records
st.subheader("🏆 Les records depuis 1950")
chaud_max = df.loc[df["temperature_2m_max"].idxmax()]
froid_min = df.loc[df["temperature_2m_min"].idxmin()]
pluie_max = df.loc[df["precipitation_sum"].idxmax()]
st.caption("Valeurs estimées par le modèle Open-Meteo : elles peuvent différer des records officiels de Météo-France.")
# Plus longue série de jours chauds d'affilée
groupes = (~df["chaud"]).cumsum()
series_chaudes = df["chaud"].groupby(groupes).sum()
longueur = int(series_chaudes.max())
annee_serie = df.loc[df["chaud"] & (groupes == series_chaudes.idxmax()), "annee"]

r1, r2, r3, r4 = st.columns(4)
r1.metric("Jour le plus chaud", f"{chaud_max['temperature_2m_max']:.1f} °C",
          f"{chaud_max['time']:%d/%m/%Y}", delta_color="off", delta_arrow="off", border=True)
r2.metric("Jour le plus froid", f"{froid_min['temperature_2m_min']:.1f} °C",
          f"{froid_min['time']:%d/%m/%Y}", delta_color="off", delta_arrow="off", border=True)
r3.metric("Jour le plus pluvieux", f"{pluie_max['precipitation_sum']:.0f} mm",
          f"{pluie_max['time']:%d/%m/%Y}", delta_color="off", delta_arrow="off", border=True)
r4.metric("Plus longue vague de chaleur", f"{longueur} jours",
          f"en {annee_serie.iloc[0]}" if longueur else "aucune", delta_color="off",
          delta_arrow="off", border=True)

# Bandes du climat : une bande par année
st.subheader("Chaque bande est une année")
st.caption("Bleu : plus froid que la moyenne 1950-1979. Rouge : plus chaud.")
vue = ecart_annuel.loc[debut:fin]
limite = ecart_annuel.abs().max()
fig = go.Figure(go.Bar(
    x=vue.index, y=[1] * len(vue), customdata=vue.values, width=1,
    marker=dict(color=vue.values, colorscale=ECHELLE, cmin=-limite, cmax=limite),
    hovertemplate="%{x} : %{customdata:+.1f} °C<extra></extra>"))
fig.update_yaxes(visible=False)
afficher(fig, 160)

# ---------- 5. Onglets ----------
onglet1, onglet2, onglet3, onglet4, onglet5 = st.tabs(
    ["📈 Températures", "🔥 Jours chauds", "🌧️ Pluie", "🗓️ Mois par mois", "⚖️ Avant / après"])

with onglet1:
    st.subheader("Température moyenne annuelle (°C)")
    fig = go.Figure()
    fig.add_scatter(x=temp.loc[debut:fin].index, y=temp.loc[debut:fin], name="Chaque année",
                    mode="lines+markers", line=dict(color=GRIS, width=1.5),
                    hovertemplate="%{x} : %{y:.1f} °C<extra></extra>")
    tendance = temp.rolling(10).mean().loc[debut:fin]
    fig.add_scatter(x=tendance.index, y=tendance, name="Moyenne des 10 dernières années",
                    line=dict(color=ROUGE, width=3.5),
                    hovertemplate="%{x} : %{y:.1f} °C<extra></extra>")
    afficher(fig)

with onglet2:
    st.subheader(f"Nombre de jours à {seuil} °C ou plus")
    vue = chauds.loc[debut:fin]
    afficher(go.Figure(go.Bar(x=vue.index, y=vue, marker_color=ORANGE,
                              hovertemplate="%{x} : %{y} jours<extra></extra>")))

with onglet3:
    st.subheader("Pluie totale de juin à août (mm)")
    vue = pluie.loc[debut:fin]
    fig = go.Figure(go.Bar(x=vue.index, y=vue, marker_color=BLEU,
                           hovertemplate="%{x} : %{y:.0f} mm<extra></extra>"))
    fig.add_hline(y=pluie.mean(), line_dash="dash", annotation_text="Moyenne 1950-2025")
    afficher(fig)

with onglet4:
    st.subheader("Écart de chaque mois par rapport à 1950-1979 (°C)")
    table = df.groupby(["mois", "annee"])["temperature_2m_mean"].mean().unstack()
    ecarts = table.sub(table.loc[:, 1950:1979].mean(axis=1), axis=0).loc[:, debut:fin]
    afficher(go.Figure(go.Heatmap(
        x=ecarts.columns, y=MOIS, z=ecarts.values, colorscale=ECHELLE, zmid=0,
        colorbar=dict(title="°C"),
        hovertemplate="%{y} %{x} : %{z:+.1f} °C<extra></extra>")), 430)
    st.caption("Lecture : une case rouge est un mois plus chaud que la référence.")

with onglet5:
    st.subheader("Température moyenne de chaque mois (°C)")
    fig = go.Figure()
    for nom, a1, a2, couleur in [("1950-1979", 1950, 1979, BLEU), ("1996-2025", 1996, 2025, ORANGE)]:
        moyennes = df[df["annee"].between(a1, a2)].groupby("mois")["temperature_2m_mean"].mean()
        fig.add_bar(x=MOIS, y=moyennes, name=nom, marker_color=couleur,
                    hovertemplate="%{x} : %{y:.1f} °C<extra>" + nom + "</extra>")
    fig.update_layout(barmode="group", bargroupgap=0.08)
    afficher(fig)

st.divider()
st.caption("Source : Open-Meteo (CC BY 4.0) • Projet réalisé avec Python, pandas, Plotly et Streamlit")