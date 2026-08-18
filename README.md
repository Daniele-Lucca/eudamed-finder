# EUDAMED UDI-DI Finder Web App

Web App Python con Streamlit e Playwright per la ricerca di dispositivi medici su EUDAMED a partire da un codice UDI-DI / GTIN.

## 🚀 Istruzioni rapide

1. Estrarre il contenuto dell'archivio `.zip`.
2. Aprire il terminale nella cartella del progetto.
3. Inizializzare un ambiente virtuale (opzionale ma consigliato):
   - **Windows:** `python -m venv venv` e poi `venv\Scripts\activate`
   - **Mac/Linux:** `python3 -m venv venv` e poi `source venv/bin/activate`
4. Installare i requisiti:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```
5. Avviare la Web App:
   ```bash
   streamlit run app.py
   ```
