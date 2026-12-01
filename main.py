import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Netzleitstand | Übertragungsnetz",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Demo-Daten – ausdrücklich synthetisch, keine Echtzeit-Netzdaten
# ------------------------------------------------------------
rng = np.random.default_rng(42)
now = datetime.now().replace(minute=0, second=0, microsecond=0)
hours = pd.date_range(end=now, periods=48, freq="h")

base_load = 66 + 7 * np.sin(np.linspace(-2.2, 2.2, len(hours)))
load = base_load + rng.normal(0, 2.0, len(hours))
wind = 20 + 9 * np.sin(np.linspace(0.4, 5.4, len(hours))) + rng.normal(0, 2.2, len(hours))
solar_shape = np.maximum(0, np.sin(np.linspace(-np.pi, 3 * np.pi, len(hours))))
solar = 18 * solar_shape + rng.normal(0, 0.8, len(hours))
solar = np.clip(solar, 0, None)
conventional = np.maximum(0, load - wind - solar + rng.normal(0, 1.5, len(hours)))

df = pd.DataFrame({
    "Zeit": hours,
    "Last": load,
    "Wind": np.clip(wind, 0, None),
    "Solar": solar,
    "Konventionell": conventional,
})
df["Erneuerbar"] = df["Wind"] + df["Solar"]

stations = pd.DataFrame([
    ["UW Amprion Nord", "Nord", "Umspannwerk", 51.52, 7.46, 78, "Normal"],
    ["UW Küste", "Nord", "Umspannwerk", 53.55, 8.58, 91, "Warnung"],
    ["UW Mitte", "Mitte", "Umspannwerk", 51.16, 10.45, 64, "Normal"],
    ["UW Südwest", "Süd", "Umspannwerk", 48.78, 9.18, 83, "Normal"],
    ["UW Alpen", "Süd", "Umspannwerk", 47.95, 11.58, 96, "Kritisch"],
    ["UW Rhein", "West", "Umspannwerk", 50.94, 6.96, 72, "Normal"],
], columns=["Anlage", "Region", "Typ", "Lat", "Lon", "Auslastung", "Status"])

lines = pd.DataFrame([
    ["Nord–Mitte 1", "Nord", "Mitte", 82, 100, "Warnung"],
    ["Küste–West 2", "Nord", "West", 67, 100, "Normal"],
    ["Mitte–Süd 1", "Mitte", "Süd", 94, 100, "Kritisch"],
    ["West–Süd 3", "West", "Süd", 73, 100, "Normal"],
    ["Nord–West 1", "Nord", "West", 88, 100, "Warnung"],
], columns=["Leitung", "Von", "Nach", "Auslastung", "Grenze", "Status"])

alarms = pd.DataFrame([
    ["10:42", "Kritisch", "UW Alpen", "Transformatorauslastung bei 96 %", "In Bearbeitung"],
    ["10:18", "Warnung", "Mitte–Süd 1", "Leitungsauslastung nähert sich Grenzwert", "Quittiert"],
    ["09:56", "Warnung", "UW Küste", "Blindleistungsreserve reduziert", "Offen"],
    ["09:21", "Info", "UW Rhein", "Wartungsfenster planmäßig abgeschlossen", "Geschlossen"],
], columns=["Zeit", "Priorität", "Netzelement", "Meldung", "Status"])

# Sidebar
st.sidebar.title("⚡ Netzleitstand")
st.sidebar.caption("Übertragungsnetz · Demo-Ansicht")
region = st.sidebar.multiselect(
    "Region",
    options=["Nord", "Mitte", "Süd", "West"],
    default=["Nord", "Mitte", "Süd", "West"],
)
period = st.sidebar.selectbox("Zeitfenster", ["Letzte 24 Stunden", "Letzte 48 Stunden"], index=0)
show_demo = st.sidebar.toggle("Demo-Daten anzeigen", value=True)
st.sidebar.divider()
st.sidebar.caption("Datenstand")
st.sidebar.write(now.strftime("%d.%m.%Y · %H:%M Uhr"))
st.sidebar.info("Alle dargestellten Werte sind synthetische Beispieldaten und nicht für den Netzbetrieb geeignet.")

if not show_demo:
    st.warning("Keine Datenquelle verbunden. Aktiviere „Demo-Daten anzeigen“, um die Beispielansicht zu öffnen.")
    st.stop()

hours_count = 24 if period == "Letzte 24 Stunden" else 48
view = df.tail(hours_count).copy()
filtered_stations = stations[stations["Region"].isin(region)]
filtered_lines = lines[lines["Von"].isin(region) | lines["Nach"].isin(region)]

# Header
st.title("Übertragungsnetz – Betriebsdashboard")
st.caption("Systemübersicht · Netzbetrieb · Engpassmanagement")
st.markdown(
    f"<div style='padding:10px 14px;background:#10243a;border-left:4px solid #22c55e;"
    f"border-radius:6px;color:#dbeafe'>● DEMO-MODUS &nbsp;|&nbsp; Letzte Aktualisierung: "
    f"{now.strftime('%d.%m.%Y %H:%M')} Uhr</div>",
    unsafe_allow_html=True,
)
st.write("")

