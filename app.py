import streamlit as st
import asyncio
import sys
from eudamed_scraper import search_eudamed_by_udidi

st.set_page_config(
    page_title="EUDAMED UDI-DI Finder", page_icon="🏥", layout="centered"
)

st.markdown(
    """
    <style>
    .main-header {
        font-size: 2.2rem;
        color: #1E3A8A;
        font-weight: 700;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.0rem;
        color: #4B5563;
        margin-bottom: 2rem;
    }
    .result-card {
        background-color: #F3F4F6;
        border-left: 5px solid #2563EB;
        padding: 1.5rem;
        border-radius: 8px;
        margin-top: 1.5rem;
    }
    </style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="main-header">🏥 EUDAMED UDI-DI Device Finder</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-header">Ricerca automatizzata del nome e dettagli del dispositivo medico nel portale europeo EUDAMED</div>',
    unsafe_allow_html=True,
)

with st.form(key="search_form"):
    udidi_input = st.text_input(
        "Inserisci UDI-DI (GTIN / Primary DI):",
        placeholder="Es. 08012345678901",
        help="Inserisci il codice UDI-DI / GTIN completo da cercare.",
    )
    submit_button = st.form_submit_button(label="🔍 Cerca su EUDAMED")

if submit_button:
    if not udidi_input.strip():
        st.warning("⚠️ Inserisci un codice UDI-DI valido per proseguire.")
    else:
        with st.spinner(
            "⏳ Connessione a EUDAMED in corso... Ricerca ed estrazione dati..."
        ):
            if sys.platform == "win32":
                asyncio.set_event_loop_policy(
                    asyncio.WindowsProactorEventLoopPolicy()
                )

            result = asyncio.run(search_eudamed_by_udidi(udidi_input.strip()))

            if result.get("success"):
                st.success("✅ Dispositivo trovato su EUDAMED!")
                st.markdown(
                    f"""
                <div class="result-card">
                    <h3>📋 Risultati per UDI-DI: <code>{result['query_udidi']}</code></h3>
                    <p><b>Nome Commerciale / Trade Name:</b> {result.get('trade_name', 'N/D')}</p>
                    <p><b>Fabbricante / Manufacturer:</b> {result.get('manufacturer', 'N/D')}</p>
                    <p><b>Basic UDI-DI:</b> {result.get('basic_udi_di', 'N/D')}</p>
                    <p><b>Stato:</b> {result.get('status', 'N/D')}</p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                with st.expander("🔍 Dettagli Tecnici / JSON Grezzo"):
                    st.json(result)
            else:
                st.error(
                    f"❌ Errore durante la ricerca: {result.get('error', 'Dispositivo non trovato')}"
                )
                if "details" in result:
                    st.info(f"Dettagli d'errore: {result['details']}")
