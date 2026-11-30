# CrownMetrics

CrownMetrics is a web application for tracking player statistics, managing resources and planning progress in King's Choice.

The idea behind the project is to bring player statistics, event tracking and game-related calculators together in one place instead of relying on spreadsheets, screenshots and separate tools.

The project is currently in active development.

<img width="990" height="627" alt="image" src="https://github.com/user-attachments/assets/86cd065f-6858-4b68-a3d0-e360bdc2ec99" />

<img width="777" height="952" alt="image" src="https://github.com/user-attachments/assets/6d1c0d1b-c8ec-4df3-a127-6245a366878f" />

## Features

### Player & Kingdom Statistics

- Player, knight, server and alliance directories
- Rankings with sorting and filtering
- Player and knight profiles
- Historical statistics and growth charts
- Player comparisons
- Server group analysis

### Personal Tracker

- User registration and login
- Management of multiple game accounts
- Event history and reward tracking
- Monthly event statistics
- Resource inventory and transaction history
- Daily, weekly, monthly and yearly resource statistics
- Personal knight management
- Purchase tracking and custom resource notes

  <img width="1155" height="936" alt="image" src="https://github.com/user-attachments/assets/b14770b2-3aad-4bf8-97d3-04723c613a2c" />


### Game Tools

- Knight power and talent calculators
- Lover power calculator
- Equipment calculator
- Growth planner
- Event stamina calculator
- Alliance chessboard planner
- Game reference guide

<img width="960" height="867" alt="image" src="https://github.com/user-attachments/assets/07372b09-1c9a-4255-a4c5-392d035a166d" />

### Data Import

- CSV, Excel and JSON import
- Screenshot recognition using Tesseract OCR
- Manual review and correction of extracted values
- Creation of missing player and knight records during screenshot import

  <img width="777" height="942" alt="image" src="https://github.com/user-attachments/assets/ba92d86c-9200-417b-a149-62ca27c38021" />


### Interface

- Responsive desktop and mobile layout
- Dark and light themes
- Public feedback board
- Francis, a small interactive pixel pirate
<img width="947" height="617" alt="image" src="https://github.com/user-attachments/assets/8272b454-11e9-4f35-871e-86677cc8175d" />

## Tech Stack

| Area | Technology |
|---|---|
| Frontend | Angular, TypeScript, SCSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Testing | pytest, Angular testing tools |
| OCR | Tesseract |
| CI/CD | GitHub Actions |
| Version control | Git |

## Project Structure

```text
game-tracker/
├── .github/
│   └── workflows/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── database/
│   │   ├── domain/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   ├── tests/
│   └── requirements.txt
├── collector/
├── docs/
├── frontend/
│   ├── public/
│   └── src/
└── README.md
```

The backend separates domain models, business logic, database access and API endpoints. Database operations are handled through repositories, allowing the application logic to be tested independently of PostgreSQL.

## Getting Started

### Requirements

- Python 3.14
- Node.js 24
- PostgreSQL
- Git
- Tesseract OCR (optional, required for screenshot recognition)

### Clone the Repository

```bash
git clone https://github.com/Silberpaw/game-tracker.git
cd game-tracker
```

### Backend Setup

Create and activate a virtual environment in PowerShell:

```powershell
cd backend

py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

Create a local environment file if one does not already exist:

```powershell
Copy-Item .env.example .env
```

Configure the PostgreSQL connection in `.env`.

The default local database is `game_tracker` with the database user `game_tracker_app`.

Check the connection and apply the database migrations:

```powershell
python check_database.py
python -m alembic upgrade head
```

Start the backend:

```powershell
python -m uvicorn app.main:app --reload
```

The API documentation is available at:

http://127.0.0.1:8000/docs

### Frontend Setup

Open a separate terminal:

```powershell
cd frontend

npm.cmd ci
npm.cmd start
```

The application is available at:

http://localhost:4200

API requests are forwarded to the backend through the Angular development proxy.

### Screenshot Recognition

Install Tesseract OCR with English language data and configure the executable path before starting the backend.

```powershell
$env:CROWN_TESSERACT = "C:\Program Files\Tesseract-OCR\tesseract.exe"
$env:CROWN_LOCAL_MANAGEMENT = "1"
```

Screenshot recognition is available on the Data Import page. Extracted values should be reviewed before saving them to the database.

Local management mode is intended for local development only and must not be enabled on a publicly accessible server.

## Testing

### Backend

Run the unit tests:

```powershell
cd backend
python -m pytest --ignore=tests/integration -q
```

Integration tests require a separate PostgreSQL database named `game_tracker_test` and a corresponding `.env.test` configuration.

```powershell
python -m pytest -q
```

### Frontend

```powershell
cd frontend
npm.cmd test -- --watch=false
```

Create a production build:

```powershell
npm.cmd run build
```

### Continuous Integration

GitHub Actions is used to automate backend testing, frontend testing and build verification.

