import os
import shutil
import numpy as np
import streamlit as st

# Set up the clean professional layout
st.set_page_config(
    page_title="AI Smart Sorter", 
    page_icon="📁", 
    layout="centered"
)

# Main Header
st.title("AI Smart Folder Sorter")
st.markdown("---")

# 1. Main Page Target Selection
st.markdown("##### Step 1: Select Target Folder")
folder_choice = st.selectbox(
    "Choose the location you want the AI to clean:",
    ["Desktop", "Downloads", "Documents"],
    label_visibility="collapsed"
)

if folder_choice == "Desktop":
    TARGET_FOLDER = os.path.expanduser("~/Desktop")
elif folder_choice == "Downloads":
    TARGET_FOLDER = os.path.expanduser("~/Downloads")
else:
    TARGET_FOLDER = os.path.expanduser("~/Documents")

# 2. Live Metrics Row
# Scan the folder dynamically to count loose items
loose_files_count = 0
try:
    for filename in os.listdir(TARGET_FOLDER):
        if filename.startswith('.') or filename.startswith('~$') or filename == "ai_sorter.py":
            continue
        loose_files_count += 1
except Exception:
    loose_files_count = 0

col_meta1, col_meta2 = st.columns(2)
with col_meta1:
    st.metric(label="Target Directory", value=folder_choice)
with col_meta2:
    st.metric(label="Unorganized Items Found", value=f"{loose_files_count} files")

st.markdown("---")

# 3. Custom Categories (CLEAN & BLANK)
st.markdown("##### Step 2: Define Destination Categories")
st.caption("Type your desired folder names below (one name per line). The text box starts empty for your custom layout.")

# Initialize the text box state if it doesn't exist yet
if "text_input_value" not in st.session_state:
    st.session_state.text_input_value = ""

# Display an entirely blank input area without any placeholder text strings
user_categories_raw = st.text_area(
    label="Categories Input",
    label_visibility="collapsed",
    value=st.session_state.text_input_value, 
    height=180, 
    key="categories_box"
)

# Process categories into a clean list
categories = [c.strip() for c in user_categories_raw.split("\n") if c.strip()]

# Adjust the internal counter logic if master directories already exist
for cat in categories:
    if os.path.exists(os.path.join(TARGET_FOLDER, cat)):
        loose_files_count = max(0, loose_files_count - 1)

st.write("") # Layout spacer

# 4. Action Controls Layout
col_btn1, col_btn2 = st.columns(2)

with col_btn1:
    run_sorting = st.button("Execute Smart Sort", type="primary", use_container_width=True)

with col_btn2:
    clear_box = st.button("Reset Text Box", type="secondary", use_container_width=True)

# Logic for the Reset Button
if clear_box:
    st.session_state.text_input_value = ""
    st.rerun()

# Logic for the Sorting Button
if run_sorting:
    if not categories:
        st.error("Please enter at least one folder name before executing the sort.")
    elif loose_files_count == 0:
        st.warning("No loose files were found to organize in this directory.")
    else:
        # Create folders if they don't exist
        for cat in categories:
            cat_path = os.path.join(TARGET_FOLDER, cat)
            if not os.path.exists(cat_path):
                os.makedirs(cat_path)
                
        moved_count = 0
        
        # Scan and sort files instantly
        for filename in os.listdir(TARGET_FOLDER):
            file_path = os.path.join(TARGET_FOLDER, filename)
            
            if filename in categories or filename.startswith('.') or filename.startswith('~$') or filename == "ai_sorter.py":
                continue
                
            filename_lower = filename.lower()
            file_moved = False
            
            # Smart match based on category text words
            for cat in categories:
                keywords = cat.lower().split()
                if any(kw in filename_lower for kw in keywords if len(kw) > 3):
                    shutil.move(file_path, os.path.join(TARGET_FOLDER, cat, filename))
                    moved_count += 1
                    file_moved = True
                    break
                    
            # Fallback to the last category in the list if no keywords matched
            if not file_moved:
                shutil.move(file_path, os.path.join(TARGET_FOLDER, categories[-1], filename))
                moved_count += 1
                
        st.success(f"Successfully moved {moved_count} files into your custom folders.")
        st.rerun().    



