import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- Page Configuration ---
st.set_page_config(
    page_title="Online Book Store",
    page_icon="📚",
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
        st.error("Error: 'books.csv' file not found. Make sure it's in the same folder as 'app.py'.")
        return pd.DataFrame()
    
    df.columns = df.columns.str.strip() # Clean column names
    
    # --- NEW ROBUST FIX FOR ISBN13 ---
    if 'isbn13' in df.columns:
        # 1. Fill any missing values with 0
        df['isbn13'] = df['isbn13'].fillna(0)
        # 2. Convert to a nullable integer (which handles big numbers)
        df['isbn13'] = df['isbn13'].astype('Int64')
        # 3. Convert to a string
        df['isbn13'] = df['isbn13'].astype(str)
        # 4. Replace the '0's (that were NaNs) with an empty string
        df['isbn13'] = df['isbn13'].replace('0', '')
    
    if 'publication_date' in df.columns:
        df['publication_date'] = pd.to_datetime(df['publication_date'], errors='coerce')
        df['publication_year'] = df['publication_date'].dt.year
    else:
        df['publication_year'] = None

    if 'language_code' in df.columns:
        df['language_code'] = df['language_code'].replace(['eng', 'en-US', 'en-GB'], 'English')
    
    return df

# --- Title and Introduction ---
st.title("📖 Welcome to the Online Book Store!")

st.markdown("""
Welcome to our digital book platform. This project is a multi-page Streamlit application designed to help you explore a dataset of over 11,000 books.

### What is an Online Bookstore?

An online bookstore is a web application that allows users to browse and search for books. Unlike a traditional store, it uses a digital database to provide information, recommendations, and links to find books online.

### What can you do here?

Use the navigation menu on the left to explore the app:

* **Dashboard:** See high-level statistics about the entire book collection.
* **Search Books:** Look for books by **Title** or **Author**. Results are sorted by the highest rating.
* **Top Books:** See a list of the top 100 most popular books in the dataset, based on how many ratings they have.
""")

st.sidebar.success("Select a page above to get started.")

# Load data with the new function
df = load_production_data()