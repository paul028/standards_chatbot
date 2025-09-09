import os

import chromadb
import pandas as pd
import streamlit as st


def view_all_collections(path="vector_db_resources"):
    try:
        chroma_client = chromadb.PersistentClient(path=path)
        collections = chroma_client.list_collections()
        #print(collections)
        all_dfs = []  # List to store DataFrames for each collection

        for collection in collections:
            collection_name = collection.name
            #print("collection:nam,e==e", collection_name)
            collection2 = chroma_client.get_collection(name=collection_name)
            results = collection2.get(include=["documents", "metadatas"])

            if results and results["documents"]:
                df = pd.DataFrame(
                    {
                        "collection": [collection_name] * len(results["documents"]),
                        "document": results["documents"],
                        "metadata": results.get(
                            "metadatas", [None] * len(results["documents"])
                        ),
                        "id": results.get("ids", [None] * len(results["documents"])),
                    }
                )
                all_dfs.append(df)
            else:
                print("No documents found in collection.")

        if all_dfs:
            combined_df = pd.concat(all_dfs, ignore_index=True)
            combined_df["select"] = False
            cols = ["select"] + [col for col in combined_df if col != "select"]
            combined_df = combined_df[cols]
            return combined_df
        else:
            return pd.DataFrame()

    except Exception as e:
        print(f"Error viewing vector databases: {e}")
        return pd.DataFrame()


if __name__ == "__main__":
    try:
        relative_path = "./../../vector_db_resources"
        absolute_path = os.path.abspath(os.path.join(os.getcwd(), relative_path))
        path = absolute_path

        print("Opening database: %s" % path)

        st.markdown("### DB Path: %s" % path)

        st.header("All Collections")

        df = view_all_collections(path=path)

        if not df.empty:
            df = st.data_editor(df, num_rows="dynamic", hide_index=True)

            if st.button("Delete Selected Rows", key="delete_button"):
                selected_rows = df[df["select"]]
                if not selected_rows.empty:
                    chroma_client = chromadb.PersistentClient(path=path)
                    deleted_ids = {}
                    for index, row in selected_rows.iterrows():
                        collection_name = row["collection"]
                        doc_id = row["id"]
                        if collection_name not in deleted_ids:
                            deleted_ids[collection_name] = []
                        deleted_ids[collection_name].append(doc_id)
                    for collection_name, ids_to_delete in deleted_ids.items():
                        collection = chroma_client.get_collection(name=collection_name)
                        collection.delete(ids=ids_to_delete)
                        st.success(
                            f"Deleted rows with IDs: {ids_to_delete} from collection: {collection_name}"
                        )
                    st.rerun()
                else:
                    st.warning("No rows selected for deletion.")
        else:
            st.write("No data to display.")

    except Exception as e:
        print(f"An error occurred: {e}")
        st.error(f"An error occurred: {e}")
