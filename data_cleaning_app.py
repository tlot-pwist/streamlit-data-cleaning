import streamlit as st
import pandas as pd
import io

# Page Configuration
st.set_page_config(page_title="QuickClean AI", layout="wide")

st.title("🧼 Data Cleaning & Prep Tool")
st.markdown("Upload your dataset to visualize and fix quality issues in seconds.")

# --- A.) File Upload ---
uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=['csv', 'xlsx'])

if uploaded_file is not None:
    # Read the file
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    
    # Store the dataframe in session state to keep changes between clicks
    if 'df_clean' not in st.session_state:
        st.session_state.df_clean = df.copy()

    # --- B.) Show Data Stats ---
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Missing Values")
        missing_count = st.session_state.df_clean.isnull().sum()
        st.write(missing_count[missing_count > 0] if missing_count.sum() > 0 else "No missing values!")

    with col2:
        st.subheader("Duplicate Records")
        duplicate_count = st.session_state.df_clean.duplicated().sum()
        st.write(f"Found **{duplicate_count}** duplicate rows.")

    st.divider()

    # --- C, D, E.) Cleaning Actions ---
    st.subheader("Cleaning Controls")
    btn_col1, btn_col2, btn_col3 = st.columns(3)

    with btn_col1:
        if st.button("❌ Remove Rows with Missing Values"):
            st.session_state.df_clean.dropna(inplace=True)
            st.success("Rows with null values dropped!")

    with btn_col2:
        if st.button("🩹 Fill Missing (Auto-Impute)"):
            # Simple strategy: Mean for numbers, 'Missing' for text
            for col in st.session_state.df_clean.columns:
                if st.session_state.df_clean[col].dtype in ['float64', 'int64']:
                    st.session_state.df_clean[col] = st.session_state.df_clean[col].fillna(st.session_state.df_clean[col].mean())
                else:
                    st.session_state.df_clean[col] = st.session_state.df_clean[col].fillna("Missing")
            st.success("Missing values filled with averages/placeholders!")

    with btn_col3:
        if st.button("👯 Remove Duplicate Rows"):
            st.session_state.df_clean.drop_duplicates(inplace=True)
            st.success("Duplicates removed!")

    # --- F.) Display Head of Clean Dataset ---
    st.subheader("Current Data Preview")
    st.dataframe(st.session_state.df_clean.head(10))

    st.divider()

    # --- G.) Download Options ---
    st.subheader("Export Cleaned Data")
    format_choice = st.radio("Select format:", ["CSV", "Excel"], horizontal=True)

    if format_choice == "CSV":
        csv_data = st.session_state.df_clean.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Download Cleaned CSV",
            data=csv_data,
            file_name="cleaned_data.csv",
            mime="text/csv"
        )
    else:
        # Excel export requires a buffer
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            st.session_state.df_clean.to_excel(writer, index=False)
        st.download_button(
            label="Download Cleaned Excel",
            data=buffer.getvalue(),
            file_name="cleaned_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

else:
    st.info("Please upload a file to get started.")