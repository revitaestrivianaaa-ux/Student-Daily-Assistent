import streamlit as st
from datetime import date, time, datetime
from collections import defaultdict
from db import get_supabase, fetch_rows, insert_row, update_row, delete_row
from ai_assistant import ask_ai

st.set_page_config(page_title="Student Daily Assistant", page_icon="🎓", layout="wide")

CSS = '''
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:#F7FBFF;}
.block-container {padding-top:2rem; max-width:1200px;}
[data-testid="stSidebar"] {background:#EAF4FF; border-right:1px solid #D8EAFE;}
[data-testid="stMetric"] {background:white; padding:18px; border:1px solid #E2EEF9; border-radius:16px;}
div.stButton > button {border-radius:12px; border:1px solid #C9DFF5; font-weight:600;}
div.stButton > button[kind="primary"] {background:#78AEE8; border-color:#78AEE8; color:white;}
h1,h2,h3 {color:#23364D;}
.small-muted {color:#71849A; font-size:0.9rem;}
.hero {background:linear-gradient(120deg,#EAF4FF,#FFFFFF); padding:24px; border-radius:20px; border:1px solid #DDEBFA; margin-bottom:18px;}
</style>
'''
st.markdown(CSS, unsafe_allow_html=True)

def show_error(e):
    st.error(f"Terjadi kendala: {e}")

