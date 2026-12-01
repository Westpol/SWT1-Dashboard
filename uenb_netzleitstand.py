import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime

# ------------------------------------------------------------
# Seitenkonfiguration
# ------------------------------------------------------------
st.set_page_config(
    page_title="ÜNB | Netzleitstand",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Gestaltung: bewusst zurückhaltend und redaktionell
# ------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background: #f3f1ec;
        color: #242a2d;
    }
    [data-testid="stSidebar"] {
        background: #e9e6df;
        border-right: 1px solid #d5d0c6;
    }
    h1, h2, h3 {
        color: #242a2d;
        letter-spacing: -0.035em;
    }
    h1 { font-size: 2.15rem !important; font-weight: 700 !important; }
    h2 { font-size: 1.35rem !important; font-weight: 700 !important; }
    h3 { font-size: 1.02rem !important; font-weight: 700 !important; }
    [data-testid="stMetric"] {
        background: #fbfaf7;
        border: 1px solid #d9d5cc;
        border-radius: 5px;
        padding: 14px 16px;
        min-height: 112px;
    }
    [data-testid="stMetricLabel"] {
        color: #626a6d;
        font-size: 0.82rem;
    }
    [data-testid="stMetricValue"] {
        color: #242a2d;
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.65rem;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.78rem;
    }
    .eyebrow {
        color: #a64b25;
        text-transform: uppercase;
        letter-spacing: .13em;
        font-size: .72rem;
        font-weight: 700;
        margin-bottom: .35rem;
    }
    .status-strip {
        background: #fbfaf7;
        border: 1px solid #d9d5cc;
        border-left: 5px solid #b66a36;
        padding: 11px 15px;
        margin: 12px 0 20px 0;
        color: #41494c;
        font-size: .9rem;
    }
    .panel {
        background: #fbfaf7;
        border: 1px solid #d9d5cc;
        border-radius: 5px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }
    .small-label {
        color: #72797a;
        text-transform: uppercase;
        letter-spacing: .09em;
        font-size: .68rem;
        font-weight: 700;
    }
    .big-number {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.5rem;
        font-weight: 600;
        margin-top: 5px;
    }
    .muted {
        color: #707779;
        font-size: .82rem;
    }
    div.stButton > button {
        border-radius: 4px;
        border: 1px solid #a64b25;
        background: #a64b25;
        color: white;
        font-weight: 600;
        min-height: 2.6rem;
    }
    div.stButton > button:hover {
        background: #873d20;
        border-color: #873d20;
        color: white;
    }
    hr { border-color: #d9d5cc; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# Fachliche Konstanten und synthetische Ausgangsdaten
# ------------------------------------------------------------
SEED = 17
rng = np.random.default_rng(SEED)
now = datetime.now().replace(minute=0, second=0, microsecond=0)

FREQ_MIN = 49.8
FREQ_MAX = 50.2
LINE_WARNING = 80
LINE_LIMIT = 100

SCENARIOS = {
    "Normalbetrieb": {
        "description": "Ausgeglichene Erzeugung und Verbrauch. Keine größere Netzstörung.",
        "frequency": 50.00,
        "north_south": 72,
        "positive_reserve": 1800,
        "negative_reserve": 1600,
        "redispatch_cost": 42000,
        "generation_gap": 0,
        "alarm": None,
    },
    "Überproduktion": {
        "description": "Die Einspeisung übersteigt den aktuellen Verbrauch. Die Frequenz steigt.",
        "frequency": 50.16,
        "north_south": 78,
        "positive_reserve": 1500,
        "negative_reserve": 900,
        "redispatch_cost": 58000,
        "generation_gap": 2200,
        "alarm": "Erzeugungsüberschuss: Einspeisung liegt über dem Verbrauch.",
    },
    "Unterproduktion": {
        "description": "Ein Erzeugungsdefizit führt zu einer sinkenden Netzfrequenz.",
        "frequency": 49.84,
        "north_south": 83,
        "positive_reserve": 950,
        "negative_reserve": 1700,
        "redispatch_cost": 61000,
        "generation_gap": -2600,
        "alarm": "Erzeugungsdefizit: Es fehlt elektrische Leistung im System.",
    },
    "Ausfall Umspannwerk": {
        "description": "Ein 380/110-kV-Umspannwerk fällt aus. Übertragungskapazität und Redundanz sinken.",
        "frequency": 49.99,
        "north_south": 96,
        "positive_reserve": 1700,
        "negative_reserve": 1500,
        "redispatch_cost": 115000,
        "generation_gap": -250,
        "alarm": "Ausfall eines kritischen 380/110-kV-Umspannwerks. Ersatzpfade werden stärker belastet.",
    },
    "Nord-Süd-Gefälle": {
        "description": "Hohe Wind-Einspeisung im Norden trifft auf hohen Verbrauch im Süden.",
        "frequency": 50.01,
        "north_south": 108,
        "positive_reserve": 1600,
        "negative_reserve": 1300,
        "redispatch_cost": 96000,
        "generation_gap": 0,
        "alarm": "Nord-Süd-Engpass: Der Leistungsfluss überschreitet die zulässige Leitungskapazität.",
    },
}

# ------------------------------------------------------------
# Zustandsbewertung
# ------------------------------------------------------------
def frequency_status(value):
    if value < FREQ_MIN or value > FREQ_MAX:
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
        "Normal": "#55745e",
        "Warnung": "#b47732",
        "Kritisch": "#ad493c",
    }.get(status, "#707779")


