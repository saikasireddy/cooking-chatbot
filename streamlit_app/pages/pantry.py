"""Pantry management page."""

import streamlit as st
import pandas as pd
from streamlit_app.utils import get_client, require_auth


def show_pantry():
    """Show pantry management page."""
    require_auth()

    st.title("🥘 Pantry Management")

    client = get_client(st.session_state.token)

    tab1, tab2, tab3 = st.tabs(["View Pantry", "Add Item", "Bulk Upload"])

    with tab1:
        st.subheader("Your Pantry")

        result = client.get_pantry()

        if not result["success"]:
            st.error(f"Failed to load pantry: {result.get('error', {}).get('detail')}")
            return

        pantry = result["data"]

        if pantry:
            # Display as dataframe with delete buttons
            col1, col2, col3 = st.columns([3, 1, 1])

            with col1:
                df = pd.DataFrame(pantry)
                st.dataframe(df, width='stretch', hide_index=True)

            st.divider()

            # Delete individual items
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Delete Item")
                if pantry:
                    item_names = [f"{item['ingredient']} ({item['quantity']} {item['unit']})" for item in pantry]
                    selected = st.selectbox("Select item to delete", options=item_names)

                    if st.button("🗑️ Delete Selected", width='stretch'):
                        # Find the item id
                        selected_idx = item_names.index(selected)
                        item_id = pantry[selected_idx]["id"]

                        with st.spinner("Deleting..."):
                            result = client.delete_pantry_item(item_id)

                        if result["success"]:
                            st.success("✓ Item deleted!")
                            st.rerun()
                        else:
                            st.error(f"Failed to delete: {result.get('error', {}).get('detail')}")

            with col2:
                st.subheader("Clear All")
                st.write(f"You have {len(pantry)} items in your pantry.")

                if st.button("🗑️ Clear All Items", width='stretch'):
                    if st.checkbox("I'm sure I want to clear my entire pantry"):
                        with st.spinner("Clearing..."):
                            result = client.clear_pantry()

                        if result["success"]:
                            st.success("✓ Pantry cleared!")
                            st.rerun()
                        else:
                            st.error(f"Failed to clear: {result.get('error', {}).get('detail')}")

        else:
            st.info("Your pantry is empty. Add some ingredients!")

    with tab2:
        st.subheader("Add Single Item")

        col1, col2, col3 = st.columns(3)

        with col1:
            ingredient = st.text_input("Ingredient", placeholder="e.g., Chicken breast")

        with col2:
            quantity = st.number_input("Quantity", min_value=0.0, step=0.1, value=1.0)

        with col3:
            unit = st.selectbox(
                "Unit",
                options=["g", "kg", "ml", "L", "pieces", "tbsp", "tsp", "cup", "oz", "lb"],
                index=0
            )

        if st.button("➕ Add Item", width='stretch'):
            if not ingredient:
                st.error("Please enter an ingredient name")
                return

            with st.spinner("Adding item..."):
                result = client.add_pantry_item(ingredient, quantity, unit)

            if result["success"]:
                st.success(f"✓ Added {ingredient} to pantry!")
                st.rerun()
            else:
                st.error(f"Failed to add item: {result.get('error', {}).get('detail')}")

    with tab3:
        st.subheader("Bulk Upload from CSV")

        st.write("Upload a CSV file with columns: **ingredient**, **quantity**, **unit**")

        # Example CSV
        example_csv = """ingredient,quantity,unit
Chicken breast,500,g
Olive oil,2,tbsp
Tomatoes,3,pieces
Garlic,4,cloves
Salt,1,tsp"""

        st.code(example_csv, language="csv")

        uploaded_file = st.file_uploader("Choose CSV file", type="csv")

        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)

                # Validate columns
                required_cols = {"ingredient", "quantity", "unit"}
                if not required_cols.issubset(set(df.columns)):
                    st.error(f"CSV must have columns: {', '.join(required_cols)}")
                    return

                # Show preview
                st.write("**Preview:**")
                st.dataframe(df, width='stretch')

                # Prepare data
                items = []
                for _, row in df.iterrows():
                    items.append({
                        "ingredient": str(row["ingredient"]),
                        "quantity": float(row["quantity"]),
                        "unit": str(row["unit"])
                    })

                if st.button("📤 Import Items", width='stretch'):
                    with st.spinner(f"Importing {len(items)} items..."):
                        result = client.bulk_add_pantry_items(items)

                    if result["success"]:
                        st.success(f"✓ Imported {len(items)} items!")
                        st.rerun()
                    else:
                        st.error(f"Failed to import: {result.get('error', {}).get('detail')}")

            except Exception as e:
                st.error(f"Error reading CSV: {str(e)}")


if __name__ == "__main__":
    show_pantry()