# KPI row
current = view.iloc[-1]
renewable_share = current["Erneuerbar"] / max(current["Last"], 1) * 100
critical_count = int((filtered_lines["Status"] == "Kritisch").sum() + (filtered_stations["Status"] == "Kritisch").sum())
warning_count = int((filtered_lines["Status"] == "Warnung").sum() + (filtered_stations["Status"] == "Warnung").sum())
peak_load = view["Last"].max()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Systemlast", f"{current['Last']:.1f} GW", f"{current['Last']-view['Last'].iloc[-2]:+.1f} GW")
k2.metric("Erneuerbare Einspeisung", f"{current['Erneuerbar']:.1f} GW", f"{renewable_share:.0f} % der Last")
k3.metric("Netzfrequenz", "50,01 Hz", "± 0,01 Hz")
k4.metric("Spitzenlast im Zeitraum", f"{peak_load:.1f} GW")
k5.metric("Netzauffälligkeiten", f"{critical_count} kritisch", f"{warning_count} Warnungen", delta_color="inverse")

st.divider()

# Main charts
left, right = st.columns([1.7, 1])
with left:
    st.subheader("Systembilanz")
    fig = go.Figure()
    for col, color in [("Wind", "#38bdf8"), ("Solar", "#fbbf24"), ("Konventionell", "#94a3b8")]:
        fig.add_trace(go.Scatter(
            x=view["Zeit"], y=view[col], name=col, mode="lines",
            stackgroup="one", line=dict(width=0.5, color=color),
        ))
    fig.add_trace(go.Scatter(
        x=view["Zeit"], y=view["Last"], name="Last",
        mode="lines", line=dict(color="#f97316", width=3, dash="dash"),
    ))
    fig.update_layout(
        height=350, margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", y=1.12),
        yaxis_title="Leistung (GW)", xaxis_title="",
        hovermode="x unified",
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Erneuerbaren-Anteil")
    fig_donut = go.Figure(go.Pie(
        labels=["Wind", "Solar", "Übrige Erzeugung"],
        values=[
            max(current["Wind"], 0),
            max(current["Solar"], 0),
            max(current["Last"] - current["Erneuerbar"], 0),
        ],
        hole=0.66,
        marker=dict(colors=["#38bdf8", "#fbbf24", "#64748b"]),
        textinfo="label+percent",
    ))
    fig_donut.update_layout(height=290, margin=dict(l=5, r=5, t=10, b=5), showlegend=False)
    st.plotly_chart(fig_donut, use_container_width=True)
    st.metric("Erneuerbaren-Anteil an der Last", f"{renewable_share:.1f} %")

# Grid overview
st.subheader("Netzzustand und Betriebsmittel")
tab1, tab2, tab3 = st.tabs(["Leitungen", "Umspannwerke", "Netzkarte"])

with tab1:
    st.dataframe(
        filtered_lines.style.map(
            lambda v: "color: #dc2626; font-weight: bold" if v == "Kritisch"
            else ("color: #d97706; font-weight: bold" if v == "Warnung" else ""),
            subset=["Status"],
        ),
        use_container_width=True, hide_index=True,
        column_config={
            "Auslastung": st.column_config.ProgressColumn("Auslastung", min_value=0, max_value=100, format="%d %%"),
            "Grenze": st.column_config.NumberColumn("Grenze", format="%d %%"),
        },
    )

with tab2:
    st.dataframe(
        filtered_stations.style.map(
            lambda v: "color: #dc2626; font-weight: bold" if v == "Kritisch"
            else ("color: #d97706; font-weight: bold" if v == "Warnung" else ""),
            subset=["Status"],
        ),
        use_container_width=True, hide_index=True,
        column_config={
            "Auslastung": st.column_config.ProgressColumn("Auslastung", min_value=0, max_value=100, format="%d %%"),
            "Lat": None, "Lon": None,
        },
    )

with tab3:
    map_data = filtered_stations.copy()
    if len(map_data):
        fig_map = px.scatter_map(
            map_data, lat="Lat", lon="Lon", color="Status", size="Auslastung",
            hover_name="Anlage", hover_data=["Region", "Auslastung"],
            color_discrete_map={"Normal": "#22c55e", "Warnung": "#f59e0b", "Kritisch": "#ef4444"},
            zoom=4.7, center={"lat": 50.8, "lon": 9.5}, height=430,
        )
        fig_map.update_layout(map=dict(style="carto-positron"), margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.info("Für die gewählten Regionen sind keine Anlagen vorhanden.")

# Alerts and operational indicators
a, b = st.columns([1.5, 1])
with a:
    st.subheader("Meldungen und Ereignisse")
    st.dataframe(
        alarms,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Priorität": st.column_config.TextColumn("Priorität"),
            "Status": st.column_config.TextColumn("Bearbeitungsstatus"),
        },
    )
with b:
    st.subheader("Betriebsindikatoren")
    indicators = pd.DataFrame({
        "Indikator": ["N-1-Bewertung", "Blindleistungsreserve", "Redispatch-Maßnahmen", "Geplante Wartungen"],
        "Wert": ["Bestanden*", "2,4 GVAr", "7 aktiv", "3 anstehend"],
    })
    st.dataframe(indicators, hide_index=True, use_container_width=True)
    st.caption("* Synthetischer Beispielstatus – keine echte Sicherheitsbewertung.")

st.divider()
st.caption(
    "Hinweis: Dieses Dashboard ist ein UI-Prototyp mit künstlich erzeugten Daten. "
    "Es enthält keine SCADA-/EMS-Anbindung, keine Schutz- oder Schalthandlungen und "
    "keine belastbare N-1-, Engpass- oder Netzsicherheitsberechnung. "
    "Vor produktivem Einsatz sind Datenvalidierung, Rollen-/Rechtekonzept, Auditierung, "
    "Cybersecurity und fachliche Freigabe erforderlich."
)

