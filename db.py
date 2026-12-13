import streamlit as st
from supabase import create_client


def lay_laptop():
    db = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

    ket_qua = (
        db.table("products")
        .select(
            "id, name, brand, cpu, ram_gb, "
            "ssd_gb, gpu, price, source_url"
        )
        .order("name")
        .execute()
    )

    return ket_qua.data