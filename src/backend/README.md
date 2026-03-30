# OneStopProp Backend API

FastAPI backend for OneStopProp - a UK property setup companion that finds and compares the best deals across essential home services.

## Tech Stack

- **FastAPI** - Modern async Python web framework
- **PostgreSQL** - Primary database with SQLAlchemy async ORM
- **Redis** - Caching and Celery message broker
- **Celery** - Background task queue for email reminders
- **Alembic** - Database migrations
- **JWT** - Authentication with python-jose
- **aiosmtplib** - Async email sending

## Project Structure

```
backend/
├── alembic/                    # Database migrations
│   ├── versions/              # Migration files
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── models/                # SQLAlchemy models
│   │   ├── user.py
│   │   ├── contract.py
│   │   ├── reminder_log.py
│   │   └── search_result.py
│   ├── routers/               # API endpoints
│   │   ├── auth.py           # Authentication
│   │   ├── search.py         # Provider search (SSE)
│   │   ├── contracts.py      # Contract CRUD
│   │   └── reminders.py      # Reminder management
│   ├── schemas/               # Pydantic schemas
│   │   ├── user.py
│   │   ├── search.py
│   │   ├── contract.py
│   │   └── reminder.py
│   ├── services/              # Business logic
│   │   ├── agent.py          # Search orchestration
│   │   ├── email.py          # Email sending
│   │   ├── postcode.py       # UK postcode utilities
│   │   └── providers/        # Provider search modules
│   │       ├── gas.py
│   │       ├── electricity.py
│   │       ├── broadband.py
│   │       ├── mortgage.py
│   │       ├── insurance.py
│   │       ├── water.py
│   │       ├── council_tax.py
│   │       ├── boiler_cover.py
│   │       └── removals.py
│   ├── tasks/                 # Celery tasks
│   │   ├── celery_app.py
│   │   └── reminder_checker.py
│   ├── utils/                 # Utility functions
│   │   ├── jwt.py
│   │   └── security.py
│   ├── config.py             # Settings management
│   ├── database.py           # Database connection
│   └── main.py               # FastAPI application
├── docker-compose.yml         # Development services
├── requirements.txt
├── alembic.ini
├── .env.example
└── README.md
```

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Docker & Docker Compose (for PostgreSQL, Redis, Mailpit)

### 2. Clone and Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Variables

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your values
```

### 4. Start Development Services

```bash
# Start PostgreSQL, Redis, and Mailpit
docker-compose up -d
```

### 5. Run Database Migrations

```bash
# Run migrations
alembic upgrade head
```

### 6. Start the API Server

```bash
# Development with auto-reload
uvicorn app.main:app --reload --port 8000
```

### 7. Start Celery Worker (for reminders)

```bash
# In a separate terminal
celery -A app.tasks.celery_app worker --loglevel=info

# For scheduled tasks (beat)
celery -A app.tasks.celery_app beat --loglevel=info
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user profile
- `PATCH /api/auth/me` - Update user profile

### Provider Search
- `GET /api/search/stream?postcode={postcode}` - SSE streaming search
- `GET /api/search/providers?postcode={postcode}` - Instant results (cached)

### Contracts
- `GET /api/contracts` - List user's contracts
- `POST /api/contracts` - Create new contract
- `GET /api/contracts/{id}` - Get contract details
- `PATCH /api/contracts/{id}` - Update contract
- `DELETE /api/contracts/{id}` - Delete contract

### Reminders
- `GET /api/reminders/settings` - Get reminder settings
- `PATCH /api/reminders/settings` - Update reminder settings
- `POST /api/reminders/{contract_id}/snooze` - Snooze a reminder

## Service Categories

The API supports searching for providers in these categories:

| Category | Description |
|----------|-------------|
| `gas` | Gas suppliers |
| `electricity` | Electricity suppliers |
| `broadband` | Internet service providers |
| `mortgage` | Mortgage lenders |
| `home_insurance` | Home insurance providers |
| `water` | Regional water companies (info only) |
| `council_tax` | Council tax information |
| `boiler_cover` | Boiler/heating cover plans |
| `removals` | Moving/removal services |

## SSE Streaming

The search endpoint uses Server-Sent Events for real-time progress:

```javascript
const eventSource = new EventSource('/api/search/stream?postcode=SW1A1AA');

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'progress') {
    // Update UI with search progress
    console.log(`${data.payload.category}: ${data.payload.status}`);
  } else if (data.type === 'complete') {
    // All results received
    console.log('Results:', data.payload);
    eventSource.close();
  }
};
```

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Code Formatting

```bash
# Format code
black app/
isort app/

# Type checking
mypy app/
```

### Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one version
alembic downgrade -1
```

## Email Testing

The development setup includes Mailpit for email testing:
- **Web UI**: http://localhost:8025
- **SMTP**: localhost:1025

All emails sent in development are captured here.

## Production Deployment

### Environment Variables

Set these in production:

```env
SECRET_KEY=<strong-random-key>
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname
REDIS_URL=redis://host:6379/0
SMTP_HOST=<your-smtp-server>
SMTP_USER=<smtp-username>
SMTP_PASSWORD=<smtp-password>
SMTP_TLS=true
FRONTEND_URL=https://your-frontend-domain.com
```

### Docker Deployment

```bash
# Build image
docker build -t onestopprop-backend .

# Run with env file
docker run --env-file .env -p 8000:8000 onestopprop-backend
```

## License

MIT
