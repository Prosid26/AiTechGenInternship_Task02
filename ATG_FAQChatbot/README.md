# ATG_FAQChatbot (CiteFAQ)

A production-ready FAQ chatbot with citation support, built with FastAPI, React, and PostgreSQL. Features an embeddable widget for easy integration into any website.

## Architecture Overview

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Widget    │────▶│   Frontend  │────▶│    Backend  │
│  (IIFE)     │     │  (React)    │     │  (FastAPI)  │
└─────────────┘     └─────────────┘     └─────────────┘
                           │                    │
                           ▼                    ▼
                    ┌─────────────┐     ┌─────────────┐
                    │  Widget     │     │  PostgreSQL │
                    │  Build      │     │  (v16)      │
                    └─────────────┘     └─────────────┘
```

**Components:**
- **Backend (FastAPI)**: REST API with authentication, workspace management, FAQ CRUD, chat with citations, vector search
- **Frontend (React 19 + TypeScript)**: Admin dashboard for managing workspaces, FAQs, and viewing analytics
- **Widget (IIFE)**: Embeddable chat widget that loads on any website
- **Database (PostgreSQL 16 + pgvector)**: Stores users, workspaces, FAQs with embeddings, chat history, citations

## Quick Start (Local Development)

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for frontend/widget development)
- Python 3.11+ (for backend development)

### 1. Clone and Configure

```bash
git clone <your-repo>
cd ATG_FAQChatbot

# Copy environment template
cp .env.example .env

# Edit .env with your configuration (optional for local dev)
```

### 2. Start with Docker Compose (Recommended)

```bash
# Start all services (PostgreSQL, Backend, Frontend, Widget Builder)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Reset database (removes all data)
docker-compose down -v
```

Services will be available at:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Docs (ReDoc)**: http://localhost:8000/redoc
- **Widget**: http://localhost:8000/widget/citefaq-widget.js
- **Database**: localhost:5432

### 3. Local Development (Without Docker)

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Seed database with sample data
python -m app.seed

# Start server with hot reload
uvicorn app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

#### Widget
```bash
cd widget
npm install
npm run dev    # Development with demo page at http://localhost:5173
npm run build  # Production build to dist/
```

## Project Structure

```
ATG_FAQChatbot/
├── docker-compose.yml          # Local development stack
├── .env.example                # Environment template
├── render.yaml                 # Render Blueprint for deployment
├── README.md                   # This file
├── MEMORY.md                   # Progress tracking
│
├── backend/                    # FastAPI Backend
│   ├── Dockerfile              # API container
│   ├── Dockerfile.db           # Database init container
│   ├── requirements.txt        # Python dependencies
│   ├── alembic.ini             # Migration config
│   ├── alembic/                # Database migrations
│   │   ├── env.py              # Migration environment
│   │   └── script.py.mako      # Migration template
│   ├── app/
│   │   ├── main.py             # FastAPI application
│   │   ├── seed.py             # Database seeding
│   │   ├── core/               # Core configuration
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── api/                # API routes
│   │   ├── services/           # Business logic
│   │   └── db/                 # Database session
│   └── tests/                  # Pytest suite
│
├── frontend/                   # React Frontend
│   ├── Dockerfile              # Frontend container
│   ├── package.json            # Dependencies
│   ├── vite.config.ts          # Vite configuration
│   ├── tsconfig.json           # TypeScript config
│   ├── tailwind.config.js      # Tailwind CSS config
│   ├── postcss.config.js       # PostCSS config
│   ├── index.html              # Entry HTML
│   └── src/
│       ├── main.tsx            # App entry
│       ├── App.tsx             # Root component
│       ├── config/backend.ts   # Backend URL config
│       ├── components/         # React components
│       ├── pages/              # Page components
│       ├── hooks/              # Custom hooks
│       ├── services/           # API services
│       └── types/              # TypeScript types
│
└── widget/                     # Embeddable Widget
    ├── Dockerfile              # Widget build container
    ├── package.json            # Dependencies
    ├── vite.config.ts          # IIFE build config
    ├── src/
    │   ├── widget.ts           # Widget entry (IIFE)
    │   └── styles.css          # Isolated styles
    └── demo/
        ├── index.html          # Demo page
        └── package.json        # Standalone demo
