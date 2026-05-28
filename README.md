# Sistema de Reservas

SaaS multi-tenant para gestión de citas y reservas online. Los negocios crean su perfil y configuran sus servicios; los clientes reservan desde una URL pública sin necesidad de cuenta.

Casos de uso: barberías, consultorios médicos, salones de belleza, estudios de fotografía, etc.

## Stack

### Backend
- **FastAPI 0.115** + **SQLAlchemy 2.0 async**
- **PostgreSQL 16** — multi-tenant con Row Level Security (RLS)
- **Redis** + **Celery** — tareas en background (emails)
- **Alembic** — migraciones
- **Resend** — envío de emails
- **MinIO** — almacenamiento de archivos
- **Docker** + **Docker Compose**

### Frontend
- **React 19** + **Vite 6**
- **TailwindCSS**
- **TanStack Query** — server state
- **Zustand** — client state (auth)
- **React Hook Form** + **Zod** — formularios y validación
- **React Router v7** (createBrowserRouter)

## Arquitectura

- **Multi-tenant:** `tenant_id` en cada tabla + PostgreSQL RLS para aislamiento total de datos entre negocios
- **Anti-doble-booking:** `pg_advisory_xact_lock` a nivel de transacción en PostgreSQL
- **Timezones:** todo almacenado en UTC, conversión a zona local en el backend con `zoneinfo`
- **API versionada:** `/api/v1/`
- **Auth:** JWT (access + refresh tokens)

## Tipos de usuario

| Rol | Acceso | Descripción |
|-----|--------|-------------|
| Admin del negocio | `/admin/*` (protegido) | Login con JWT, gestiona servicios, staff, disponibilidad y reservas |
| Cliente final | `/b/{slug}` (público) | Sin cuenta, reserva en 3 pasos por URL del negocio |

## Instalación

### Requisitos
- Docker y Docker Compose
- Python 3.12+
- Node.js 20+

### Con Docker (recomendado)

```bash
# Clonar el repositorio
git clone https://github.com/edeiker28/reservas.git
cd reservas

# Levantar todos los servicios
docker-compose up -d
```

### Manual

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Variables de entorno (crear archivo .env)
cp .env.example .env

# Correr migraciones
alembic upgrade head

# Iniciar servidor
uvicorn app.main:app --reload --port 8000
```

```bash
# Frontend
cd frontend
npm install

# Variables de entorno
cp .env.example .env.local
# Configurar VITE_API_URL=http://localhost:8000

npm run dev
```

## Estructura del proyecto

```
reservas/
├── backend/
│   ├── app/
│   │   ├── api/          # routers FastAPI
│   │   ├── models/       # modelos SQLAlchemy
│   │   ├── schemas/      # schemas Pydantic
│   │   ├── services/     # lógica de negocio
│   │   └── main.py
│   ├── alembic/          # migraciones
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/          # cliente Axios + interceptors
│       ├── components/
│       ├── pages/        # admin/* y booking público
│       ├── schemas/      # validación Zod
│       ├── store/        # Zustand (auth)
│       └── router.jsx
└── docker-compose.yml
```

## Endpoints principales

```
POST   /api/v1/auth/login
POST   /api/v1/auth/refresh

GET    /api/v1/admin/services
POST   /api/v1/admin/services
GET    /api/v1/admin/staff
GET    /api/v1/admin/bookings

GET    /api/v1/public/{slug}/services   # sin autenticación
POST   /api/v1/public/{slug}/bookings   # sin autenticación
```

## Tests

```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm run test
```

## Deploy (stack gratuito)

| Servicio | Plataforma |
|----------|-----------|
| PostgreSQL | Supabase free tier |
| Redis | Upstash free tier |
| Backend | Render free tier |
| Frontend | Vercel |

> **Nota:** Celery está desactivado en el plan gratuito de Render. El resto de la aplicación funciona sin él.
