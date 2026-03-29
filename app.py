"""
Monitor Ambiental — Boletín Oficial Argentina
App Streamlit deployable en Streamlit Community Cloud
Fuente: Base Infoleg / Ministerio de Justicia (datos.jus.gob.ar)
"""

import streamlit as st
import pandas as pd
import requests
import zipfile
import io
import json
from datetime import datetime, timedelta
from pathlib import Path

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Monitor Ambiental — Boletín Oficial",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Constantes ────────────────────────────────────────────────────────────────

KEYWORDS = [
    "ambiente",
    "residuos",
    "biodiversidad",
    "humedales",
    "emisiones",
    "bosques",
    "energía renovable",
    "cambio climático",
    "contaminación",
    "áreas protegidas",
]

CSV_SAMPLE_URL = (
    "https://datos.jus.gob.ar/dataset/d9a963ea-8b1d-4ca3-9dd9-07a4773e8c23"
    "/resource/8b1c2310-564e-41e6-9a84-99cfa9939bbc/download/"
    "base-infoleg-normativa-nacional-muestreo.csv"
)

ZIP_FULL_URL = (
    "https://datos.jus.gob.ar/dataset/"
    "d9a963ea-8b1d-4ca3-9dd9-07a4773e8c23/resource/"
    "bf0ec116-ad4e-4572-a476-e57167a84403/download/"
    "base-infoleg-normativa-nacional.zip"
)

STATE_FILE = Path("ultima_busqueda.json")

TIPO_COLORS = {
    "ley":         ("#dbeafe", "#1e40af"),
    "decreto":     ("#ede9fe", "#5b21b6"),
    "resolución":  ("#dcfce7", "#15803d"),
    "resolucion":  ("#dcfce7", "#15803d"),
    "disposición": ("#fef3c7", "#92400e"),
    "disposicion": ("#fef3c7", "#92400e"),
}

# ── CSS personalizado ─────────────────────────────────────────────────────────

