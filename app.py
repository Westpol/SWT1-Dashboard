import streamlit as st

st.set_page_config(
    page_title="GridControl",
    page_icon="⚡",
    layout="wide"
)

st.title("Übertragungsnetz – Leitstellenübersicht")

st.subheader("Aktuelle Netzsituation")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Netzfrequenz", "49.98 Hz", "-0.02 Hz")
col2.metric("Netzauslastung", "87 %", "+5 %")
col3.metric("Redispatch", "1.240 MW", "+120 MW")
col4.metric("Systemstatus", "Normal")

st.divider()

st.header("Netzauslastung")

# More dashboard components go here
