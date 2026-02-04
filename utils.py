# utils.py
import streamlit as st
from config import CURRENCY_SYMBOL, BRANDING_FOOTER

def format_currency(value):
    return f"{CURRENCY_SYMBOL}{value:,.0f}"

def load_css():
    st.markdown('''
        <style>
        .stMetric {
            background-color: #262730;
            border: 1px solid #464b59;
            padding: 15px;
            border-radius: 10px;
        }
        [data-testid="stMetricValue"] {
            color: #00e676 !important;
            font-weight: 700;
        }
        [data-testid="stMetricLabel"] {
            color: #e0e0e0 !important;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 5rem;
        }
        </style>
    ''', unsafe_allow_html=True)

def show_branding():
    html = "<div style='position: fixed; bottom: 0; width: 100%; text-align: center; color: #888; padding: 10px; background-color: #0e1117; left: 0; z-index: 999;'>"
    html += BRANDING_FOOTER
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)
