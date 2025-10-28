import streamlit as st
import pandas as pd

# --- A dictionary of hard-coded descriptions ---
book_descriptions = {
    1: "The sixth book in the Harry Potter series, this story explores Lord Voldemort's past and Harry's preparations for the final battle, all while facing the challenges of teenage life at Hogwarts.",
    2: "In his fifth year at Hogwarts, Harry Potter finds himself facing a skeptical wizarding world and the tyrannical rule of Dolores Umbridge, all while learning of a terrible prophecy.",
    4: "The second book in the series, Harry returns to Hogwarts for his second year, only to find a dark force stalking the corridors, turning students to stone and revealing a long-hidden secret.",
    5: "Harry's third year at Hogwarts introduces the escaped prisoner Sirius Black, grim Dementors, and the Marauder's Map, leading to a stunning revelation about his past.",
    5907: "Bilbo Baggins, a comfortable hobbit, is whisked away on an epic quest with thirteen dwarves and the wizard Gandalf to reclaim a lost kingdom from the fearsome dragon Smaug.",
    1885: "This beloved classic follows the spirited Elizabeth Bennet as she navigates issues of manners, marriage, and morality in the rigid society of early 19th-century England.",
    5107: "The story of Holden Caulfield, a cynical teenager who has just been expelled from prep school, this novel explores themes of angst, alienation, and the loss of innocence."
}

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

st.set_page_config(page_title="Search Books", page_icon="🔍", layout="wide")
st.title("🔍 Search & Recommend")

if not df.empty:
    

    # --- Search by Title or Author ---
    search_by = st.radio("Search by:", ("Title", "Author"), horizontal=True)
    
    search_term = st.text_input(f"Search for a book by {search_by}:")
    
    if search_term:
        if search_by == "Title":
            results_df = df[df['title'].str.contains(search_term, case=False, na=False)]
        else:
            results_df = df[df['authors'].str.contains(search_term, case=False, na=False)]
        
        sorted_results = results_df.sort_values('average_rating', ascending=False)
        
        st.subheader(f"Found {len(sorted_results)} result(s), sorted by top rating:")
        
        if sorted_results.empty:
            st.warning("No books found.")
        else:
            for i, row in sorted_results.iterrows():
                st.markdown("---")
                st.subheader(row['title'])
                st.write(f"**Author:** {row['authors']}")
                st.write(f"**Rating:** {row['average_rating']} ⭐ ({row['ratings_count']:,} ratings)")
                
                
                
                # --- Buy Link (FIXED: Using clean isbn13 string) ---
                if 'isbn13' in row and pd.notna(row['isbn13']) and row['isbn13'] != '' and row['isbn13'] != '<NA>':
                    # row['isbn13'] is now a clean string
                    google_books_link = f"https://www.amazon.in/s?k={row['isbn13']}"
                    st.markdown(f"[➡️ Find this book online]({google_books_link})")
                
                # --- Recommendation (by same author) ---
                st.write("**Recommendations (by the same author):**")
                
                author_books = df[
                    (df['authors'] == row['authors']) & 
                    (df['title'] != row['title'])
                ]
                
                if author_books.empty:
                    st.write("No other books found by this author in the dataset.")
                else:
                    for j, rec in author_books.head(3).iterrows():
                        st.write(f"- {rec['title']}")
else:
    st.error("Data could not be loaded. Please check 'books.csv'.")