```

## Render Deployment

### One-Click Deploy via Blueprint

1. Push this repository to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com)
3. Click **New** → **Blueprint**
4. Connect your GitHub repository
5. Render will detect `render.yaml` and create:
   - `citefaq-db` (PostgreSQL Managed Database)
   - `citefaq-api` (FastAPI Web Service)
   - `citefaq-web` (Static Site - Frontend)
   - `citefaq-widget` (Static Site - Widget)

### Manual Configuration

If deploying manually, configure these environment variables:

**Backend (citefaq-api):**
- `DATABASE_URL` - From PostgreSQL connection string
- `SECRET_KEY` - Generate a secure random string (32+ chars)
- `SESSION_SECRET` - Generate a secure random string (32+ chars)
- `WEBHOOK_ENCRYPTION_KEY` - Generate a secure random string (32+ chars)
- `FRONTEND_URL` - Your frontend URL (e.g., `https://citefaq-web.onrender.com`)
- `WIDGET_ORIGIN` - Same as FRONTEND_URL
- `ENVIRONMENT=production`
- `ENABLE_LEGACY_ADMIN_KEY=false`
- `ENABLE_DEV_RESET_PREVIEW=false`
- `COOKIE_SECURE=true`
- `COOKIE_SAMESITE=none`
- LLM Provider keys (choose one): `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or Azure OpenAI

**Frontend (citefaq-web):**
- `VITE_API_BASE_URL` - Your backend URL (e.g., `https://citefaq-api.onrender.com`)

**Widget (citefaq-widget):**
- Serves `citefaq-widget.js` from `dist/` with CORS headers

### Custom Domains

1. Add custom domains in Render service settings
2. Update `FRONTEND_URL` and `WIDGET_ORIGIN` to match your custom domain
3. Configure CORS in backend if needed

## Widget Integration

Embed the chatbot widget in any website:

```html
<!-- Add to your page -->
<script
  src="https://your-domain.onrender.com/widget/citefaq-widget.js"
  data-widget-key="cfq_pub_default_workspace"
  async
></script>
```

### Widget Configuration

| Attribute | Required | Description |
|-----------|----------|-------------|
| `src` | Yes | URL to widget.js |
| `data-widget-key` | Yes | Public workspace key |
| `data-position` | No | `bottom-right`, `bottom-left` (default: `bottom-right`) |
| `data-theme` | No | `light`, `dark`, `auto` (default: `auto`) |
| `data-primary-color` | No | Hex color for branding |

## API Endpoints

### Health Checks
- `GET /health` - Basic health check
- `GET /api/v1/health` - Detailed health with DB status

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login (returns JWT)
- `GET /api/v1/auth/me` - Get current user

### Workspaces
- `POST /api/v1/workspaces` - Create workspace
- `GET /api/v1/workspaces` - List user workspaces
- `GET /api/v1/workspaces/{id}` - Get workspace
- `PATCH /api/v1/workspaces/{id}` - Update workspace
- `DELETE /api/v1/workspaces/{id}` - Delete workspace

### FAQs
- `POST /api/v1/workspaces/{workspace_id}/faqs` - Create FAQ
- `GET /api/v1/workspaces/{workspace_id}/faqs` - List FAQs
- `GET /api/v1/workspaces/{workspace_id}/faqs/{id}` - Get FAQ
- `PATCH /api/v1/workspaces/{workspace_id}/faqs/{id}` - Update FAQ
- `DELETE /api/v1/workspaces/{workspace_id}/faqs/{id}` - Delete FAQ
- `POST /api/v1/workspaces/{workspace_id}/faqs/bulk` - Bulk import

