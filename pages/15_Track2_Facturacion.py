"""Track 2 BCI — Facturación Mensual (créditos by Buk, vista por categoría + Track 1 facturado como Track 2)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from datetime import date, timedelta
from utils import fetch_track2_monthly, fetch_track1_sent_to_bank_monthly, CARD_CSS

st.set_page_config(page_title="Track 2 — Facturación", page_icon="🧾", layout="wide")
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
