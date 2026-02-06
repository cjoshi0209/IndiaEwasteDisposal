import streamlit as st
import pandas as pd
import sqlite3
import os

# Page Config
st.set_page_config(
    page_title="India E-Waste Admin",
    page_icon="♻️",
    layout="wide"
)

# Database Connection
# Database Connection
# Try to locate the database in common locations
possible_paths = [
    'ewaste.db',                 # Root directory (Streamlit Cloud default)
    'instance/ewaste.db',        # Flask instance directory
    '../instance/ewaste.db'      # Parent instance directory
]

DB_FILE = 'ewaste.db' # Default fallback
for path in possible_paths:
    if os.path.exists(path):
        DB_FILE = path
        break

def get_connection():
    """Create a database connection."""
    conn = sqlite3.connect(DB_FILE)
    return conn

def init_db_if_needed():
    """Initialize database and seed data if it doesn't exist."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='markers'")
        table_exists = cursor.fetchone()
        
        if not table_exists:
            # Create table
            cursor.execute('''
                CREATE TABLE markers (
                    id INTEGER PRIMARY KEY,
                    lat FLOAT NOT NULL,
                    lng FLOAT NOT NULL,
                    state VARCHAR(100) NOT NULL,
                    city VARCHAR(100) NOT NULL,
                    locality VARCHAR(200) NOT NULL,
                    category VARCHAR(20) NOT NULL,
                    contact VARCHAR(200) NOT NULL,
                    is_active BOOLEAN NOT NULL DEFAULT 1,
                    created_at DATETIME
                )
            ''')
            
            # Seed Demo Data (Pune)
            demo_data = [
                (18.5204, 73.8567, 'Maharashtra', 'Pune', 'Kothrud (Demo)', 'large', '+91 98765 43210', 1, '2024-01-01 10:00:00'),
                (18.5304, 73.8467, 'Maharashtra', 'Pune', 'Shivaji Nagar (Demo)', 'devices', '+91 87654 32109', 1, '2024-01-01 11:00:00'),
                (18.5104, 73.8667, 'Maharashtra', 'Pune', 'Camp (Demo)', 'small', '+91 76543 21098', 0, '2024-01-01 12:00:00')
            ]
            
            cursor.executemany('''
                INSERT INTO markers (lat, lng, state, city, locality, category, contact, is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', demo_data)
            
            conn.commit()
            st.toast("Initialized new database with demo data!", icon="🎉")
    except Exception as e:
        st.error(f"Database initialization failed: {e}")
    finally:
        conn.close()

# Initialize DB on app start
init_db_if_needed()

def load_data():
    """Load marker data from SQLite."""
    conn = get_connection()
    try:
        query = "SELECT * FROM markers"
        df = pd.read_sql_query(query, conn)
        # Convert boolean integer (0/1) to boolean if needed, though SQLite uses 0/1
        if not df.empty and 'is_active' in df.columns:
            df['is_active'] = df['is_active'].astype(bool)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()
    finally:
        conn.close()

def toggle_status(marker_id, current_status):
    """Toggle the active status of a marker."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        new_status = not current_status
        cursor.execute("UPDATE markers SET is_active = ? WHERE id = ?", (new_status, marker_id))
        conn.commit()
        st.toast(f"Marker #{marker_id} status updated!", icon="✅")
    except Exception as e:
        st.error(f"Failed to update status: {e}")
    finally:
        conn.close()

# Main UI
st.title("🇮🇳 India E-Waste Map | Admin Dashboard")
st.write("Live monitoring and management of e-waste disposal centres.")

# Load Data
df = load_data()

if df.empty:
    st.warning("No data found in database. Make sure the Flask app has run and initialized the DB.")
else:
    # Top Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total = len(df)
    active = len(df[df['is_active'] == True])
    inactive = total - active
    top_city = df['city'].value_counts().idxmax() if not df.empty else "N/A"

    col1.metric("Total Centres", total)
    col2.metric("Active Locations", active, delta=f"{round(active/total*100)}%" if total > 0 else "0%")
    col3.metric("Shutdown / Closed", inactive, delta_color="inverse")
    col4.metric("Top City", top_city)

    # Tabs
    tab1, tab2, tab3 = st.tabs(["🗺️ Map View", "📊 Analytics", "🛡️ Management"])

    with tab1:
        st.subheader("Geographical Distribution")
        
        # Streamlit map requires 'lat' and 'lon' columns
        map_df = df.rename(columns={'lng': 'lon'})
        
        # Active vs Inactive filter
        show_inactive = st.checkbox("Show Inactive Locations", value=True)
        if not show_inactive:
            map_df = map_df[map_df['is_active'] == True]
            
        st.map(map_df, color='#10b981' if not show_inactive else None)

    with tab2:
        st.subheader("Data Insights")
        
        c1, c2 = st.columns(2)
        
        with c1:
            st.markdown("### Category Breakdown")
            cat_counts = df['category'].value_counts()
            st.bar_chart(cat_counts, color="#3b82f6")

        with c2:
            st.markdown("### Coverage by State")
            state_counts = df['state'].value_counts()
            st.bar_chart(state_counts, horizontal=True, color="#fb8c00")

    with tab3:
        st.subheader("Database Management")
        
        # Display Dataframe with editing disabled (we use buttons for actions)
        st.dataframe(
            df[['id', 'state', 'city', 'locality', 'category', 'contact', 'is_active']],
            use_container_width=True,
            hide_index=True
        )
        
        st.markdown("### Quick Actions")
        
        # Create a form-like selector to toggle status
        c_act1, c_act2 = st.columns([3, 1])
        
        with c_act1:
            marker_to_toggle = st.selectbox(
                "Select Marker ID to Toggle Status", 
                df['id'].tolist(),
                format_func=lambda x: f"ID {x}: {df[df['id']==x]['locality'].values[0]} ({'Active' if df[df['id']==x]['is_active'].values[0] else 'Closed'})"
            )
        
        with c_act2:
            st.write("") # Spacer
            st.write("") # Spacer
            if st.button("Toggle Status", type="primary"):
                current_stat = df[df['id'] == marker_to_toggle]['is_active'].values[0]
                toggle_status(marker_to_toggle, current_stat)
                st.rerun()

# Sidebar Info
st.sidebar.title("About")
st.sidebar.info(
    """
    This dashboard connects directly to the 
    **Flask Application Database** (`ewaste.db`).
    
    Changes made here or in the Flask app 
    are reflected instantly.
    """
)
st.sidebar.markdown("---")
st.sidebar.caption(f"Database Path: `{os.path.abspath(DB_FILE)}`")