### Chat
- `POST /api/v1/workspaces/{workspace_id}/chat` - Send message (returns answer with citations)
- `GET /api/v1/workspaces/{workspace_id}/chat/history` - Get chat history

### Widget (Public)
- `GET /widget/citefaq-widget.js` - Widget JavaScript
- `POST /api/v1/widget/chat` - Widget chat endpoint (uses widget key)

### API Documentation
- **Swagger UI**: `https://your-api-domain/docs`
- **ReDoc**: `https://your-api-domain/redoc`
- **OpenAPI JSON**: `https://your-api-domain/openapi.json`

## Database Schema

Key tables:
- `users` - User accounts
- `workspaces` - Workspace configuration
- `workspace_keys` - API keys (public/private)
- `faqs` - FAQ entries with embeddings
- `chat_sessions` - Chat conversations
- `chat_messages` - Individual messages
- `citations` - Source citations for answers

## Testing

### Backend Tests
```bash
cd backend
pytest                    # Run all tests
pytest -v                 # Verbose output
pytest --cov=app          # With coverage report
pytest tests/test_auth.py # Run specific test file
```

### Frontend Tests
```bash
cd frontend
npm run test              # Vitest unit tests
npm run test:coverage     # With coverage
npm run test:e2e          # Playwright E2E tests
```

### Widget Tests
```bash
cd widget
npm run build             # Verify production build works
# Open demo/index.html to manually verify widget
```

### Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# Detailed health with DB
curl http://localhost:8000/api/v1/health

# Widget build verification
ls -la widget/dist/citefaq-widget.js
```

## Environment Variables Reference

### Required (Backend)
| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | Yes | - | PostgreSQL connection string |
| `SECRET_KEY` | Yes | - | JWT signing secret (32+ chars) |
| `SESSION_SECRET` | Yes | - | Session encryption key (32+ chars) |
| `WEBHOOK_ENCRYPTION_KEY` | Yes | - | Webhook payload encryption (32+ chars) |
| `FRONTEND_URL` | Yes | - | Frontend origin for CORS |
| `WIDGET_ORIGIN` | Yes | - | Widget origin for CORS |

### Required (Frontend)
| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_API_BASE_URL` | Yes | - | Backend API base URL |