def auth_screen(sb):
    st.markdown("<div class='hero'><h1>🎓 Student Daily Assistant</h1><p>Teman digital untuk mengatur kuliah, tugas, keuangan, dan catatanmu.</p></div>", unsafe_allow_html=True)
    login_tab, signup_tab = st.tabs(["Masuk", "Buat akun"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Masuk", type="primary", use_container_width=True)
        if submitted:
            try:
                result = sb.auth.sign_in_with_password({"email": email, "password": password})
                st.session_state.user = result.user
                st.session_state.supabase = sb
                st.rerun()
            except Exception as e:
                show_error(e)
    with signup_tab:
        with st.form("signup_form"):
            name = st.text_input("Nama lengkap")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password (minimal 6 karakter)", type="password", key="signup_password")
            submitted = st.form_submit_button("Daftar", type="primary", use_container_width=True)
        if submitted:
            if len(password) < 6:
                st.warning("Password minimal 6 karakter.")
            else:
                try:
                    result = sb.auth.sign_up({"email": email, "password": password, "options": {"data": {"full_name": name}}})
                    if result.user:
                        st.success("Pendaftaran berhasil. Jika konfirmasi email diaktifkan di Supabase, cek emailmu lalu masuk.")
                    else:
                        st.info("Ikuti instruksi konfirmasi yang dikirim ke email.")
                except Exception as e:
                    show_error(e)

def money(value):
    return "Rp" + f"{float(value or 0):,.0f}".replace(",", ".")

def dashboard():
    st.title("Dashboard")
    st.markdown("<div class='hero'><h2>Halo, selamat datang! 👋</h2><p>Atur aktivitasmu sedikit demi sedikit. Kamu pasti bisa.</p></div>", unsafe_allow_html=True)
    tasks = fetch_rows("tasks")
    schedules = fetch_rows("schedules")
    tx = fetch_rows("transactions")
    open_tasks = [t for t in tasks if not t.get("is_done")]
    income = sum(float(x["amount"]) for x in tx if x["kind"] == "Pemasukan")
    expense = sum(float(x["amount"]) for x in tx if x["kind"] == "Pengeluaran")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Jadwal kuliah", len(schedules))
    c2.metric("Tugas belum selesai", len(open_tasks))
    c3.metric("Total pemasukan", money(income))
    c4.metric("Total pengeluaran", money(expense))
    st.subheader("Tugas yang perlu diperhatikan")
    if open_tasks:
        for task in sorted(open_tasks, key=lambda x: (x.get("due_date") or "9999", x.get("priority","")) )[:5]:
            st.write(f"• **{task['title']}** — deadline: {task.get('due_date') or 'Belum ditentukan'} · Prioritas: {task.get('priority','Sedang')}")
    else:
        st.info("Belum ada tugas aktif. Tambahkan tugas dari menu To-Do List.")
    st.caption("Ringkasan diambil dari data akunmu sendiri.")

def schedules_page():
    st.title("📅 Jadwal Kuliah")
    days = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
    with st.expander("＋ Tambahkan jadwal", expanded=False):
        with st.form("schedule_form"):
            course = st.text_input("Nama mata kuliah")
            lecturer = st.text_input("Nama dosen")
            col1,col2 = st.columns(2)
            day = col1.selectbox("Hari", days)
            room = col2.text_input("Ruang kelas")
            col3,col4 = st.columns(2)
            start = col3.time_input("Mulai", value=time(8,0))
            end = col4.time_input("Selesai", value=time(9,40))
            submitted = st.form_submit_button("Simpan jadwal", type="primary")
        if submitted:
            if not course.strip() or end <= start:
                st.warning("Isi nama mata kuliah dan pastikan jam selesai setelah jam mulai.")
            else:
                try:
                    insert_row("schedules", {"course":course,"lecturer":lecturer,"day":day,"start_time":start.isoformat(),"end_time":end.isoformat(),"room":room})
                    st.success("Jadwal tersimpan."); st.rerun()
                except Exception as e: show_error(e)
    rows = fetch_rows("schedules")
    for day in days:
        day_rows = sorted([r for r in rows if r["day"] == day], key=lambda x:x["start_time"])
        if day_rows:
            st.subheader(day)
            for r in day_rows:
                with st.container(border=True):
                    col1,col2 = st.columns([5,1])
                    col1.markdown(f"**{r['course']}**  \n{r.get('start_time','')[:5]}–{r.get('end_time','')[:5]} · {r.get('room') or 'Ruang belum diisi'}  \nDosen: {r.get('lecturer') or '-'}")
                    if col2.button("Hapus", key=f"del_schedule_{r['id']}"):
                        delete_row("schedules",r["id"]); st.rerun()
    if not rows: st.info("Belum ada jadwal kuliah.")

def tasks_page():
    st.title("☑️ To-Do List")
    with st.expander("＋ Tambahkan tugas", expanded=True):
        with st.form("task_form"):
            title = st.text_input("Nama tugas")
            desc = st.text_area("Deskripsi")
            col1,col2 = st.columns(2)
            due = col1.date_input("Deadline", value=date.today())
            priority = col2.selectbox("Prioritas",["Rendah","Sedang","Tinggi"])
            submitted = st.form_submit_button("Tambah tugas", type="primary")
        if submitted:
            if title.strip():
                try:
                    insert_row("tasks",{"title":title,"description":desc,"due_date":due.isoformat(),"priority":priority})
                    st.success("Tugas ditambahkan."); st.rerun()
                except Exception as e: show_error(e)
            else: st.warning("Nama tugas tidak boleh kosong.")
    rows = fetch_rows("tasks","due_date")
    pending = [r for r in rows if not r["is_done"]]
    completed = [r for r in rows if r["is_done"]]
    st.subheader(f"Belum selesai ({len(pending)})")
    for r in pending:
        c1,c2,c3 = st.columns([5,2,1])
        c1.markdown(f"**{r['title']}**  \n{r.get('description','')}")
        c2.caption(f"Deadline: {r.get('due_date') or '-'} · {r['priority']}")
        if c3.button("Selesai",key=f"done_{r['id']}"):
            update_row("tasks",r["id"],{"is_done":True}); st.rerun()
    with st.expander(f"Tugas selesai ({len(completed)})"):
        for r in completed:
            c1,c2 = st.columns([5,1]); c1.write("~~"+r["title"]+"~~")
            if c2.button("Hapus",key=f"taskdel_{r['id']}"):
                delete_row("tasks",r["id"]); st.rerun()

def finance_page():
    st.title("💰 Keuangan")
    with st.expander("＋ Catat transaksi", expanded=True):
        with st.form("transaction_form"):
            kind = st.selectbox("Jenis",["Pengeluaran","Pemasukan"])
            category = st.selectbox("Kategori",["Makan dan minum","Transportasi","Kuliah","Tempat tinggal","Belanja","Hiburan","Uang saku","Gaji/kerja","Lainnya"])
            amount = st.number_input("Nominal (Rp)",min_value=1000,step=1000)
            txdate = st.date_input("Tanggal",value=date.today())
            note = st.text_input("Keterangan")
            submitted = st.form_submit_button("Simpan transaksi",type="primary")
        if submitted:
            try:
                insert_row("transactions",{"kind":kind,"category":category,"amount":amount,"transaction_date":txdate.isoformat(),"note":note})
                st.success("Transaksi tersimpan."); st.rerun()
            except Exception as e: show_error(e)
    rows = fetch_rows("transactions","transaction_date",True)
    income = sum(float(r["amount"]) for r in rows if r["kind"]=="Pemasukan")
    expense = sum(float(r["amount"]) for r in rows if r["kind"]=="Pengeluaran")
    a,b,c = st.columns(3); a.metric("Pemasukan",money(income)); b.metric("Pengeluaran",money(expense)); c.metric("Selisih",money(income-expense))
    st.subheader("Riwayat transaksi")
    if rows:
        for r in rows:
            sign = "+" if r["kind"]=="Pemasukan" else "−"
            col1,col2 = st.columns([5,2])
            col1.write(f"**{r['category']}** · {r.get('note') or r['kind']}  \n{r['transaction_date']}")
            col2.markdown(f"**{sign} {money(r['amount'])}**")
    else: st.info("Belum ada transaksi.")

def notes_page():
    st.title("📝 Catatan Kuliah")
    with st.expander("＋ Buat catatan",expanded=True):
        with st.form("note_form"):
            title = st.text_input("Judul catatan")
            subject = st.text_input("Mata kuliah")
            content = st.text_area("Isi catatan",height=180)
            submitted = st.form_submit_button("Simpan catatan",type="primary")
        if submitted:
            if title.strip():
                try:
                    insert_row("notes",{"title":title,"subject":subject,"content":content,"updated_at":datetime.utcnow().isoformat()})
                    st.success("Catatan tersimpan."); st.rerun()
                except Exception as e: show_error(e)
            else: st.warning("Judul catatan wajib diisi.")
    rows = fetch_rows("notes","updated_at",True)
    for r in rows:
        with st.expander(f"{r['title']} · {r.get('subject') or 'Umum'}"):
            st.write(r.get("content") or "")
            if st.button("Hapus catatan",key=f"note_del_{r['id']}"):
                delete_row("notes",r["id"]); st.rerun()
    if not rows: st.info("Belum ada catatan.")

def ai_page():
    st.title("🤖 AI Personal Assistant")
    st.caption("AI menggunakan jadwal, tugas, transaksi, dan catatan dari akunmu untuk memberi saran.")
    if "chat_history" not in st.session_state: st.session_state.chat_history = []
    prompts = st.columns(3)
    suggestions = ["Apa prioritas tugasku?", "Bagaimana kondisi keuanganku?", "Bantu susun waktu belajar."]
    for i,p in enumerate(prompts):
        if p.button(suggestions[i],use_container_width=True):
            st.session_state.pending_question = suggestions[i]
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    question = st.chat_input("Tanyakan sesuatu kepada asistenmu...")
    if st.session_state.get("pending_question"):
        question = st.session_state.pop("pending_question")
    if question:
        st.session_state.chat_history.append({"role":"user","content":question})
        with st.chat_message("user"): st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Sedang menganalisis datamu..."):
                try:
                    answer = ask_ai(question,st.session_state.chat_history[:-1])
                    st.markdown(answer)
                    st.session_state.chat_history.append({"role":"assistant","content":answer})
                except Exception as e:
                    st.error(str(e))

def main():
    # Pertahankan client Supabase selama sesi Streamlit agar token login tetap digunakan.
    sb = st.session_state.get("supabase") or get_supabase()
    if not sb:
        st.error("Konfigurasi Supabase belum ditemukan. Ikuti README.md untuk mengisi .streamlit/secrets.toml.")
        st.stop()
    if "user" not in st.session_state:
        auth_screen(sb)
        return
    st.session_state.supabase = sb
    with st.sidebar:
        st.markdown("## 🎓 Student Daily")
        st.caption(st.session_state.user.email)
        page = st.radio("MENU",["Dashboard","AI Assistant","Jadwal Kuliah","To-Do List","Keuangan","Catatan"],label_visibility="collapsed")
        st.divider()
        if st.button("Keluar",use_container_width=True):
            try: sb.auth.sign_out()
            except Exception: pass
            for key in ["user","supabase","chat_history"]: st.session_state.pop(key,None)
            st.rerun()
    if page == "Dashboard": dashboard()
    elif page == "AI Assistant": ai_page()
    elif page == "Jadwal Kuliah": schedules_page()
    elif page == "To-Do List": tasks_page()
    elif page == "Keuangan": finance_page()
    elif page == "Catatan": notes_page()
    st.divider()
    st.caption("Student Daily Assistant · Data pribadi tersimpan pada akun Supabase-mu.")

if __name__ == "__main__":
    main()
