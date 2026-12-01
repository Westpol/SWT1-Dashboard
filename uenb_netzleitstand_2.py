import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

# ============================================================
# 1. EINSTELLUNGEN – HIER DAS DESIGN UND DIE DARSTELLUNG ANPASSEN
# ============================================================

# Allgemein
PAGE_TITLE = "ÜNB | Netzleitstand"
PAGE_LAYOUT = "wide"
SIDEBAR_STATE = "expanded"

# Farben – zentrale Farbpalette
COLOR_BG = "#111416"              # Gesamter Seitenhintergrund
COLOR_SIDEBAR = "#191e21"         # Sidebar
COLOR_PANEL = "#1c2225"            # Karten und Container
COLOR_PANEL_ALT = "#222a2e"        # Hervorgehobene Flächen
COLOR_BORDER = "#343d41"           # Trennlinien und Rahmen
COLOR_TEXT = "#e6e8e6"             # Haupttext
COLOR_MUTED = "#9ba5a6"            # Sekundärtext
COLOR_ACCENT = "#d47745"           # Akzentfarbe
COLOR_ACCENT_HOVER = "#b96336"
COLOR_NORMAL = "#77a184"
COLOR_WARNING = "#d6a45f"
COLOR_CRITICAL = "#d87568"
COLOR_BLUE = "#78a9bd"
COLOR_YELLOW = "#d6b66e"
COLOR_GRID = "#30383c"

# Typografie
FONT_BODY = "Arial, Helvetica, sans-serif"
FONT_MONO = "'IBM Plex Mono', 'Courier New', monospace"
FONT_IMPORT_URL = "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap"

# Diagramme
CHART_HEIGHT = 310
CHART_LINE_WIDTH = 2.4
CHART_MARGIN = dict(l=8, r=8, t=18, b=8)

# Fachliche Grenzwerte
FREQUENCY_MIN = 49.8
FREQUENCY_MAX = 50.2
LINE_WARNING = 80
LINE_LIMIT = 100

# Simulationsdaten
RANDOM_SEED = 17

# ============================================================
# 2. STREAMLIT-KONFIGURATION UND STYLING
# ============================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    layout=PAGE_LAYOUT,
    initial_sidebar_state=SIDEBAR_STATE,
)

