import streamlit as st
from supabase import create_client

def get_supabase():
    url = st.secrets.get("SUPABASE_URL", "")
    key = st.secrets.get("SUPABASE_ANON_KEY", "")
    if not url or not key:
        return None
    return create_client(url, key)

def get_user_id():
    user = st.session_state.get("user")
    return user.id if user else None

def fetch_rows(table, order_col=None, descending=False):
    sb = st.session_state.get("supabase")
    uid = get_user_id()
    if not sb or not uid:
        return []
    query = sb.table(table).select("*").eq("user_id", uid)
    if order_col:
        query = query.order(order_col, desc=descending)
    return query.execute().data or []

def insert_row(table, values):
    sb = st.session_state["supabase"]
    values["user_id"] = get_user_id()
    return sb.table(table).insert(values).execute()

def update_row(table, row_id, values):
    sb = st.session_state["supabase"]
    return sb.table(table).update(values).eq("id", row_id).eq("user_id", get_user_id()).execute()

def delete_row(table, row_id):
    sb = st.session_state["supabase"]
    return sb.table(table).delete().eq("id", row_id).eq("user_id", get_user_id()).execute()
