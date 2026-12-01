"""Track 2 BCI — Facturación Mensual (créditos by Buk, vista por categoría + Track 1 facturado como Track 2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from datetime import date, timedelta
from utils import fetch_track2_monthly, fetch_track1_sent_to_bank_monthly, CARD_CSS

st.set_page_config(page_title="Track 2 — Facturación", page_icon="🧾", layout="wide")

# ── Protección con contraseña (misma que el dashboard BCI) ──
_PASSWORD = st.secrets.get("BCI_PASSWORD", os.environ.get("BCI_PASSWORD", ""))

if not st.session_state.get("t2f_auth"):
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        min-height: 100vh;
    }
    [data-testid="stSidebar"] { display: none; }
    [data-testid="stHeader"] { display: none; }

    [data-testid="stAppViewContainer"]::before {
        content: '';
        position: fixed;
        top: -20%;
        left: -10%;
        width: 600px;
        height: 600px;
        background: radial-gradient(circle, rgba(99,102,241,0.18) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }
    [data-testid="stAppViewContainer"]::after {
        content: '';
        position: fixed;
        bottom: -20%;
        right: -10%;
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, rgba(139,92,246,0.15) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }

    .login-wrapper {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding-top: 12vh;
    }
    .login-card {
        background: rgba(255,255,255,0.06);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 20px;
        padding: 2.8rem 2.5rem 2rem;
        width: 100%;
        max-width: 380px;
        box-shadow: 0 25px 50px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1);
    }
    .login-logo {
        text-align: center;
        margin-bottom: 1.8rem;
    }
    .login-logo img { height: 80px; opacity: 0.95; }
    .login-title {
        text-align: center;
        font-size: 1.5rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.3rem;
        font-family: Inter, sans-serif;
        letter-spacing: -0.02em;
    }
    .login-sub {
        text-align: center;
        font-size: 0.82rem;
        color: rgba(255,255,255,0.45);
        margin-bottom: 2rem;
        font-family: Inter, sans-serif;
    }

    div[data-testid="stTextInput"] input {
        background: rgba(255,255,255,0.07) !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
        border-radius: 10px !important;
        color: white !important;
        font-size: 0.9rem !important;
        padding: 0.65rem 0.85rem !important;
        font-family: Inter, sans-serif !important;
        transition: all 0.2s !important;
    }
    div[data-testid="stTextInput"] input::placeholder { color: rgba(255,255,255,0.3) !important; }
    div[data-testid="stTextInput"] input:focus {
        border-color: rgba(99,102,241,0.7) !important;
        background: rgba(255,255,255,0.1) !important;
        box-shadow: 0 0 0 3px rgba(99,102,241,0.2) !important;
        outline: none !important;
    }
    div[data-testid="stTextInput"] button svg { stroke: rgba(255,255,255,0.4) !important; }

    div[data-testid="stButton"] button {
        width: 100%;
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 10px;
        font-size: 0.9rem;
        font-weight: 600;
        padding: 0.7rem 1rem;
        margin-top: 0.75rem;
        font-family: Inter, sans-serif;
        letter-spacing: 0.02em;
        box-shadow: 0 4px 15px rgba(99,102,241,0.4);
        transition: all 0.2s;
        cursor: pointer;
    }
    div[data-testid="stButton"] button:hover {
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        box-shadow: 0 6px 20px rgba(99,102,241,0.55);
        transform: translateY(-1px);
    }
    div[data-testid="stButton"] button:active { transform: translateY(0); }

    div[data-testid="stAlert"] {
        background: rgba(239,68,68,0.15) !important;
        border: 1px solid rgba(239,68,68,0.3) !important;
        border-radius: 8px !important;
        color: #fca5a5 !important;
    }
    </style>

    <div class="login-wrapper">
        <div class="login-card">
            <div class="login-logo">
                <img src="https://raw.githubusercontent.com/manuelbunster-commits/relif-dashboard/main/relif-logo-DkXo5dGJ.png">
            </div>
            <div class="login-title">Bienvenido</div>
            <div class="login-sub">Track 2 — Facturación · Relif</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])
    with col:
        pwd = st.text_input("Contraseña", type="password", label_visibility="collapsed",
                            placeholder="Ingresa tu contraseña",
                            on_change=lambda: st.session_state.update({"t2f_submit": True}))
        if st.button("Ingresar") or st.session_state.pop("t2f_submit", False):
            if pwd == _PASSWORD:
                st.session_state["t2f_auth"] = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta")
    st.stop()

st.markdown(CARD_CSS, unsafe_allow_html=True)

st.markdown("""
<style>
.t2f-table-wrap {
    background: white; border: 1px solid #e2e8f0; border-radius: 16px;
    overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 4px 20px rgba(0,0,0,.05);
    margin-top: 0.5rem;
}
.t2f-table-scroll { overflow-x: auto; }
.t2f-table { width: 100%; border-collapse: collapse; font-family: Inter, sans-serif; white-space: nowrap; }
.t2f-table th {
    font-size: 0.68rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em;
    color: #94a3b8; padding: 0.9rem 1.1rem; text-align: right; border-bottom: 2px solid #e2e8f0;
    background: #f8fafc;
}
.t2f-table th:first-child {
    text-align: left; position: sticky; left: 0; background: #f8fafc; z-index: 2;
}
.t2f-table td {
    font-size: 0.86rem; padding: 0.75rem 1.1rem; text-align: right; color: #334155;
    border-bottom: 1px solid #f1f5f9;
}
.t2f-table td:first-child {
    text-align: left; font-weight: 600; color: #475569; position: sticky; left: 0;
    background: white; z-index: 1; border-right: 1px solid #f1f5f9;
}
.t2f-table tbody tr:hover td { background: #f8fafc; }
.t2f-table tbody tr:hover td:first-child { background: #f1f5f9; }
.t2f-table tr.t2f-total td { font-weight: 700; color: #0f172a; background: #f8fafc; }
.t2f-table tr.t2f-total td:first-child { background: #f1f5f9; }
.t2f-table tr.t2f-sep td { border-top: 2px solid #e2e8f0; }
.t2f-table tr.t2f-highlight td {
    font-weight: 800; color: white; background: linear-gradient(90deg,#1d4ed8,#1e40af);
}
.t2f-table tr.t2f-highlight td:first-child {
    background: linear-gradient(90deg,#1e3a8a,#1d4ed8); position: sticky; left: 0;
}
</style>
""", unsafe_allow_html=True)

MESES_ES = {1: "ene", 2: "feb", 3: "mar", 4: "abr", 5: "may", 6: "jun",
            7: "jul", 8: "ago", 9: "sep", 10: "oct", 11: "nov", 12: "dic"}

# ── Header ──────────────────────────────────────────────────────────────────
st.markdown("""
<div style="background:linear-gradient(135deg,#0f172a 0%,#1e3a5f 60%,#1d4ed8 100%);
            border-radius:16px;padding:2rem 2.5rem;margin-bottom:1.8rem;
            position:relative;overflow:hidden">
    <div style="position:absolute;top:-30px;right:-30px;width:200px;height:200px;
                background:rgba(255,255,255,0.04);border-radius:50%"></div>
    <div style="position:relative;z-index:1">
        <div style="font-size:1.6rem;line-height:1.4;font-weight:800;color:white;letter-spacing:-0.02em">
            Track 2 — Facturación Mensual
        </div>
        <div style="font-size:0.85rem;line-height:1.4;color:#94a3b8;margin-top:0.3rem">
            Desglose por categoría + sent_to_bank de Track 1 facturados como Track 2
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Fecha ────────────────────────────────────────────────────────────────────
today = date.today()
_presets = [
    ("Este mes",         date(today.year, today.month, 1), today),
    ("Últimos 3 meses",  date(today.year, today.month, 1) - timedelta(days=90), today),
    ("Todo 2026",        date(2026, 1, 1),  today),
    ("Todo el histórico", date(2025, 12, 1), today),
]
st.markdown("""<style>
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button[kind="secondary"] {
    font-size:0.72rem;font-weight:600;padding:0.25rem 0.6rem;border-radius:999px;
    background:#f1f5f9;border:1px solid #e2e8f0;color:#475569;transition:all 0.15s;
}
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button[kind="secondary"]:hover {
    background:#e2e8f0;color:#0f172a;border-color:#cbd5e1;
}
</style>""", unsafe_allow_html=True)

pb = st.columns(len(_presets) + 1)
for i, (lbl, ps, pe) in enumerate(_presets):
    with pb[i]:
        if st.button(lbl, key=f"preset_t2f_{lbl}", use_container_width=True):
            st.session_state["t2f_start"] = ps
            st.session_state["t2f_end"]   = pe
            st.rerun()
with pb[-1]:
    if st.button("🔄 Actualizar", use_container_width=True, key="t2f_refresh"):
        st.cache_data.clear()
        st.rerun()

dc1, dc2 = st.columns(2)
with dc1:
    start = st.date_input("Desde", value=st.session_state.get("t2f_start", date(2026, 1, 1)), key="t2f_start")
with dc2:
    end   = st.date_input("Hasta", value=st.session_state.get("t2f_end", today), key="t2f_end")

# ── Datos ────────────────────────────────────────────────────────────────────
with st.spinner("Cargando..."):
    end_excl = str(end + timedelta(days=1))
    df_m  = fetch_track2_monthly(str(start), end_excl)
    df_t1 = fetch_track1_sent_to_bank_monthly(str(start), end_excl)

if df_m.empty:
    st.info("Sin datos para este período.")
    st.stop()

if not df_t1.empty:
    df_m = df_m.merge(df_t1.rename(columns={"n": "track1_enviados"}), on="mes", how="left")
else:
    df_m["track1_enviados"] = 0
df_m["track1_enviados"] = df_m["track1_enviados"].fillna(0).astype(int)
df_m["facturado_track2"] = df_m["con_data"] + df_m["track1_enviados"]
df_m["mes_label"] = df_m["mes"].apply(lambda m: f"{MESES_ES[m.month]} {m.year}")

# ── Tabla mensual ─────────────────────────────────────────────────────────────
_num = lambda v: f"{int(v):,}".replace(",", ".")

_rows = [
    ("total",            "Total consultas",                       ""),
    ("no_es_buk",        "RUT No es Buk",                         ""),
    ("con_data",         "RUT Buk con Data / sin error",           ""),
    ("sin_data_error",   "RUT Buk sin Data / Error",               ""),
    ("errores",          "Errores",                                ""),
    ("track1_enviados",  "Track 1 → Enviados al banco",            "sep"),
    ("facturado_track2", "Total facturado como Track 2 (éxitos)",  "highlight"),
]

thead = "<th>Categoría</th>" + "".join(f"<th>{m}</th>" for m in df_m["mes_label"])
tbody = ""
for col, label, kind in _rows:
    css = (
        "t2f-highlight" if kind == "highlight"
        else "t2f-total" if col == "total"
        else "t2f-sep" if kind == "sep"
        else ""
    )
    cells = "".join(f"<td>{_num(v)}</td>" for v in df_m[col])
    tbody += f'<tr class="{css}"><td>{label}</td>{cells}</tr>'

st.markdown(f"""
<div class="t2f-table-wrap">
  <div class="t2f-table-scroll">
    <table class="t2f-table">
      <thead><tr>{thead}</tr></thead>
      <tbody>{tbody}</tbody>
    </table>
  </div>
</div>
""", unsafe_allow_html=True)

st.caption("Las primeras 5 filas son mutuamente excluyentes y suman el total del mes.")

st.download_button(
    label="⬇ Descargar CSV",
    data=df_m.set_index("mes_label")[[c for c, _, _ in _rows]].T.to_csv(encoding="utf-8"),
    file_name=f"track2_facturacion_{start}_{end}.csv",
    mime="text/csv",
)
