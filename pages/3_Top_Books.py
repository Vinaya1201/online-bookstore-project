import streamlit as st
import pandas as pd

# --- A dictionary of hard-coded descriptions ---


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
    
    return df

# Load data with the new function
df = load_production_data()

st.set_page_config(page_title="Top Books", page_icon="🏆", layout="wide")

st.title("🏆 Top Selling Books")
st.write("These are the most popular books in the dataset, based on the total number of ratings.")

if not df.empty:
    df_top_books = df.sort_values('ratings_count', ascending=False)
    
    for i, row in df_top_books.head(100).iterrows():
        st.subheader(f"{row['title']}")
        st.write(f"**Author:** {row['authors']}")
        st.write(f"**Average Rating:** {row['average_rating']} ⭐")
        st.write(f"**Total Ratings:** {row['ratings_count']:,}")

        # --- Description Logic ---
        st.write("**Description:**")
        book_id = row['bookID']
       

        # --- Create the buy link (FIXED: Using clean isbn13 string) ---
        if 'isbn13' in row and pd.notna(row['isbn13']) and row['isbn13'] != '' and row['isbn13'] != '<NA>':
            # row['isbn13'] is now a clean string
            google_books_link = f"https://www.amazon.in/s?k={row['isbn13']}"
            st.markdown(f"[➡️ Find this book online]({google_books_link})")
            
        st.markdown("---")
else:
    st.error("Data could not be loaded. Please check 'books.csv'.")