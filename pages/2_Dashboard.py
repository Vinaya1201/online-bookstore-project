import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- Page Configuration ---
st.set_page_config(
    page_title="Data Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- Data Loading and Caching ---
# RENAMED function to force a cache clear
@st.cache_data
def load_production_data():
    """
    Loads, cleans, and prepares the book data.
    """
    try:
        df = pd.read_csv('books.csv', on_bad_lines='skip')
    except FileNotFoundError:
        st.error("Error: 'books.csv' file not found.")
        return pd.DataFrame()
    
    df.columns = df.columns.str.strip() # Clean column names
    
    # --- NEW ROBUST FIX FOR ISBN13 ---
    if 'isbn13' in df.columns:
        df['isbn13'] = df['isbn13'].fillna(0)
        df['isbn13'] = df['isbn13'].astype('Int64')
        df['isbn13'] = df['isbn13'].astype(str)
        df['isbn13'] = df['isbn13'].replace('0', '')
    
    if 'publication_date' in df.columns:
        df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')
        df['publication_year'] = df['publication_date'].dt.year
    else:
        df['publication_year'] = None

    if 'language_code' in df.columns:
        df['language_code'] = df['language_code'].replace(['eng', 'en-US', 'en-GB'], 'English')
    
    return df

# Load data with the new function
df = load_production_data()

# --- Title ---
st.title("📊 Data Dashboard")
st.write("This page shows high-level statistics about the book dataset.")

if not df.empty:
    # --- Key Metrics (Top Row) ---
    st.header("At a Glance")
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Books", f"{df.shape[0]:,}")
    col2.metric("Average Rating", f"{df['average_rating'].mean():.2f} ⭐")
    col3.metric("Total Authors", f"{df['authors'].nunique():,}")

    st.markdown("---") 

    # --- Main Dashboard (2 Columns) ---
    main_col1, main_col2 = st.columns(2)

    with main_col1:
        st.subheader("Distribution of Book Ratings")
        fig1, ax1 = plt.subplots()
        sns.histplot(df['average_rating'], bins=30, kde=True, ax=ax1)
        st.pyplot(fig1)

    with main_col2:
        st.subheader("Book Count by Language")
        if 'language_code' in df.columns:
            lang_counts = df['language_code'].value_counts()
            top_5_lang = lang_counts.head(5)
            st.bar_chart(top_5_lang)
        else:
            st.write("Language code data not available.")
else:
    st.warning("Data could not be loaded. Please check your 'books.csv' file.")