### Optional (Backend)
| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `ALGORITHM` | No | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `30` | Access token expiry |
| `REFRESH_TOKEN_EXPIRE_DAYS` | No | `30` | Refresh token expiry |
| `ENVIRONMENT` | No | `development` | `production` or `development` |
| `ENABLE_LEGACY_ADMIN_KEY` | No | `false` | Enable legacy admin key auth |
| `ENABLE_DEV_RESET_PREVIEW` | No | `false` | Enable dev preview reset |
| `COOKIE_SECURE` | No | `false` | Secure cookies (HTTPS only) |
| `COOKIE_SAMESITE` | No | `lax` | `none`, `lax`, `strict` |
| `LLM_PROVIDER` | No* | `none` | `none`, `openai`, `anthropic`, `azure_openai`, `custom` |
| `OPENAI_API_KEY` | No* | - | OpenAI API key |
| `OPENAI_MODEL` | No | `gpt-4o-mini` | OpenAI model |
| `ANTHROPIC_API_KEY` | No* | - | Anthropic API key |
| `ANTHROPIC_MODEL` | No | `claude-3-haiku-20240307` | Anthropic model |
| `AZURE_OPENAI_ENDPOINT` | No* | - | Azure OpenAI endpoint |
| `AZURE_OPENAI_API_KEY` | No* | - | Azure OpenAI key |
| `AZURE_OPENAI_DEPLOYMENT` | No | - | Azure deployment name |
| `AZURE_OPENAI_API_VERSION` | No | `2024-02-15-preview` | Azure API version |
| `CUSTOM_LLM_ENDPOINT` | No* | - | Custom LLM endpoint |
| `CUSTOM_LLM_API_KEY` | No* | - | Custom LLM key |
| `CUSTOM_LLM_MODEL` | No | `custom` | Custom model name |
| `EMBEDDING_MODEL` | No | `text-embedding-3-small` | Embedding model |
| `EMBEDDING_DIMENSIONS` | No | `1536` | Embedding dimensions |
| `VECTOR_SIMILARITY_THRESHOLD` | No | `0.7` | Vector search threshold |
| `MAX_SEARCH_RESULTS` | No | `5` | Max search results |
| `FTS_LANGUAGE` | No | `english` | Full-text search language |
| `TFIDF_NGRAM_RANGE` | No | `2,5` | TF-IDF ngram range |
| `TFIDF_MAX_FEATURES` | No | `10000` | TF-IDF max features |
| `RETRIEVAL_HYBRID_WEIGHT` | No | `0.5` | Hybrid retrieval weight |
| `CONTENT_TTL_DAYS` | No | `365` | Content TTL in days |
| `ENFORCE_FRESHNESS` | No | `true` | Enforce content freshness |
| `ENABLE_CONTRADICTION_DETECTION` | No | `true` | Enable contradiction detection |
| `CONTRADICTION_THRESHOLD` | No | `0.85` | Contradiction threshold |
| `MAX_UPLOAD_SIZE` | No | `2000000` | Max upload size (bytes) |
| `ALLOWED_EXTENSIONS` | No | `txt,md,csv,json,html` | Allowed file extensions |
| `SSRF_BLOCK_PRIVATE_IPS` | No | `true` | Block private IPs in crawler |
| `SSRF_BLOCK_LOCALHOST` | No | `true` | Block localhost in crawler |
| `SSRF_BLOCK_METADATA` | No | `true` | Block metadata endpoints |
| `CRAWL_TIMEOUT` | No | `30` | Crawl timeout (seconds) |
| `CRAWL_MAX_PAGES` | No | `100` | Max pages to crawl |
| `ENABLE_PROMPT_INJECTION_DETECTION` | No | `true` | Enable prompt injection detection |
| `PROMPT_INJECTION_THRESHOLD` | No | `0.7` | Prompt injection threshold |
| `ADMIN_KEY` | No | - | Legacy admin key |
| `DEFAULT_WORKSPACE_SLUG` | No | `default` | Default workspace slug |
| `WIDGET_KEY_PREFIX` | No | `cfq_pub` | Widget key prefix |
| `RATE_LIMIT_REQUESTS` | No | `100` | Rate limit requests |
| `RATE_LIMIT_WINDOW` | No | `60` | Rate limit window (seconds) |
| `ANALYTICS_RETENTION_DAYS` | No | `90` | Analytics retention |
| `ENABLE_ANALYTICS` | No | `true` | Enable analytics |

*At least one LLM provider required for chat functionality

### Docker Compose (`.env`)
| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `citefaq` | Database user |
| `POSTGRES_PASSWORD` | `citefaq_dev_password` | Database password |
| `POSTGRES_DB` | `citefaq` | Database name |

## Development Workflow

1. **Feature branches** from `main`
2. **Run tests** before committing
3. **Update migrations** for schema changes: `alembic revision --autogenerate -m "description"`
4. **Seed data** for testing: `python -m app.seed`
5. **Open PR** for review

## Troubleshooting

### Database Connection Issues
```bash
# Check if postgres is running
docker-compose ps

# View postgres logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d
```

### Migration Issues
```bash
cd backend
alembic current          # Check current revision
alembic history          # View migration history
alembic upgrade head     # Apply pending migrations
alembic downgrade -1     # Rollback last migration
```

### Port Conflicts
- Backend: 8000
- Frontend: 5173
- Database: 5432
- Change in `docker-compose.yml` if needed

### Widget Not Loading
```bash
# Rebuild widget
cd widget
npm run build

# Check dist folder
ls -la dist/

# Verify widget.js is valid JS
head -20 dist/citefaq-widget.js
```

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a PR

---

**Built with**: FastAPI, React 19, TypeScript, Vite, Tailwind CSS, PostgreSQL 16, SQLAlchemy 2.0, Alembic, pgvector