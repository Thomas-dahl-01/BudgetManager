# Budget Manager

## Om projektet
Budget Manager er en personlig budgetapplikation udviklet i Python med Streamlit. Applikationen gør det muligt at holde styr på indtægter, udgifter og månedlige budgetter.

## Funktioner
- Dashboard med overblik over indtægter, udgifter og saldo.
- Oprettelse af indtægter og udgifter.
- Redigering og sletning af transaktioner.
- Transaktionshistorik.
- Månedlig og årlig økonomisk oversigt.
- Diagrammer over økonomisk udvikling og udgifter fordelt på kategorier.
- Indstilling og lagring af månedligt budget.
- SQLite-database til permanent lagring af data.

## Teknologier
- Python
- Streamlit
- SQLite
- Pandas
- Plotly
- CSS

## Installation

1. Klon projektet fra GitHub.
2. Gå ind i projektmappen.
3. Opret et virtuelt miljø:

   ```bash
   python -m venv venv
   ```

4. Aktivér miljøet på Windows:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

5. Installer afhængigheder:

   ```bash
   pip install -r requirements.txt
   ```

## Start applikationen

Kør følgende kommando:

```bash
streamlit run app.py
```

Applikationen åbnes derefter i browseren.

## Database

Projektet bruger SQLite til at gemme transaktioner og budgetindstillinger. Databasen oprettes automatisk, når applikationen startes.

## Kodekvalitet

Projektet bruger Ruff til kontrol og formatering af Python-koden:

```bash
ruff check .
ruff format --check .
```