st.markdown("""
<style>
/* Tipografía y fondo general */
html, body, [class*="css"] {
    font-family: system-ui, -apple-system, sans-serif;
}

/* Ocultar menú de Streamlit y footer */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }

/* Header principal */
.mo-header {
    padding-bottom: 1rem;
    border-bottom: 1px solid #e0e0da;
    margin-bottom: 1.5rem;
}
.mo-header h1 {
    font-size: 20px;
    font-weight: 600;
    color: #111;
    margin: 0 0 4px 0;
}
.mo-header p {
    font-size: 13px;
    color: #888;
    margin: 0;
}

/* Caja de última búsqueda */
.last-box {
    font-size: 12px;
    color: #555;
    background: #fff;
    border-left: 3px solid #1D9E75;
    border-radius: 0 6px 6px 0;
    padding: 8px 14px;
    margin-bottom: 1.2rem;
}
.last-box b { color: #111; }

/* Tags de palabras clave */
.kw-tag {
    display: inline-block;
    font-size: 12px;
    padding: 4px 12px;
    border-radius: 20px;
    margin: 3px 3px;
    font-weight: 500;
    cursor: default;
}
.kw-tag-on  { background: #EAF3DE; color: #2d6a10; border: 1px solid #97C459; }
.kw-tag-off { background: #f3f4f6; color: #9ca3af; border: 1px solid #e5e7eb; }

/* Cards de resultados */
.result-card {
    background: #fff;
    border: 1px solid #e8e8e4;
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 10px;
    transition: border-color .15s;
}
.result-card:hover { border-color: #bbb; }

.rc-header {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 4px;
}
.rc-title {
    font-size: 13px;
    font-weight: 600;
    color: #111;
    flex: 1;
    line-height: 1.4;
}
.rc-tipo {
    font-size: 10px;
    padding: 3px 9px;
    border-radius: 5px;
    white-space: nowrap;
    font-weight: 600;
    flex-shrink: 0;
}
.rc-meta {
    font-size: 11px;
    color: #999;
    margin-bottom: 6px;
}
.rc-body {
    font-size: 12px;
    color: #555;
    line-height: 1.6;
    margin-bottom: 6px;
}
.rc-kws { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 6px; }
.kw-match {
    font-size: 10px;
    background: #EAF3DE;
    color: #2d6a10;
    padding: 2px 8px;
    border-radius: 10px;
    font-weight: 500;
}
.rc-link {
    font-size: 11px;
    color: #1D9E75;
    text-decoration: none;
    display: inline-block;
    margin-top: 6px;
}
.rc-link:hover { text-decoration: underline; }

/* Estadísticas */
.stat-card {
    background: #fff;
    border: 1px solid #e8e8e4;
    border-radius: 8px;
    padding: 0.8rem 1rem;
    text-align: center;
}
.stat-n { font-size: 26px; font-weight: 600; color: #111; }
.stat-l { font-size: 11px; color: #999; margin-top: 2px; }

/* Botón de búsqueda */
div[data-testid="stButton"] > button[kind="primary"] {
    background: transparent !important;
    color: #0F6E56 !important;
    border: 1.5px solid #1D9E75 !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    padding: 0.6rem 1.2rem !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #EAF3DE !important;
}

/* Sección label */
.section-lbl {
    font-size: 11px;
    font-weight: 600;
    color: #999;
    letter-spacing: .07em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* Aviso sin resultados */
.empty-msg {
    text-align: center;
    padding: 3rem 1rem;
    color: #aaa;
    font-size: 13px;
    line-height: 1.8;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────

def tipo_badge(tipo: str) -> str:
    """Devuelve un span HTML con el badge coloreado según tipo de norma."""
    key = tipo.lower() if tipo else ""
    bg, fg = TIPO_COLORS.get(key, ("#f3f4f6", "#6b7280"))
    return (
        f'<span class="rc-tipo" style="background:{bg};color:{fg};">'
        f"{tipo or 'Norma'}</span>"
    )


def load_last_date() -> datetime | None:
    """Carga la fecha de última búsqueda desde session_state o archivo."""
    if "last_search_date" in st.session_state:
        return st.session_state["last_search_date"]
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            dt = datetime.fromisoformat(data["ultima_busqueda"])
            st.session_state["last_search_date"] = dt
            return dt
        except Exception:
            pass
    return None


def save_last_date(dt: datetime):
    """Guarda la fecha en session_state y en archivo (best-effort)."""
    st.session_state["last_search_date"] = dt
    try:
        STATE_FILE.write_text(
            json.dumps({"ultima_busqueda": dt.isoformat()}, ensure_ascii=False),
            encoding="utf-8",
        )
    except Exception:
        pass  # En entornos cloud el sistema de archivos puede ser efímero


# ── Descarga de datos (cacheada 1 h) ──────────────────────────────────────────

@st.cache_data(show_spinner=False, ttl=3600)
def fetch_infoleg(use_full_zip: bool) -> pd.DataFrame:
    if use_full_zip:
        resp = requests.get(ZIP_FULL_URL, timeout=180)
        resp.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
            csv_name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
            with z.open(csv_name) as f:
                df = pd.read_csv(f, encoding="utf-8", low_memory=False)
    else:
        resp = requests.get(CSV_SAMPLE_URL, timeout=60)
        resp.raise_for_status()
        df = pd.read_csv(
            io.StringIO(resp.content.decode("utf-8")), low_memory=False
        )
    return df


def filter_dataframe(
    df: pd.DataFrame,
    from_date: datetime,
    to_date: datetime,
    keywords: list[str],
) -> list[dict]:
    """Filtra por fecha y palabras clave; devuelve lista de dicts."""
    work = df.copy()

    # Normalizar fecha
    work["fecha_boletin"] = pd.to_datetime(work["fecha_boletin"], errors="coerce")
    mask = (work["fecha_boletin"] >= pd.Timestamp(from_date)) & (
        work["fecha_boletin"] <= pd.Timestamp(to_date)
    )
    work = work[mask].copy()

    # Columnas de texto
    text_cols = ["titulo_resumido", "titulo_sumario", "texto_resumido"]
    for col in text_cols:
        if col in work.columns:
            work[col] = work[col].fillna("").astype(str)
        else:
            work[col] = ""

    # Filtro de keywords
    # Usamos list comprehension directa en lugar de apply() para evitar que pandas
    # intente expandir las listas retornadas como columnas múltiples.
    kws_lower = [k.lower() for k in keywords]

    haystacks = (
        work["titulo_resumido"].fillna("")
        + " "
        + work["titulo_sumario"].fillna("")
        + " "
        + work["texto_resumido"].fillna("")
    ).str.lower().tolist()

    matches_list = [[kw for kw in kws_lower if kw in h] for h in haystacks]

    # Asignar como Series de objeto explícita para que pandas no la expanda
    work["palabras_encontradas"] = pd.Series(matches_list, index=work.index, dtype=object)
    work = work[work["palabras_encontradas"].map(len) > 0].copy()

    # Formatear fecha para visualización
    work["fecha_boletin"] = work["fecha_boletin"].dt.strftime("%Y-%m-%d")

    # Construir lista de dicts
    records = []
    for _, row in work.iterrows():
        records.append(
            {
                "id_norma": str(row.get("id_norma", "")),
                "tipo_norma": str(row.get("tipo_norma", "") or "").strip(),
                "numero_norma": str(row.get("numero_norma", "") or ""),
                "organismo_origen": str(row.get("organismo_origen", "") or ""),
                "fecha_boletin": str(row.get("fecha_boletin", "")),
                "titulo_resumido": str(row.get("titulo_resumido", "") or ""),
                "titulo_sumario": str(row.get("titulo_sumario", "") or ""),
                "texto_resumido": str(row.get("texto_resumido", "") or "")[:300],
                "url": str(row.get("texto_original", "") or ""),
                "palabras_encontradas": row.get("palabras_encontradas", []),
            }
        )
    return records


# ── Inicialización del estado ─────────────────────────────────────────────────

if "results" not in st.session_state:
    st.session_state["results"] = []
if "active_keywords" not in st.session_state:
    st.session_state["active_keywords"] = list(KEYWORDS)

last_date = load_last_date()

# ── UI: encabezado ────────────────────────────────────────────────────────────

st.markdown(
    """
    <div class="mo-header">
      <h1>🌿 Monitor Ambiental — Boletín Oficial</h1>
      <p>Normas publicadas en Infoleg / Ministerio de Justicia · Argentina</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Última búsqueda
if last_date:
    fecha_str = last_date.strftime("%d/%m/%Y")
    st.markdown(
        f'<div class="last-box">Última búsqueda: <b>{fecha_str}</b>'
        " — la próxima búsqueda arrancará desde esta fecha.</div>",
        unsafe_allow_html=True,
    )

# ── UI: palabras clave (checkboxes) ──────────────────────────────────────────

st.markdown('<div class="section-lbl">Palabras clave</div>', unsafe_allow_html=True)

cols = st.columns(5)
selected_keywords: list[str] = []
for i, kw in enumerate(KEYWORDS):
    with cols[i % 5]:
        default = kw in st.session_state["active_keywords"]
        checked = st.checkbox(kw, value=default, key=f"kw_{kw}")
        if checked:
            selected_keywords.append(kw)

# Tags visuales de las palabras activas / inactivas
tags_html = ""
for kw in KEYWORDS:
    cls = "kw-tag-on" if kw in selected_keywords else "kw-tag-off"
    tags_html += f'<span class="kw-tag {cls}">{kw}</span>'
st.markdown(tags_html, unsafe_allow_html=True)
st.markdown("---")

# ── UI: estadísticas ─────────────────────────────────────────────────────────

results: list[dict] = st.session_state["results"]

from_date = last_date or (datetime.now() - timedelta(days=7))
to_date = datetime.now()
dias_relevados = max((to_date - from_date).days, 1)
tipos_distintos = len(set(r.get("tipo_norma", "") for r in results)) if results else 0

stat_cols = st.columns(3)
with stat_cols[0]:
    st.markdown(
        f'<div class="stat-card"><div class="stat-n">{len(results)}</div>'
        '<div class="stat-l">resultados</div></div>',
        unsafe_allow_html=True,
    )
with stat_cols[1]:
    st.markdown(
        f'<div class="stat-card"><div class="stat-n">{tipos_distintos}</div>'
        '<div class="stat-l">tipos de norma</div></div>',
        unsafe_allow_html=True,
    )
with stat_cols[2]:
    st.markdown(
        f'<div class="stat-card"><div class="stat-n">{dias_relevados}</div>'
        '<div class="stat-l">días relevados</div></div>',
        unsafe_allow_html=True,
    )

st.markdown("")  # espaciado

# ── UI: opciones avanzadas ────────────────────────────────────────────────────

with st.expander("⚙️ Opciones avanzadas"):
    use_full_zip = st.toggle(
        "Usar base completa de Infoleg (ZIP — más lenta, más datos)",
        value=False,
        help="La base de muestreo es más rápida. La base completa contiene toda la normativa nacional.",
    )
    col_a, col_b = st.columns(2)
    with col_a:
        custom_from = st.date_input(
            "Desde",
            value=from_date.date(),
            help="Fecha de inicio del período a revisar",
        )
    with col_b:
        custom_to = st.date_input(
            "Hasta",
            value=to_date.date(),
            help="Fecha de fin del período a revisar",
        )
    from_date = datetime.combine(custom_from, datetime.min.time())
    to_date = datetime.combine(custom_to, datetime.max.time())

# ── UI: botón de búsqueda ─────────────────────────────────────────────────────

if st.button(
    "🔍 Buscar nuevas normas ambientales",
    type="primary",
    use_container_width=True,
):
    if not selected_keywords:
        st.error("Activá al menos una palabra clave para iniciar la búsqueda.")
    else:
        source_label = "ZIP completo" if use_full_zip else "CSV de muestreo"
        with st.spinner(f"Descargando {source_label} de Infoleg… puede tardar unos segundos."):
            try:
                df_raw = fetch_infoleg(use_full_zip)
                filtered = filter_dataframe(df_raw, from_date, to_date, selected_keywords)

                st.session_state["results"] = filtered
                st.session_state["active_keywords"] = selected_keywords
                save_last_date(to_date)

                st.success(
                    f"✅ Se encontraron **{len(filtered)} normas ambientales** "
                    f"en el período {from_date.strftime('%d/%m/%Y')} – "
                    f"{to_date.strftime('%d/%m/%Y')}."
                )
                st.rerun()

            except requests.exceptions.Timeout:
                st.error(
                    "⏱️ La descarga tardó demasiado. "
                    "Intentá con el CSV de muestreo (opción por defecto)."
                )
            except Exception as exc:
                st.error(f"❌ Error al descargar o procesar los datos: {exc}")

# ── UI: filtros y resultados ──────────────────────────────────────────────────

results = st.session_state["results"]

if results:
    st.markdown("---")
    st.markdown('<div class="section-lbl">Filtros</div>', unsafe_allow_html=True)
    f1, f2 = st.columns([3, 1])
    txt_filter = f1.text_input(
        "Filtrar resultados…",
        placeholder="Buscar en título o resumen",
        label_visibility="collapsed",
    )
    tipo_options = ["Todos los tipos"] + sorted(
        {r["tipo_norma"] for r in results if r["tipo_norma"]}
    )
    tipo_filter = f2.selectbox(
        "Tipo",
        tipo_options,
        label_visibility="collapsed",
    )

    # Aplicar filtros locales
    visible = results
    if txt_filter:
        q = txt_filter.lower()
        visible = [
            r
            for r in visible
            if q in r["titulo_resumido"].lower()
            or q in r["titulo_sumario"].lower()
            or q in r["texto_resumido"].lower()
        ]
    if tipo_filter != "Todos los tipos":
        visible = [r for r in visible if r["tipo_norma"] == tipo_filter]

    st.caption(f"Mostrando {min(100, len(visible))} de {len(visible)} resultados")

    # Renderizar cards
    for r in visible[:100]:
        titulo = (r["titulo_resumido"] or r["titulo_sumario"] or "Sin título").strip()
        resumen = r["texto_resumido"].strip()
        fecha = r["fecha_boletin"] or "—"
        org = r["organismo_origen"][:60] if r["organismo_origen"] else ""
        url = r["url"]
        tipo = r["tipo_norma"] or "Norma"
        kws_found = r["palabras_encontradas"]

        meta = fecha
        if org:
            meta += f" · {org}"

        badge = tipo_badge(tipo)
        kw_spans = "".join(
            f'<span class="kw-match">{kw}</span>' for kw in kws_found
        )
        link_html = (
            f'<a class="rc-link" href="{url}" target="_blank">Ver en Infoleg →</a>'
            if url
            else ""
        )
        body_html = (
            f'<div class="rc-body">{resumen[:280]}{"…" if len(resumen) >= 280 else ""}</div>'
            if resumen
            else ""
        )

        st.markdown(
            f"""
            <div class="result-card">
              <div class="rc-header">
                <div class="rc-title">{titulo}</div>
                {badge}
              </div>
              <div class="rc-meta">{meta}</div>
              {body_html}
              <div class="rc-kws">{kw_spans}</div>
              {link_html}
            </div>
            """,
            unsafe_allow_html=True,
        )

    if len(visible) > 100:
        st.markdown(
            '<p style="text-align:center;color:#aaa;font-size:12px;">'
            f"Mostrando 100 de {len(visible)} resultados. "
            "Usá el filtro de texto para acotar.</p>",
            unsafe_allow_html=True,
        )

elif not results:
    st.markdown(
        '<div class="empty-msg">'
        "Presioná <b>Buscar nuevas normas ambientales</b> para traer las normas del período.<br>"
        "La primera búsqueda cubre los últimos 7 días."
        "</div>",
        unsafe_allow_html=True,
    )