st.markdown(
    f"""
    <style>
        @import url('{FONT_IMPORT_URL}');

        :root {{
            color-scheme: dark;
        }}

        html, body, [class*="css"], [data-testid="stAppViewContainer"] {{
            font-family: {FONT_BODY};
            color: {COLOR_TEXT};
        }}

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {{
            background: {COLOR_BG} !important;
            color: {COLOR_TEXT} !important;
        }}

        [data-testid="stHeader"] {{
            border-bottom: 1px solid {COLOR_BORDER};
        }}

        [data-testid="stSidebar"] {{
            background: {COLOR_SIDEBAR} !important;
            border-right: 1px solid {COLOR_BORDER};
        }}

        [data-testid="stSidebar"] * {{
            color: {COLOR_TEXT};
        }}

        h1, h2, h3, h4 {{
            color: {COLOR_TEXT} !important;
            letter-spacing: -0.025em;
        }}

        h1 {{
            font-size: 2.05rem !important;
            font-weight: 650 !important;
        }}

        h2 {{
            font-size: 1.28rem !important;
            font-weight: 650 !important;
        }}

        h3 {{
            font-size: 1rem !important;
            font-weight: 650 !important;
        }}

        p, label, .stMarkdown, [data-testid="stCaptionContainer"] {{
            color: {COLOR_TEXT};
        }}

        [data-testid="stCaptionContainer"] {{
            color: {COLOR_MUTED} !important;
        }}

        [data-testid="stMetric"] {{
            background: {COLOR_PANEL} !important;
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 14px 16px;
            min-height: 112px;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {{
            color: {COLOR_MUTED} !important;
            font-size: .79rem !important;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] div {{
            color: {COLOR_TEXT} !important;
            font-family: {FONT_MONO};
            font-size: 1.55rem !important;
        }}

        [data-testid="stMetricDelta"] {{
            font-size: .76rem;
        }}

        .eyebrow {{
            color: {COLOR_ACCENT};
            text-transform: uppercase;
            letter-spacing: .14em;
            font-size: .69rem;
            font-weight: 700;
            margin-bottom: .35rem;
        }}

        .status-strip {{
            background: {COLOR_PANEL};
            border: 1px solid {COLOR_BORDER};
            border-left: 4px solid {COLOR_ACCENT};
            padding: 11px 15px;
            margin: 12px 0 20px 0;
            color: {COLOR_TEXT};
            font-size: .88rem;
        }}

        .panel {{
            background: {COLOR_PANEL};
            border: 1px solid {COLOR_BORDER};
            border-radius: 3px;
            padding: 16px 18px;
            margin-bottom: 12px;
            color: {COLOR_TEXT};
        }}

        .small-label {{
            color: {COLOR_MUTED};
            text-transform: uppercase;
            letter-spacing: .09em;
            font-size: .67rem;
            font-weight: 700;
        }}

        .big-number {{
            color: {COLOR_TEXT};
            font-family: {FONT_MONO};
            font-size: 1.45rem;
            font-weight: 600;
            margin-top: 5px;
        }}

        .muted {{
            color: {COLOR_MUTED};
            font-size: .81rem;
        }}

        div.stButton > button {{
            border-radius: 3px;
            border: 1px solid {COLOR_ACCENT};
            background: {COLOR_ACCENT};
            color: #17191a;
            font-weight: 700;
            min-height: 2.55rem;
        }}

        div.stButton > button:hover {{
            background: {COLOR_ACCENT_HOVER};
            border-color: {COLOR_ACCENT_HOVER};
            color: #ffffff;
        }}

        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        div[data-baseweb="textarea"] > div {{
            background: {COLOR_PANEL_ALT} !important;
            border-color: {COLOR_BORDER} !important;
            color: {COLOR_TEXT} !important;
        }}

        div[data-baseweb="select"] *,
        input, textarea {{
            color: {COLOR_TEXT} !important;
        }}

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            background: {COLOR_PANEL};
        }}

        [data-testid="stTabs"] button {{
            color: {COLOR_MUTED};
        }}

        [data-testid="stTabs"] button[aria-selected="true"] {{
            color: {COLOR_ACCENT} !important;
        }}

        hr {{
            border-color: {COLOR_BORDER} !important;
        }}

        [data-testid="stAlert"] {{
            background: {COLOR_PANEL} !important;
            border: 1px solid {COLOR_BORDER};
        }}

        footer {{
            visibility: hidden;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 3. SZENARIEN UND AUSGANGSDATEN
# ============================================================

rng = np.random.default_rng(RANDOM_SEED)
now = datetime.now().replace(minute=0, second=0, microsecond=0)

SCENARIOS = {
    "Normalbetrieb": {
        "description": "Erzeugung und Verbrauch sind weitgehend ausgeglichen. Es liegt keine größere Netzstörung vor.",
        "frequency": 50.00,
        "north_south": 72,
        "positive_reserve": 1800,
        "negative_reserve": 1600,
        "redispatch_cost": 42000,
        "generation_gap": 0,
        "alarm": None,
    },
    "Überproduktion": {
        "description": "Die Einspeisung übersteigt den aktuellen Verbrauch. Die Netzfrequenz steigt.",
        "frequency": 50.16,
        "north_south": 78,
        "positive_reserve": 1500,
        "negative_reserve": 900,
        "redispatch_cost": 58000,
        "generation_gap": 2200,
        "alarm": "Erzeugungsüberschuss: Die Einspeisung liegt über dem Verbrauch.",
    },
    "Unterproduktion": {
        "description": "Ein Erzeugungsdefizit führt zu einer sinkenden Netzfrequenz.",
        "frequency": 49.84,
        "north_south": 83,
        "positive_reserve": 950,
        "negative_reserve": 1700,
        "redispatch_cost": 61000,
        "generation_gap": -2600,
        "alarm": "Erzeugungsdefizit: Im System fehlt elektrische Leistung.",
    },
    "Ausfall Umspannwerk": {
        "description": "Ein 380/110-kV-Umspannwerk fällt aus. Übertragungskapazität und Redundanz sinken.",
        "frequency": 49.99,
        "north_south": 96,
        "positive_reserve": 1700,
        "negative_reserve": 1500,
        "redispatch_cost": 115000,
        "generation_gap": -250,
        "alarm": "Ausfall eines kritischen 380/110-kV-Umspannwerks. Verbleibende Übertragungswege werden stärker belastet.",
    },
    "Nord-Süd-Gefälle": {
        "description": "Hohe Einspeisung im Norden trifft auf hohen Verbrauch im Süden.",
        "frequency": 50.01,
        "north_south": 108,
        "positive_reserve": 1600,
        "negative_reserve": 1300,
        "redispatch_cost": 96000,
        "generation_gap": 0,
        "alarm": "Nord-Süd-Engpass: Der Leistungsfluss überschreitet die angenommene Leitungskapazität.",
    },
}

# ============================================================
# 4. HILFSFUNKTIONEN
# ============================================================

def frequency_status(value):
    if value < FREQUENCY_MIN or value > FREQUENCY_MAX:
        return "Kritisch"
    if abs(value - 50.0) > 0.08:
        return "Warnung"
    return "Normal"


def line_status(value):
    if value >= LINE_LIMIT:
        return "Kritisch"
    if value >= LINE_WARNING:
        return "Warnung"
    return "Normal"


def status_color(status):
    return {
        "Normal": COLOR_NORMAL,
        "Warnung": COLOR_WARNING,
        "Kritisch": COLOR_CRITICAL,
    }.get(status, COLOR_MUTED)


def number_de(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def euro(value):
    return f"{value:,.0f} €".replace(",", ".")


def make_chart_layout(fig, y_title, y_range=None):
    fig.update_layout(
        height=CHART_HEIGHT,
        margin=CHART_MARGIN,
        yaxis_title=y_title,
        xaxis_title=None,
        paper_bgcolor=COLOR_PANEL,
        plot_bgcolor=COLOR_PANEL,
        font=dict(color=COLOR_TEXT, family=FONT_BODY),
        hovermode="x unified",
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, color=COLOR_MUTED, linecolor=COLOR_BORDER)
    fig.update_yaxes(
        gridcolor=COLOR_GRID,
        zerolinecolor=COLOR_BORDER,
        color=COLOR_MUTED,
        range=y_range,
    )
    return fig


# ============================================================
# 5. SITZUNGSZUSTAND
# ============================================================

if "scenario_name" not in st.session_state:
    st.session_state.scenario_name = "Normalbetrieb"
if "applied_action" not in st.session_state:
    st.session_state.applied_action = "Noch kein Eingriff"
if "action_effect" not in st.session_state:
    st.session_state.action_effect = "Es wurde noch keine Maßnahme ausgelöst."
if "action_log" not in st.session_state:
    st.session_state.action_log = []


def choose_scenario():
    st.session_state.scenario_name = st.session_state.scenario_picker
    st.session_state.applied_action = "Noch kein Eingriff"
    st.session_state.action_effect = "Szenario geladen. Es wurde noch keine Maßnahme ausgelöst."
    st.session_state.action_log = []


# ============================================================
# 6. SIDEBAR
# ============================================================

st.sidebar.markdown('<div class="eyebrow">Leitstelle · 380 kV</div>', unsafe_allow_html=True)
st.sidebar.title("Netzbetrieb")
st.sidebar.caption("Übertragungsnetzbetreiber")

st.sidebar.selectbox(
    "Betriebsszenario",
    list(SCENARIOS.keys()),
    key="scenario_picker",
    on_change=choose_scenario,
)

scenario_name = st.session_state.scenario_name
scenario = SCENARIOS[scenario_name]

st.sidebar.markdown("---")
st.sidebar.markdown("**Simulationszeit**")
st.sidebar.write(now.strftime("%d.%m.%Y · %H:%M Uhr"))
st.sidebar.markdown("---")
st.sidebar.caption(
    "Prototyp mit synthetischen Beispieldaten. "
    "Die Werte bilden keine reale Netzsituation ab."
)

# ============================================================
# 7. AKTUELLEN SIMULATIONSZUSTAND BERECHNEN
# ============================================================

frequency = float(scenario["frequency"])
line_loading = float(scenario["north_south"])
positive_reserve = float(scenario["positive_reserve"])
negative_reserve = float(scenario["negative_reserve"])
redispatch_cost = float(scenario["redispatch_cost"])

if st.session_state.applied_action == "Positive Regelleistung":
    frequency = min(50.0, frequency + 0.10)
    positive_reserve = max(0, positive_reserve - 500)
elif st.session_state.applied_action == "Negative Regelleistung":
    frequency = max(50.0, frequency - 0.10)
    negative_reserve = max(0, negative_reserve - 500)
elif st.session_state.applied_action == "Redispatch":
    line_loading = max(55, line_loading - 24)
    redispatch_cost += 18000
elif st.session_state.applied_action == "Netzreserve":
    frequency = min(50.0, frequency + 0.07)
    positive_reserve = max(0, positive_reserve - 350)
    redispatch_cost += 12000

freq_state = frequency_status(frequency)
line_state = line_status(line_loading)

overall_status = "Normal"
if "Kritisch" in [freq_state, line_state]:
    overall_status = "Kritisch"
elif "Warnung" in [freq_state, line_state] or scenario_name != "Normalbetrieb":
    overall_status = "Warnung"

# ============================================================
# 8. KOPFBEREICH
# ============================================================

st.markdown('<div class="eyebrow">Systemführung / Lageübersicht</div>', unsafe_allow_html=True)
st.title("Übertragungsnetz – Netzleitstand")
st.caption("Frequenzhaltung, Engpassmanagement und Systembilanz")

st.markdown(
    f'<div class="status-strip">'
    f'<strong style="color:{status_color(overall_status)}">{overall_status.upper()}</strong>'
    f' &nbsp;·&nbsp; {scenario_name} &nbsp;·&nbsp; '
    f'Simulationsstand {now.strftime("%d.%m.%Y, %H:%M Uhr")}'
    f'</div>',
    unsafe_allow_html=True,
)

# ============================================================
# 9. ÜNB-KENNZAHLEN
# ============================================================

st.markdown('<div class="eyebrow">Aktuelle Systemkennzahlen</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Netzfrequenz",
    f"{number_de(frequency, 2)} Hz",
    f"Grenzband {number_de(FREQUENCY_MIN, 1)}–{number_de(FREQUENCY_MAX, 1)} Hz",
    delta_color="off",
)
k2.metric(
    "Nord-Süd-Leitung",
    f"{number_de(line_loading)} %",
    f"Warnung ab {LINE_WARNING} % · Grenze {LINE_LIMIT} %",
    delta_color="inverse" if line_loading >= LINE_WARNING else "off",
)
k3.metric(
    "Positive Regelleistung",
    f"{number_de(positive_reserve)} MW",
    "Bei Unterproduktion",
    delta_color="off",
)
k4.metric(
    "Negative Regelleistung",
    f"{number_de(negative_reserve)} MW",
    "Bei Überproduktion",
    delta_color="off",
)

k5, k6, k7, k8 = st.columns(4)
k5.metric("Redispatch-Kosten", euro(redispatch_cost), "Simulierter Tageswert")
k6.metric("Frequenzstatus", freq_state, "Zielwert 50,00 Hz")
k7.metric("Leitungsstatus", line_state, "Nord-Süd-Korridor")
k8.metric("Aktive Maßnahme", st.session_state.applied_action, "Bedienereingriff")

st.divider()

# ============================================================
# 10. ZEITVERLÄUFE DER LETZTEN 24 STUNDEN
# ============================================================

st.markdown('<div class="eyebrow">Zeitlicher Verlauf · letzte 24 Stunden</div>', unsafe_allow_html=True)
left, right = st.columns([1.55, 1])

time_axis = pd.date_range(end=now, periods=24, freq="h")
noise = np.random.default_rng(RANDOM_SEED)
frequency_series = 50 + noise.normal(0, 0.025, 24)
line_series = 65 + 9 * np.sin(np.linspace(-1.5, 2.5, 24)) + noise.normal(0, 3, 24)

frequency_series[-5:] += (scenario["frequency"] - 50.0) * np.linspace(0.25, 1, 5)
line_series[-5:] += (scenario["north_south"] - 70) * np.linspace(0.25, 1, 5)

if st.session_state.applied_action == "Positive Regelleistung":
    frequency_series[-3:] += np.linspace(0.02, frequency - scenario["frequency"], 3)
elif st.session_state.applied_action == "Negative Regelleistung":
    frequency_series[-3:] += np.linspace(-0.02, frequency - scenario["frequency"], 3)
elif st.session_state.applied_action == "Redispatch":
    line_series[-3:] -= np.linspace(5, 24, 3)

frequency_df = pd.DataFrame({"Zeit": time_axis, "Frequenz": frequency_series})
line_df = pd.DataFrame({"Zeit": time_axis, "Auslastung": line_series})

with left:
    st.subheader("Netzfrequenz")
    fig_freq = go.Figure()
    fig_freq.add_hrect(
        y0=FREQUENCY_MIN, y1=FREQUENCY_MAX,
        fillcolor=COLOR_NORMAL, opacity=0.12, line_width=0,
    )
    fig_freq.add_hline(
        y=50.0, line_dash="dot", line_color=COLOR_NORMAL,
        annotation_text="Sollwert 50 Hz",
        annotation_font_color=COLOR_MUTED,
    )
    fig_freq.add_trace(go.Scatter(
        x=frequency_df["Zeit"],
        y=frequency_df["Frequenz"],
        mode="lines",
        name="Frequenz",
        line=dict(color=COLOR_ACCENT, width=CHART_LINE_WIDTH),
    ))
    make_chart_layout(fig_freq, "Hz", [49.7, 50.3])
    st.plotly_chart(fig_freq, use_container_width=True)

with right:
    st.subheader("Nord-Süd-Korridor")
    fig_line = go.Figure()
    fig_line.add_hrect(
        y0=LINE_WARNING, y1=LINE_LIMIT,
        fillcolor=COLOR_WARNING, opacity=0.12, line_width=0,
    )
    fig_line.add_hrect(
        y0=LINE_LIMIT, y1=120,
        fillcolor=COLOR_CRITICAL, opacity=0.12, line_width=0,
    )
    fig_line.add_hline(
        y=LINE_LIMIT, line_dash="dash", line_color=COLOR_CRITICAL,
        annotation_text="Grenze 100 %",
        annotation_font_color=COLOR_MUTED,
    )
    fig_line.add_trace(go.Scatter(
        x=line_df["Zeit"],
        y=line_df["Auslastung"],
        mode="lines",
        name="Auslastung",
        line=dict(color=COLOR_BLUE, width=CHART_LINE_WIDTH),
        fill="tozeroy",
        fillcolor="rgba(120,169,189,0.08)",
    ))
    make_chart_layout(fig_line, "Auslastung (%)", [0, 120])
    st.plotly_chart(fig_line, use_container_width=True)

st.divider()

# ============================================================
# 11. LAGEBILD UND ALARMIERUNG
# ============================================================

st.markdown('<div class="eyebrow">Lagebild</div>', unsafe_allow_html=True)
overview_col, alarm_col = st.columns([1, 1.2])

with overview_col:
    st.subheader("Aktuelles Szenario")
    st.markdown(
        f'<div class="panel">{scenario["description"]}</div>',
        unsafe_allow_html=True,
    )

    if scenario_name == "Ausfall Umspannwerk":
        st.markdown(f"""
        <div class="panel">
            <div class="small-label">Betroffenes Betriebsmittel</div>
            <div class="big-number">UW Nordost</div>
            <div class="muted">380/110-kV-Umspannung · außer Betrieb</div>
            <p>Die Übertragung über diesen Netzknoten entfällt. Der Leistungsfluss verteilt sich auf verbleibende Verbindungen.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Nord-Süd-Gefälle":
        st.markdown(f"""
        <div class="panel">
            <div class="small-label">Netzschwerpunkt</div>
            <div class="big-number">Nord → Süd</div>
            <div class="muted">Hohe Einspeisung im Norden · hoher Bedarf im Süden</div>
            <p>Der Engpass entsteht durch den räumlichen Unterschied zwischen Erzeugung und Verbrauch.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Überproduktion":
        st.markdown(f"""
        <div class="panel">
            <div class="small-label">Systembilanz</div>
            <div class="big-number">+2.200 MW</div>
            <div class="muted">Synthetischer Erzeugungsüberschuss</div>
            <p>Die Frequenz steigt. Negative Regelleistung kann überschüssige Leistung aus dem System nehmen.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Unterproduktion":
        st.markdown(f"""
        <div class="panel">
            <div class="small-label">Systembilanz</div>
            <div class="big-number">−2.600 MW</div>
            <div class="muted">Synthetisches Erzeugungsdefizit</div>
            <p>Die Frequenz sinkt. Positive Regelleistung und gegebenenfalls Netzreserve erhöhen die Einspeisung.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="panel">
            <div class="small-label">Systembilanz</div>
            <div class="big-number">Ausgeglichen</div>
            <div class="muted">Keine aktive Großstörung</div>
            <p>Frequenz und Leitungsauslastung befinden sich im normalen Betriebsbereich.</p>
        </div>
        """, unsafe_allow_html=True)

with alarm_col:
    st.subheader("Meldungen und Ereignisse")
    if scenario["alarm"]:
        alarm_data = pd.DataFrame([{
            "Zeit": now.strftime("%H:%M"),
            "Priorität": "Kritisch" if scenario_name in ["Ausfall Umspannwerk", "Nord-Süd-Gefälle"] else "Warnung",
            "Ursache": scenario["alarm"],
            "Mögliche Maßnahme": (
                "Redispatch, Netzreserve und Lastflussverlagerung"
                if scenario_name in ["Ausfall Umspannwerk", "Nord-Süd-Gefälle"]
                else "Regelleistung abrufen und Erzeugung anpassen"
            ),
            "Status": "Beobachtung",
        }])
    else:
        alarm_data = pd.DataFrame([{
            "Zeit": now.strftime("%H:%M"),
            "Priorität": "Information",
            "Ursache": "Keine aktive Störung im ausgewählten Szenario.",
            "Mögliche Maßnahme": "Keine Maßnahme erforderlich.",
            "Status": "Normal",
        }])

    st.dataframe(alarm_data, hide_index=True, use_container_width=True)

    st.subheader("Betriebliche Grenzwerte")
    limits = pd.DataFrame([
        ["Netzfrequenz", "49,80–50,20 Hz", f"{number_de(frequency, 2)} Hz", freq_state],
        ["Nord-Süd-Leitung", "< 100 %", f"{number_de(line_loading)} %", line_state],
        ["Positive Regelleistung", "> 0 MW", f"{number_de(positive_reserve)} MW", "Normal" if positive_reserve > 0 else "Kritisch"],
        ["Negative Regelleistung", "> 0 MW", f"{number_de(negative_reserve)} MW", "Normal" if negative_reserve > 0 else "Kritisch"],
    ], columns=["Kennzahl", "Grenzwert", "Aktuell", "Zustand"])
    st.dataframe(limits, hide_index=True, use_container_width=True)

st.divider()

# ============================================================
# 12. OPERATIVE EINGRIFFE
# ============================================================

st.markdown('<div class="eyebrow">Operative Eingriffe</div>', unsafe_allow_html=True)
st.subheader("Maßnahme auswählen")
st.write(
    "Die Bedienelemente simulieren die fachliche Wirkung eines Eingriffs. "
    "Es werden keine realen Anlagen gesteuert."
)

action_col, detail_col = st.columns([1, 1.25])

with action_col:
    action = st.selectbox(
        "Eingriff des ÜNB",
        [
            "Positive Regelleistung",
            "Negative Regelleistung",
            "Redispatch",
            "Netzreserve",
        ],
    )

    action_details = {
        "Positive Regelleistung": (
            "Leistungserhöhung",
            "Bei Unterproduktion beziehungsweise sinkender Frequenz.",
            "Die verfügbare positive Regelleistung wird reduziert; die Frequenz bewegt sich in Richtung 50 Hz.",
        ),
        "Negative Regelleistung": (
            "Leistungsreduzierung",
            "Bei Überproduktion beziehungsweise steigender Frequenz.",
            "Die verfügbare negative Regelleistung wird reduziert; die Frequenz bewegt sich in Richtung 50 Hz.",
        ),
        "Redispatch": (
            "Erzeugung räumlich verlagern",
            "Bei drohender oder bestehender Leitungsüberlastung.",
            "Die Auslastung des Nord-Süd-Korridors sinkt. Redispatch-Kosten steigen.",
        ),
        "Netzreserve": (
            "Zusätzliche Erzeugung aktivieren",
            "Bei länger anhaltendem Leistungsdefizit oder fehlender Erzeugungsleistung.",
            "Zusätzliche Leistung wird bereitgestellt; die Frequenz stabilisiert sich. Kosten steigen.",
        ),
    }

    action_title, action_target, action_effect = action_details[action]

    st.markdown(f"""
    <div class="panel">
        <div class="small-label">Ziel des Eingriffs</div>
        <div class="big-number" style="font-size:1.12rem">{action_title}</div>
        <p>{action_target}</p>
    </div>
    """, unsafe_allow_html=True)

    execute = st.button("Eingriff auslösen", use_container_width=True)

with detail_col:
    st.markdown("**Erwartete Wirkung im Simulationsmodell**")
    st.markdown(
        f'<div class="panel">{action_effect}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("**Wirkung des letzten Eingriffs**")
    st.markdown(
        f'<div class="panel">{st.session_state.action_effect}</div>',
        unsafe_allow_html=True,
    )

if execute:
    before_frequency = frequency
    before_line = line_loading
    before_cost = redispatch_cost

    after_frequency = before_frequency
    after_line = before_line
    after_cost = before_cost

    if action == "Positive Regelleistung":
        after_frequency = min(50.0, before_frequency + 0.10)
    elif action == "Negative Regelleistung":
        after_frequency = max(50.0, before_frequency - 0.10)
    elif action == "Redispatch":
        after_line = max(55, before_line - 24)
        after_cost += 18000
    elif action == "Netzreserve":
        after_frequency = min(50.0, before_frequency + 0.07)
        after_cost += 12000

    st.session_state.applied_action = action
    st.session_state.action_effect = action_effect
    st.session_state.action_log.insert(0, {
        "Zeit": now.strftime("%H:%M:%S"),
        "Eingriff": action,
        "Frequenz vorher": f"{number_de(before_frequency, 2)} Hz",
        "Frequenz nachher": f"{number_de(after_frequency, 2)} Hz",
        "Leitung vorher": f"{number_de(before_line)} %",
        "Leitung nachher": f"{number_de(after_line)} %",
        "Kosten vorher": euro(before_cost),
        "Kosten nachher": euro(after_cost),
    })
    st.rerun()

if st.session_state.action_log:
    st.subheader("Eingriffsprotokoll")
    st.dataframe(
        pd.DataFrame(st.session_state.action_log),
        hide_index=True,
        use_container_width=True,
    )

# ============================================================
# 13. HINWEIS ZUM PROTOTYP
# ============================================================

st.divider()
st.caption(
    "Prototyp für die Lehrveranstaltung. Alle Werte und Wirkungen sind synthetisch. "
    "Die Simulation bildet weder ein physikalisches Lastflussmodell noch eine echte "
    "Frequenz- oder Netzsicherheitsberechnung ab. Nicht enthalten sind unter anderem "
    "Schutztechnik, Blindleistungsregelung und die europäische Verbundnetzführung."
)