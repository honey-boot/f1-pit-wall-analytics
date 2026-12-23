"""Database helper for the Streamlit app (reads from MySQL, never the API)."""
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text

from config import DB_URL


@st.cache_resource
def get_engine():
    """One shared connection pool for the whole app."""
    return create_engine(DB_URL, pool_pre_ping=True)


@st.cache_data(ttl=600)
def run_query(sql, params=None):
    """Run a SELECT and return a DataFrame (cached for 10 minutes)."""
    with get_engine().connect() as conn:
        return pd.read_sql(text(sql), conn, params=params)