import streamlit as st
import pydeck
import pandas as pd

grid = st.grid(columns=3, border=True, wrap=False)

df = pd.DataFrame({'date':['20.11.2026', '21.11.2026', '22.11.2026', '23.11.2026'], 'second_column': [1,2,3,4]})
grid.line_chart(df.rename(columns={'date':'index'}).set_index('index'))
action = grid.menu_button("Redispatch", options="")