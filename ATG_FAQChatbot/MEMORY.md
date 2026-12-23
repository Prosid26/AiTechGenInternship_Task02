# ATG_FAQChatbot - Progress Tracking

## Project Status: Initial Scaffold Complete

### Completed Tasks
- [x] Root directory structure created
- [x] docker-compose.yml (PostgreSQL 16, API, Web services)
- [x] .env.example (environment template)
- [x] render.yaml (Render Blueprint)
- [x] README.md (documentation)
- [x] MEMORY.md (this file)
- [x] Backend directory structure
- [x] Frontend directory structure
- [x] Widget directory structure

### Backend (FastAPI) - Files Created
- [x] requirements.txt
- [x] alembic.ini
- [x] alembic/env.py (with postgres:// normalization)
- [x] alembic/script.py.mako
- [x] app/main.py (FastAPI with /health, /api/v1/health, /widget/citefaq-widget.js)
- [x] app/seed.py (seeds default workspace, sample FAQs, widget key)
- [x] app/core/config.py (settings management)
- [x] app/core/security.py (JWT, password hashing)
- [x] app/core/database.py (SQLAlchemy async engine)
- [x] app/models/__init__.py
- [x] app/models/user.py
- [x] app/models/workspace.py
- [x] app/models/faq.py
- [x] app/models/chat.py
- [x] app/models/widget_key.py
- [x] app/schemas/__init__.py
- [x] app/schemas/user.py
- [x] app/schemas/workspace.py
- [x] app/schemas/faq.py
- [x] app/schemas/chat.py
- [x] app/schemas/widget.py
- [x] app/api/__init__.py
- [x] app/api/deps.py (dependencies)
- [x] app/api/v1/__init__.py
- [x] app/api/v1/auth.py
- [x] app/api/v1/workspaces.py
- [x] app/api/v1/faqs.py
- [x] app/api/v1/chat.py
- [x] app/api/v1/widget.py
- [x] app/api/v1/health.py
- [x] app/services/__init__.py
- [x] app/services/synthesis_service.py (provider-agnostic)
- [x] app/services/embedding_service.py
- [x] app/services/vector_search.py
- [x] app/services/workspace_service.py
- [x] app/services/faq_service.py
- [x] app/services/chat_service.py
- [x] app/db/__init__.py
- [x] app/db/session.py
- [x] tests/__init__.py
- [x] tests/conftest.py
- [x] tests/test_health.py
- [x] tests/test_auth.py
- [x] tests/test_workspaces.py
- [x] tests/test_faqs.py
- [x] tests/test_chat.py

### Frontend (React 19 + TypeScript + Vite + Tailwind) - Files Created
- [x] package.json
- [x] vite.config.ts
- [x] tsconfig.json
- [x] tailwind.config.js
- [x] postcss.config.js
- [x] index.html
- [x] src/main.tsx
- [x] src/App.tsx
- [x] src/config/backend.ts
- [x] src/types/index.ts
- [x] src/hooks/useAuth.ts
- [x] src/hooks/useWorkspaces.ts
- [x] src/hooks/useFAQs.ts
- [x] src/hooks/useChat.ts
- [x] src/services/api.ts
- [x] src/services/auth.ts
- [x] src/components/Layout.tsx
- [x] src/components/Sidebar.tsx
- [x] src/components/ChatInterface.tsx
- [x] src/components/FAQList.tsx
- [x] src/components/WidgetSettings.tsx
- [x] src/pages/Login.tsx
- [x] src/pages/Register.tsx
- [x] src/pages/Dashboard.tsx
- [x] src/pages/WorkspaceDetail.tsx
- [x] src/pages/FAQManagement.tsx
- [x] src/pages/Settings.tsx

### Widget (IIFE + Shadow DOM) - Files Created
- [x] package.json
- [x] vite.config.ts (IIFE build config)
- [x] src/widget.ts (Shadow DOM IIFE entry)
- [x] src/styles.css (isolated styles)
- [x] demo/index.html (uses data-widget-key="cfq_pub_default_workspace")
- [x] demo/package.json

### Next Steps (Priority Order)
1. **Backend Implementation** - Complete all service implementations
2. **Database Migrations** - Create initial migration with alembic
3. **Frontend Integration** - Connect React components to API
4. **Widget Functionality** - Implement chat UI and messaging
5. **Testing** - Write unit and integration tests
6. **Deployment** - Test Render Blueprint deployment

### Known Issues / Decisions
- Using `postgresql+psycopg://` dialect for SQLAlchemy 2.0 compatibility
- Widget builds to `widget/dist/citefaq-widget.js` as IIFE
- Frontend uses Vite proxy for API calls in development
- Render Blueprint uses static sites for frontend and widget
- LLM provider is abstracted via `synthesis_service.py` for easy swapping

### Environment Variables Needed for Production
- [ ] SECRET_KEY (32+ char random string)
- [ ] DATABASE_URL (from Render PostgreSQL)
- [ ] FRONTEND_URL (Render frontend URL)
- [ ] WIDGET_ORIGIN (same as FRONTEND_URL)
- [ ] OPENAI_API_KEY or ANTHROPIC_API_KEY (for chat synthesis)

---
*Last updated: 2026-12-23*