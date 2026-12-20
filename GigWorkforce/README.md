# Gig Workforce and Freelance Talent Marketplace
Console application (Python 3.13, SQL Server, MongoDB) for the Hexaware capstone.

## Setup
1. `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`
2. `pip install -r requirements.txt`
3. In SSMS run `sql/schema.sql`, then `sql/sample_data.sql`. Reports are in `sql/reports.sql`.
4. Start MongoDB.
5. Copy `db.properties.example` to `db.properties` and fill in your settings.

## Run
`python -m main.main_module`

## Test
`python -m unittest -v tests.test_marketplace`

## Assumptions
- Currency is INR.
- Commission: 20% below 50,000 of earlier earnings, 15% from 50,000, 10% from 2,00,000.
- Skill match = matched job skills / required job skills x 100.
- Lifecycle: Offered -> Active -> Completed; Offered or Active -> Cancelled.
- A job is filled if it has a contract that is not cancelled.
- Payment details are stored on the contract.

## Screenshots
![ER diagram](docs/er_diagram.png)
![Menu](docs/screenshots/menu.png)
![Reports](docs/screenshots/reports.png)
![Tests](docs/screenshots/tests.png)
![Activity log](docs/screenshots/activity_log.png)

## AI assistance
ChatGPT and Claude were used for planning, code generation and documentation.