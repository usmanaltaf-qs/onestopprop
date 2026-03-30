# OneStopProp

A UK-based property setup companion that finds and compares the best deals across all essential home services, tracks contract end dates, and sends email reminders.

## Project Structure

```
onestopprop/
├── docker-compose.yml      # Main orchestration file
├── src/
│   ├── frontend/           # Next.js 14 frontend
│   │   ├── app/           # App router pages
│   │   ├── components/    # React components
│   │   ├── lib/           # Utilities
│   │   ├── types/         # TypeScript types
│   │   └── public/        # Static assets
│   │
│   └── backend/           # FastAPI backend
│       ├── app/
│       │   ├── models/    # SQLAlchemy models
│       │   ├── routers/   # API endpoints
│       │   ├── schemas/   # Pydantic schemas
│       │   ├── services/  # Business logic
│       │   └── tasks/     # Celery tasks
│       └── alembic/       # Database migrations
```

## Quick Start

### Prerequisites
- Docker & Docker Compose

### Run Everything

```bash
# Start all services (PostgreSQL, Redis, Backend, Frontend, Celery)
docker compose up -d

# View logs
docker compose logs -f

# Stop all services
docker compose down
```

### Access Points

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Mailpit (Email UI) | http://localhost:8025 |

## Services

The app searches and compares providers for:

- ⚡ **Gas & Electricity** - Energy tariffs
- 🌐 **Broadband** - Internet packages
- 🏠 **Mortgage** - Home loans
- 🛡️ **Home Insurance** - Buildings & contents
- 💧 **Water** - Regional supplier info
- 🏛️ **Council Tax** - Local authority rates
- 🔥 **Boiler Cover** - Heating maintenance plans
- 🚚 **Removals** - Moving services

## Tech Stack

### Frontend
- Next.js 14 (App Router)
- TypeScript
- Tailwind CSS
- shadcn/ui
- Zustand (state management)
- TanStack Query

### Backend
- FastAPI (Python)
- PostgreSQL + SQLAlchemy (async)
- Redis
- Celery (background tasks)
- Alembic (migrations)

## Development

### Frontend Development

```bash
cd src/frontend
npm install
npm run dev
```

### Backend Development

```bash
cd src/backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run with Docker services for DB
docker compose up postgres redis -d
alembic upgrade head
uvicorn app.main:app --reload
```

## Environment Variables

### Frontend (`src/frontend/.env.local`)
```
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-secret
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend (`src/backend/.env`)
```
DATABASE_URL=postgresql+asyncpg://onestopprop:onestopprop@localhost:5432/onestopprop
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key
```

## License

MIT