def euro(value):
    return f"{value:,.0f} €".replace(",", ".")


def number_de(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", "X").replace(".", ",").replace("X", ".")


# ------------------------------------------------------------
# Szenario und Maßnahmen in der Session verwalten
# ------------------------------------------------------------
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


# ------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------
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

# ------------------------------------------------------------
# Simulationszustand: Basiswerte plus Maßnahmenwirkung
# ------------------------------------------------------------
frequency = scenario["frequency"]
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

# ------------------------------------------------------------
# Kopfbereich
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">Systemführung / Lageübersicht</div>', unsafe_allow_html=True)
st.title("Übertragungsnetz – Netzleitstand")
st.caption("Frequenzhaltung, Engpassmanagement und Systembilanz")

overall_status = "Normal"
if "Kritisch" in [freq_state, line_state]:
    overall_status = "Kritisch"
elif "Warnung" in [freq_state, line_state] or scenario_name != "Normalbetrieb":
    overall_status = "Warnung"

st.markdown(
    f'<div class="status-strip">'
    f'<strong style="color:{status_color(overall_status)}">{overall_status.upper()}</strong>'
    f' &nbsp;·&nbsp; {scenario_name} &nbsp;·&nbsp; '
    f'Simulationsstand {now.strftime("%d.%m.%Y, %H:%M Uhr")}'
    f'</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# Kennzahlen: ÜNB-Pflichtinhalte
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">Aktuelle Systemkennzahlen</div>', unsafe_allow_html=True)

k1, k2, k3, k4 = st.columns(4)
k1.metric(
    "Netzfrequenz",
    f"{number_de(frequency, 2)} Hz",
    f"Grenzband {number_de(FREQ_MIN, 1)}–{number_de(FREQ_MAX, 1)} Hz",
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
k6.metric("Frequenzstatus", freq_state, f"Zielwert 50,00 Hz")
k7.metric("Leitungsstatus", line_state, "Nord–Süd-Korridor")
k8.metric("Aktive Maßnahme", st.session_state.applied_action, "Bedienereingriff")

st.divider()

# ------------------------------------------------------------
# Zeitreihen der letzten 24 Stunden
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">Zeitlicher Verlauf</div>', unsafe_allow_html=True)
left, right = st.columns([1.55, 1])

time_axis = pd.date_range(end=now, periods=24, freq="h")
noise = np.random.default_rng(SEED)
frequency_series = 50 + noise.normal(0, 0.025, 24)
line_series = 65 + 9 * np.sin(np.linspace(-1.5, 2.5, 24)) + noise.normal(0, 3, 24)

# Szenario wirkt sich im letzten Teil des Verlaufs aus.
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
    fig_freq.add_hrect(y0=FREQ_MIN, y1=FREQ_MAX, fillcolor="#dce6dc", opacity=0.55, line_width=0)
    fig_freq.add_hline(y=50.0, line_dash="dot", line_color="#55745e", annotation_text="Sollwert 50 Hz")
    fig_freq.add_trace(go.Scatter(
        x=frequency_df["Zeit"], y=frequency_df["Frequenz"],
        mode="lines", name="Frequenz",
        line=dict(color="#a64b25", width=2.5),
    ))
    fig_freq.update_layout(
        height=300, margin=dict(l=8, r=8, t=15, b=8),
        yaxis_title="Hz", xaxis_title=None,
        paper_bgcolor="#fbfaf7", plot_bgcolor="#fbfaf7",
        showlegend=False, hovermode="x unified",
    )
    fig_freq.update_xaxes(showgrid=False)
    fig_freq.update_yaxes(gridcolor="#e7e3db", range=[49.7, 50.3])
    st.plotly_chart(fig_freq, use_container_width=True)

with right:
    st.subheader("Nord-Süd-Korridor")
    fig_line = go.Figure()
    fig_line.add_hrect(y0=LINE_WARNING, y1=LINE_LIMIT, fillcolor="#f1e5d1", opacity=0.65, line_width=0)
    fig_line.add_hrect(y0=LINE_LIMIT, y1=120, fillcolor="#efd9d5", opacity=0.65, line_width=0)
    fig_line.add_hline(y=LINE_LIMIT, line_dash="dash", line_color="#ad493c", annotation_text="Grenze 100 %")
    fig_line.add_trace(go.Scatter(
        x=line_df["Zeit"], y=line_df["Auslastung"],
        mode="lines", name="Auslastung",
        line=dict(color="#4c6874", width=2.5),
        fill="tozeroy", fillcolor="rgba(76,104,116,0.10)",
    ))
    fig_line.update_layout(
        height=300, margin=dict(l=8, r=8, t=15, b=8),
        yaxis_title="Auslastung (%)", xaxis_title=None,
        paper_bgcolor="#fbfaf7", plot_bgcolor="#fbfaf7",
        showlegend=False, hovermode="x unified",
    )
    fig_line.update_xaxes(showgrid=False)
    fig_line.update_yaxes(gridcolor="#e7e3db", range=[0, 120])
    st.plotly_chart(fig_line, use_container_width=True)

st.divider()

# ------------------------------------------------------------
# Lagebild und Alarmierung
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">Lagebild</div>', unsafe_allow_html=True)
overview_col, alarm_col = st.columns([1, 1.2])

with overview_col:
    st.subheader("Aktuelles Szenario")
    st.markdown(f'<div class="panel">{scenario["description"]}</div>', unsafe_allow_html=True)

    if scenario_name == "Ausfall Umspannwerk":
        st.markdown("""
        <div class="panel">
            <div class="small-label">Betroffenes Betriebsmittel</div>
            <div class="big-number">UW Nordost</div>
            <div class="muted">380/110-kV-Umspannung · außer Betrieb</div>
            <p>Die Übertragung über diesen Netzknoten entfällt. Der Leistungsfluss verteilt sich auf verbleibende Verbindungen.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Nord-Süd-Gefälle":
        st.markdown("""
        <div class="panel">
            <div class="small-label">Netzschwerpunkt</div>
            <div class="big-number">Nord → Süd</div>
            <div class="muted">Hohe Einspeisung im Norden · hoher Bedarf im Süden</div>
            <p>Der Engpass entsteht durch den räumlichen Unterschied zwischen Erzeugung und Verbrauch.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Überproduktion":
        st.markdown("""
        <div class="panel">
            <div class="small-label">Systembilanz</div>
            <div class="big-number">+2.200 MW</div>
            <div class="muted">Synthetischer Erzeugungsüberschuss</div>
            <p>Die Frequenz steigt. Negative Regelleistung kann überschüssige Leistung aus dem System nehmen.</p>
        </div>
        """, unsafe_allow_html=True)
    elif scenario_name == "Unterproduktion":
        st.markdown("""
        <div class="panel">
            <div class="small-label">Systembilanz</div>
            <div class="big-number">−2.600 MW</div>
            <div class="muted">Synthetisches Erzeugungsdefizit</div>
            <p>Die Frequenz sinkt. Positive Regelleistung und gegebenenfalls Netzreserve erhöhen die Einspeisung.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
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

# ------------------------------------------------------------
# Eingriffe: Ziel, Stellgröße und simulierte Wirkung
# ------------------------------------------------------------
st.markdown('<div class="eyebrow">Operative Eingriffe</div>', unsafe_allow_html=True)
st.subheader("Maßnahme auswählen")
st.write(
    "Die folgenden Bedienelemente simulieren die fachliche Wirkung eines Eingriffs. "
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
    title, target, effect = action_details[action]

    st.markdown(f"""
    <div class="panel">
        <div class="small-label">Ziel des Eingriffs</div>
        <div class="big-number" style="font-size:1.15rem">{title}</div>
        <p>{target}</p>
    </div>
    """, unsafe_allow_html=True)

    execute = st.button("Eingriff auslösen", use_container_width=True)

with detail_col:
    st.markdown("**Erwartete Wirkung laut Simulationsmodell**")
    st.markdown(f'<div class="panel">{effect}</div>', unsafe_allow_html=True)
    st.markdown("**Letzter Eingriff**")
    st.markdown(f'<div class="panel">{st.session_state.action_effect}</div>', unsafe_allow_html=True)

if execute:
    before_frequency = frequency
    before_line = line_loading
    before_cost = redispatch_cost

    # Erwartete Werte nach dem Eingriff für das Protokoll berechnen.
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
    st.session_state.action_effect = effect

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
    st.dataframe(pd.DataFrame(st.session_state.action_log), hide_index=True, use_container_width=True)

# ------------------------------------------------------------
# Fußbereich und fachliche Abgrenzung
# ------------------------------------------------------------
st.divider()
st.caption(
    "Prototyp für die Lehrveranstaltung. Alle Werte und Wirkungen sind synthetisch. "
    "Die Simulation bildet weder ein physikalisches Lastflussmodell noch eine echte "
    "Frequenz- oder Netzsicherheitsberechnung ab. Nicht enthalten sind unter anderem "
    "Schutztechnik, Blindleistungsregelung und die europäische Verbundnetzführung."
)
