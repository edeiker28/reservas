# Reservas SaaS — Frontend MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir el frontend completo del SaaS de reservas: panel admin con gestión de servicios, staff, disponibilidad y reservas; y página pública de booking por slug para que los clientes finales reserven sin cuenta.

**Architecture:** SPA en React 19 + Vite con dos zonas diferenciadas: `/admin/*` protegido por JWT (Zustand + TanStack Query), y `/b/:slug` público sin autenticación. El estado del servidor se maneja con TanStack Query v5; el estado de auth persiste en localStorage vía Zustand persist. React Hook Form + Zod validan todos los formularios antes de hacer fetch.

**Tech Stack:** React 19, Vite 6, TailwindCSS v3, React Router v6, TanStack Query v5, Zustand v4, React Hook Form v7, Zod v3, Axios v1, Vitest + Testing Library

**API Base:** `http://localhost:8000` (configurable vía `VITE_API_URL`). El backend ya tiene CORS configurado para `http://localhost:5173`.

---

## File Map

| Archivo | Responsabilidad |
|---------|----------------|
| `frontend/package.json` | Dependencias y scripts |
| `frontend/vite.config.js` | Config Vite + Vitest + alias `@` |
| `frontend/tailwind.config.js` | Tema TailwindCSS |
| `frontend/postcss.config.js` | PostCSS para Tailwind |
| `frontend/index.html` | Entry point HTML |
| `frontend/src/main.jsx` | Monta React + QueryClient + Router |
| `frontend/src/App.jsx` | RouterProvider raíz |
| `frontend/src/router.jsx` | Todas las rutas (admin + public) |
| `frontend/src/api/client.js` | Instancia Axios + interceptors JWT |
| `frontend/src/api/auth.js` | register, login functions |
| `frontend/src/api/services.js` | list, create, update, remove services |
| `frontend/src/api/staff.js` | list, create, update, remove staff |
| `frontend/src/api/availability.js` | listRules, createRule, deleteRule |
| `frontend/src/api/bookings.js` | listBookings, updateStatus |
| `frontend/src/api/dashboard.js` | getStats |
| `frontend/src/api/public.js` | getSlots, createBooking |
| `frontend/src/store/auth.js` | Zustand store: token, setAuth, logout |
| `frontend/src/schemas/auth.js` | Zod schemas: registerSchema, loginSchema |
| `frontend/src/schemas/service.js` | Zod schema: serviceSchema |
| `frontend/src/schemas/staff.js` | Zod schema: staffSchema |
| `frontend/src/schemas/booking.js` | Zod schema: bookingFormSchema |
| `frontend/src/components/ui/Button.jsx` | Botón reutilizable con variantes |
| `frontend/src/components/ui/Input.jsx` | Input con label + error |
| `frontend/src/components/ui/Modal.jsx` | Overlay modal |
| `frontend/src/components/ui/Badge.jsx` | Badge de status |
| `frontend/src/components/ui/Spinner.jsx` | Spinner de carga |
| `frontend/src/components/layout/AdminLayout.jsx` | Shell admin: sidebar + topbar + outlet |
| `frontend/src/components/layout/Sidebar.jsx` | Navegación lateral |
| `frontend/src/components/layout/Topbar.jsx` | Barra superior con logout |
| `frontend/src/components/ProtectedRoute.jsx` | Redirect a login si no hay token |
| `frontend/src/pages/auth/LoginPage.jsx` | Formulario de login |
| `frontend/src/pages/auth/RegisterPage.jsx` | Formulario de registro de negocio |
| `frontend/src/pages/admin/DashboardPage.jsx` | Estadísticas del mes |
| `frontend/src/pages/admin/ServicesPage.jsx` | CRUD de servicios |
| `frontend/src/pages/admin/StaffPage.jsx` | CRUD de staff |
| `frontend/src/pages/admin/AvailabilityPage.jsx` | Horarios por empleado |
| `frontend/src/pages/admin/BookingsPage.jsx` | Lista de reservas + cambio de status |
| `frontend/src/pages/public/BookingPage.jsx` | Flujo de reserva pública (stepper) |
| `frontend/src/pages/public/ConfirmationPage.jsx` | Pantalla de confirmación post-booking |
| `frontend/src/test/setup.js` | Setup de Testing Library |

---

## Task 1: Configuración del proyecto

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/postcss.config.js`
- Create: `frontend/index.html`
- Create: `frontend/src/main.jsx`
- Create: `frontend/src/App.jsx`
- Create: `frontend/src/test/setup.js`
- Create: `frontend/.env.example`
- Create: `frontend/.gitignore`

- [ ] **Step 1: Crear `frontend/package.json`**

```json
{
  "name": "reservas-frontend",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview",
    "test": "vitest",
    "test:ui": "vitest --ui"
  },
  "dependencies": {
    "@hookform/resolvers": "^3.9.0",
    "@tanstack/react-query": "^5.62.0",
    "@tanstack/react-query-devtools": "^5.62.0",
    "axios": "^1.7.9",
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "react-hook-form": "^7.54.0",
    "react-router-dom": "^6.28.0",
    "zod": "^3.23.8",
    "zustand": "^4.5.5"
  },
  "devDependencies": {
    "@testing-library/jest-dom": "^6.6.3",
    "@testing-library/react": "^16.1.0",
    "@testing-library/user-event": "^14.5.2",
    "@vitejs/plugin-react": "^4.3.4",
    "autoprefixer": "^10.4.20",
    "jsdom": "^25.0.1",
    "postcss": "^8.4.49",
    "tailwindcss": "^3.4.17",
    "vite": "^6.0.5",
    "vitest": "^2.1.8"
  }
}
```

- [ ] **Step 2: Instalar dependencias**

```powershell
cd C:\proyectos\reservas\frontend
npm install
```

Esperado: `node_modules/` creado sin errores.

- [ ] **Step 3: Crear `frontend/vite.config.js`**

```javascript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5173,
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.js',
  },
})
```

- [ ] **Step 4: Crear `frontend/tailwind.config.js`**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eef2ff',
          100: '#e0e7ff',
          600: '#4f46e5',
          700: '#4338ca',
          800: '#3730a3',
        },
      },
    },
  },
  plugins: [],
}
```

- [ ] **Step 5: Crear `frontend/postcss.config.js`**

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

- [ ] **Step 6: Crear `frontend/index.html`**

```html
<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Reservas SaaS</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
```

- [ ] **Step 7: Crear `frontend/src/main.jsx`**

```jsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
import App from './App'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 30_000,
    },
  },
})

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <App />
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  </StrictMode>
)
```

- [ ] **Step 8: Crear `frontend/src/index.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

- [ ] **Step 9: Crear `frontend/src/App.jsx`** (stub — se completa en Task 3)

```jsx
export default function App() {
  return <div>Reservas SaaS</div>
}
```

- [ ] **Step 10: Crear `frontend/src/test/setup.js`**

```javascript
import '@testing-library/jest-dom'
```

- [ ] **Step 11: Crear `frontend/.env.example`**

```
VITE_API_URL=http://localhost:8000
```

- [ ] **Step 12: Crear `frontend/.env` local**

```powershell
copy frontend\.env.example frontend\.env
```

- [ ] **Step 13: Crear `frontend/.gitignore`**

```
node_modules
dist
.env
```

- [ ] **Step 14: Verificar que Vite arranca**

```powershell
cd C:\proyectos\reservas\frontend
npm run dev
```

Esperado: `Local: http://localhost:5173/` — abrir en browser y ver "Reservas SaaS".

- [ ] **Step 15: Commit**

```bash
cd C:\proyectos\reservas
git add frontend/
git commit -m "feat: initialize React frontend with Vite, Tailwind, TanStack Query"
```

---

## Task 2: API Client + Auth Store

**Files:**
- Create: `frontend/src/api/client.js`
- Create: `frontend/src/store/auth.js`
- Create: `frontend/src/api/auth.js`
- Test: `frontend/src/store/auth.test.js`

- [ ] **Step 1: Escribir test del store**

```javascript
// frontend/src/store/auth.test.js
import { describe, it, expect, beforeEach } from 'vitest'
import { act } from '@testing-library/react'

// Reset store between tests
beforeEach(() => {
  localStorage.clear()
})

describe('useAuthStore', () => {
  it('initial state has no token or user', async () => {
    const { useAuthStore } = await import('./auth')
    const state = useAuthStore.getState()
    expect(state.token).toBeNull()
    expect(state.user).toBeNull()
  })

  it('setAuth stores token and user', async () => {
    const { useAuthStore } = await import('./auth')
    act(() => {
      useAuthStore.getState().setAuth('my-token', { email: 'a@a.com' })
    })
    expect(useAuthStore.getState().token).toBe('my-token')
    expect(useAuthStore.getState().user).toEqual({ email: 'a@a.com' })
  })

  it('logout clears token and user', async () => {
    const { useAuthStore } = await import('./auth')
    act(() => {
      useAuthStore.getState().setAuth('my-token', { email: 'a@a.com' })
      useAuthStore.getState().logout()
    })
    expect(useAuthStore.getState().token).toBeNull()
    expect(useAuthStore.getState().user).toBeNull()
  })
})
```

- [ ] **Step 2: Ejecutar test para verificar que falla**

```powershell
cd C:\proyectos\reservas\frontend
npx vitest run src/store/auth.test.js
```

Esperado: FAIL — módulo no existe.

- [ ] **Step 3: Crear `frontend/src/store/auth.js`**

```javascript
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export const useAuthStore = create(
  persist(
    (set) => ({
      token: null,
      user: null,
      setAuth: (token, user) => set({ token, user }),
      logout: () => set({ token: null, user: null }),
    }),
    { name: 'reservas-auth' }
  )
)
```

- [ ] **Step 4: Ejecutar test para verificar que pasa**

```powershell
npx vitest run src/store/auth.test.js
```

Esperado: 3 tests PASS.

- [ ] **Step 5: Crear `frontend/src/api/client.js`**

```javascript
import axios from 'axios'
import { useAuthStore } from '@/store/auth'

const client = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
})

client.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default client
```

- [ ] **Step 6: Crear `frontend/src/api/auth.js`**

```javascript
import client from './client'

export const apiAuth = {
  register: (data) =>
    client.post('/api/v1/auth/register', data).then((r) => r.data),

  login: (data) =>
    client.post('/api/v1/auth/login', data).then((r) => r.data),
}
```

- [ ] **Step 7: Commit**

```bash
git add frontend/src/
git commit -m "feat: add API client with JWT interceptor and auth store"
```

---

## Task 3: Router + Rutas protegidas

**Files:**
- Create: `frontend/src/components/ProtectedRoute.jsx`
- Create: `frontend/src/router.jsx`
- Modify: `frontend/src/App.jsx`

- [ ] **Step 1: Crear `frontend/src/components/ProtectedRoute.jsx`**

```jsx
import { Navigate } from 'react-router-dom'
import { useAuthStore } from '@/store/auth'

export default function ProtectedRoute({ children }) {
  const token = useAuthStore((s) => s.token)
  if (!token) return <Navigate to="/login" replace />
  return children
}
```

- [ ] **Step 2: Crear `frontend/src/router.jsx`** (con rutas stub — se rellenan en cada task)

```jsx
import { createBrowserRouter, Navigate } from 'react-router-dom'
import ProtectedRoute from '@/components/ProtectedRoute'

// Auth pages
import LoginPage from '@/pages/auth/LoginPage'
import RegisterPage from '@/pages/auth/RegisterPage'

// Admin pages (stubs por ahora)
import AdminLayout from '@/components/layout/AdminLayout'
import DashboardPage from '@/pages/admin/DashboardPage'
import ServicesPage from '@/pages/admin/ServicesPage'
import StaffPage from '@/pages/admin/StaffPage'
import AvailabilityPage from '@/pages/admin/AvailabilityPage'
import BookingsPage from '@/pages/admin/BookingsPage'

// Public pages
import BookingPage from '@/pages/public/BookingPage'
import ConfirmationPage from '@/pages/public/ConfirmationPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Navigate to="/admin" replace />,
  },
  {
    path: '/login',
    element: <LoginPage />,
  },
  {
    path: '/register',
    element: <RegisterPage />,
  },
  {
    path: '/admin',
    element: (
      <ProtectedRoute>
        <AdminLayout />
      </ProtectedRoute>
    ),
    children: [
      { index: true, element: <DashboardPage /> },
      { path: 'services', element: <ServicesPage /> },
      { path: 'staff', element: <StaffPage /> },
      { path: 'availability', element: <AvailabilityPage /> },
      { path: 'bookings', element: <BookingsPage /> },
    ],
  },
  {
    path: '/b/:slug',
    element: <BookingPage />,
  },
  {
    path: '/b/:slug/confirmation',
    element: <ConfirmationPage />,
  },
])
```

- [ ] **Step 3: Crear stubs de todas las páginas necesarias para que el router compile**

Crear estos archivos con un stub mínimo cada uno:

`frontend/src/pages/auth/LoginPage.jsx`:
```jsx
export default function LoginPage() { return <div>Login</div> }
```

`frontend/src/pages/auth/RegisterPage.jsx`:
```jsx
export default function RegisterPage() { return <div>Register</div> }
```

`frontend/src/pages/admin/DashboardPage.jsx`:
```jsx
export default function DashboardPage() { return <div>Dashboard</div> }
```

`frontend/src/pages/admin/ServicesPage.jsx`:
```jsx
export default function ServicesPage() { return <div>Services</div> }
```

`frontend/src/pages/admin/StaffPage.jsx`:
```jsx
export default function StaffPage() { return <div>Staff</div> }
```

`frontend/src/pages/admin/AvailabilityPage.jsx`:
```jsx
export default function AvailabilityPage() { return <div>Availability</div> }
```

`frontend/src/pages/admin/BookingsPage.jsx`:
```jsx
export default function BookingsPage() { return <div>Bookings</div> }
```

`frontend/src/pages/public/BookingPage.jsx`:
```jsx
export default function BookingPage() { return <div>Booking</div> }
```

`frontend/src/pages/public/ConfirmationPage.jsx`:
```jsx
export default function ConfirmationPage() { return <div>Confirmation</div> }
```

`frontend/src/components/layout/AdminLayout.jsx`:
```jsx
import { Outlet } from 'react-router-dom'
export default function AdminLayout() { return <div><Outlet /></div> }
```

- [ ] **Step 4: Actualizar `frontend/src/App.jsx`**

```jsx
import { RouterProvider } from 'react-router-dom'
import { router } from './router'

export default function App() {
  return <RouterProvider router={router} />
}
```

- [ ] **Step 5: Verificar que el dev server compila sin errores**

```powershell
cd C:\proyectos\reservas\frontend
npm run dev
```

Navegar a `http://localhost:5173/login` — debe mostrar "Login" sin errores en consola.

- [ ] **Step 6: Commit**

```bash
git add frontend/src/
git commit -m "feat: add React Router with protected routes and page stubs"
```

---

## Task 4: Componentes UI reutilizables

**Files:**
- Create: `frontend/src/components/ui/Button.jsx`
- Create: `frontend/src/components/ui/Input.jsx`
- Create: `frontend/src/components/ui/Modal.jsx`
- Create: `frontend/src/components/ui/Badge.jsx`
- Create: `frontend/src/components/ui/Spinner.jsx`

- [ ] **Step 1: Crear `frontend/src/components/ui/Button.jsx`**

```jsx
const variants = {
  primary: 'bg-primary-600 text-white hover:bg-primary-700 focus:ring-primary-600',
  secondary: 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50 focus:ring-gray-400',
  danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-600',
  ghost: 'text-gray-600 hover:bg-gray-100 focus:ring-gray-400',
}

export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  type = 'button',
  onClick,
  className = '',
}) {
  const sizeClass = size === 'sm' ? 'px-3 py-1.5 text-sm' : 'px-4 py-2 text-sm'
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled || loading}
      className={`inline-flex items-center gap-2 font-medium rounded-lg focus:outline-none focus:ring-2 focus:ring-offset-2 transition-colors disabled:opacity-50 disabled:cursor-not-allowed ${variants[variant]} ${sizeClass} ${className}`}
    >
      {loading && (
        <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
      )}
      {children}
    </button>
  )
}
```

- [ ] **Step 2: Crear `frontend/src/components/ui/Input.jsx`**

```jsx
export default function Input({ label, error, id, className = '', ...props }) {
  return (
    <div className="space-y-1">
      {label && (
        <label htmlFor={id} className="block text-sm font-medium text-gray-700">
          {label}
        </label>
      )}
      <input
        id={id}
        className={`block w-full rounded-lg border px-3 py-2 text-sm shadow-sm transition-colors focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-primary-600 ${
          error ? 'border-red-400 bg-red-50' : 'border-gray-300 bg-white'
        } ${className}`}
        {...props}
      />
      {error && <p className="text-xs text-red-600">{error}</p>}
    </div>
  )
}
```

- [ ] **Step 3: Crear `frontend/src/components/ui/Modal.jsx`**

```jsx
import { useEffect } from 'react'

export default function Modal({ open, onClose, title, children, size = 'md' }) {
  useEffect(() => {
    if (open) document.body.style.overflow = 'hidden'
    else document.body.style.overflow = ''
    return () => { document.body.style.overflow = '' }
  }, [open])

  if (!open) return null

  const sizeClass = {
    sm: 'max-w-sm',
    md: 'max-w-lg',
    lg: 'max-w-2xl',
  }[size]

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className={`relative bg-white rounded-xl shadow-xl w-full ${sizeClass}`}>
        <div className="flex items-center justify-between px-6 py-4 border-b">
          <h2 className="text-lg font-semibold text-gray-900">{title}</h2>
          <button
            onClick={onClose}
            className="p-1 rounded-lg text-gray-400 hover:text-gray-600 hover:bg-gray-100"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
        <div className="px-6 py-4">{children}</div>
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Crear `frontend/src/components/ui/Badge.jsx`**

```jsx
const statusConfig = {
  confirmed: { label: 'Confirmada', class: 'bg-green-100 text-green-800' },
  cancelled: { label: 'Cancelada', class: 'bg-red-100 text-red-800' },
  no_show: { label: 'No asistió', class: 'bg-orange-100 text-orange-800' },
  completed: { label: 'Completada', class: 'bg-blue-100 text-blue-800' },
  pending: { label: 'Pendiente', class: 'bg-yellow-100 text-yellow-800' },
  free: { label: 'Gratis', class: 'bg-gray-100 text-gray-800' },
  basic: { label: 'Basic', class: 'bg-indigo-100 text-indigo-800' },
  premium: { label: 'Premium', class: 'bg-purple-100 text-purple-800' },
}

export default function Badge({ status, label }) {
  const config = statusConfig[status] || { label: label || status, class: 'bg-gray-100 text-gray-800' }
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${config.class}`}>
      {config.label}
    </span>
  )
}
```

- [ ] **Step 5: Crear `frontend/src/components/ui/Spinner.jsx`**

```jsx
export default function Spinner({ size = 'md', className = '' }) {
  const sizeClass = { sm: 'w-4 h-4', md: 'w-8 h-8', lg: 'w-12 h-12' }[size]
  return (
    <div className={`flex items-center justify-center ${className}`}>
      <svg className={`animate-spin text-primary-600 ${sizeClass}`} fill="none" viewBox="0 0 24 24">
        <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
        <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
      </svg>
    </div>
  )
}
```

- [ ] **Step 6: Verificar que el proyecto sigue compilando**

```powershell
npm run dev
```

- [ ] **Step 7: Commit**

```bash
git add frontend/src/components/ui/
git commit -m "feat: add reusable UI components (Button, Input, Modal, Badge, Spinner)"
```

---

## Task 5: Admin Layout

**Files:**
- Create: `frontend/src/components/layout/Sidebar.jsx`
- Create: `frontend/src/components/layout/Topbar.jsx`
- Modify: `frontend/src/components/layout/AdminLayout.jsx`

- [ ] **Step 1: Crear `frontend/src/components/layout/Sidebar.jsx`**

```jsx
import { NavLink } from 'react-router-dom'

const navItems = [
  {
    to: '/admin',
    end: true,
    label: 'Dashboard',
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
      </svg>
    ),
  },
  {
    to: '/admin/services',
    label: 'Servicios',
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
      </svg>
    ),
  },
  {
    to: '/admin/staff',
    label: 'Empleados',
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
  },
  {
    to: '/admin/availability',
    label: 'Horarios',
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
    ),
  },
  {
    to: '/admin/bookings',
    label: 'Reservas',
    icon: (
      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
          d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
      </svg>
    ),
  },
]

export default function Sidebar() {
  return (
    <aside className="w-64 bg-gray-900 min-h-screen flex flex-col">
      <div className="px-6 py-5 border-b border-gray-800">
        <span className="text-white font-bold text-lg">📅 Reservas</span>
      </div>
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.end}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-white'
              }`
            }
          >
            {item.icon}
            {item.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  )
}
```

- [ ] **Step 2: Crear `frontend/src/components/layout/Topbar.jsx`**

```jsx
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/auth'
import Button from '@/components/ui/Button'

export default function Topbar({ title }) {
  const navigate = useNavigate()
  const { user, logout } = useAuthStore()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <h1 className="text-lg font-semibold text-gray-900">{title}</h1>
      <div className="flex items-center gap-4">
        {user && (
          <span className="text-sm text-gray-500">{user.email}</span>
        )}
        <Button variant="secondary" size="sm" onClick={handleLogout}>
          Cerrar sesión
        </Button>
      </div>
    </header>
  )
}
```

- [ ] **Step 3: Actualizar `frontend/src/components/layout/AdminLayout.jsx`**

```jsx
import { Outlet, useLocation } from 'react-router-dom'
import Sidebar from './Sidebar'
import Topbar from './Topbar'

const pageTitles = {
  '/admin': 'Dashboard',
  '/admin/services': 'Servicios',
  '/admin/staff': 'Empleados',
  '/admin/availability': 'Horarios',
  '/admin/bookings': 'Reservas',
}

export default function AdminLayout() {
  const location = useLocation()
  const title = pageTitles[location.pathname] || 'Admin'

  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar />
      <div className="flex-1 flex flex-col">
        <Topbar title={title} />
        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Verificar el layout**

```powershell
npm run dev
```

Navegar a `http://localhost:5173/admin` — debe mostrar el sidebar gris oscuro, topbar blanco y contenido "Dashboard".

- [ ] **Step 5: Commit**

```bash
git add frontend/src/components/layout/
git commit -m "feat: add admin layout with sidebar navigation and topbar"
```

---

## Task 6: Páginas de Auth (Login + Register)

**Files:**
- Create: `frontend/src/schemas/auth.js`
- Modify: `frontend/src/pages/auth/LoginPage.jsx`
- Modify: `frontend/src/pages/auth/RegisterPage.jsx`
- Test: `frontend/src/schemas/auth.test.js`

- [ ] **Step 1: Escribir test de schemas**

```javascript
// frontend/src/schemas/auth.test.js
import { describe, it, expect } from 'vitest'
import { loginSchema, registerSchema } from './auth'

describe('loginSchema', () => {
  it('passes with valid email and password', () => {
    const result = loginSchema.safeParse({ email: 'a@b.com', password: 'pass1234' })
    expect(result.success).toBe(true)
  })

  it('fails with invalid email', () => {
    const result = loginSchema.safeParse({ email: 'not-email', password: 'pass1234' })
    expect(result.success).toBe(false)
  })

  it('fails with short password', () => {
    const result = loginSchema.safeParse({ email: 'a@b.com', password: 'short' })
    expect(result.success).toBe(false)
  })
})

describe('registerSchema', () => {
  it('passes with valid data', () => {
    const result = registerSchema.safeParse({
      business_name: 'Mi Barbería',
      slug: 'mi-barberia',
      email: 'a@b.com',
      password: 'securepass',
      timezone: 'America/Bogota',
    })
    expect(result.success).toBe(true)
  })

  it('fails with invalid slug (uppercase)', () => {
    const result = registerSchema.safeParse({
      business_name: 'Test',
      slug: 'Mi-Slug',
      email: 'a@b.com',
      password: 'securepass',
    })
    expect(result.success).toBe(false)
  })

  it('fails with slug too short', () => {
    const result = registerSchema.safeParse({
      business_name: 'Test',
      slug: 'ab',
      email: 'a@b.com',
      password: 'securepass',
    })
    expect(result.success).toBe(false)
  })
})
```

- [ ] **Step 2: Ejecutar test para verificar que falla**

```powershell
npx vitest run src/schemas/auth.test.js
```

Esperado: FAIL — módulo no existe.

- [ ] **Step 3: Crear `frontend/src/schemas/auth.js`**

```javascript
import { z } from 'zod'

export const loginSchema = z.object({
  email: z.string().email('Email inválido'),
  password: z.string().min(8, 'Mínimo 8 caracteres').max(72),
})

export const registerSchema = z.object({
  business_name: z.string().min(1, 'Nombre requerido').max(200),
  slug: z
    .string()
    .min(3, 'Mínimo 3 caracteres')
    .max(63)
    .regex(/^[a-z0-9]+(-[a-z0-9]+)*$/, 'Solo minúsculas, números y guiones. No puede empezar ni terminar con guión.'),
  timezone: z.string().min(1).default('America/Bogota'),
  email: z.string().email('Email inválido'),
  password: z.string().min(8, 'Mínimo 8 caracteres').max(72),
})
```

- [ ] **Step 4: Ejecutar test para verificar que pasa**

```powershell
npx vitest run src/schemas/auth.test.js
```

Esperado: 6 tests PASS.

- [ ] **Step 5: Escribir `frontend/src/pages/auth/LoginPage.jsx`**

```jsx
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { loginSchema } from '@/schemas/auth'
import { apiAuth } from '@/api/auth'
import { useAuthStore } from '@/store/auth'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'

export default function LoginPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(loginSchema),
  })

  const mutation = useMutation({
    mutationFn: apiAuth.login,
    onSuccess: (data) => {
      setAuth(data.access_token, { email: undefined })
      navigate('/admin')
    },
  })

  const onSubmit = (data) => mutation.mutate(data)

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 w-full max-w-md p-8">
        <div className="text-center mb-8">
          <span className="text-3xl">📅</span>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Iniciar sesión</h1>
          <p className="mt-1 text-sm text-gray-500">Accede a tu panel de reservas</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            id="email"
            label="Email"
            type="email"
            placeholder="tu@negocio.com"
            error={errors.email?.message}
            {...register('email')}
          />
          <Input
            id="password"
            label="Contraseña"
            type="password"
            placeholder="••••••••"
            error={errors.password?.message}
            {...register('password')}
          />

          {mutation.isError && (
            <p className="text-sm text-red-600 text-center">
              {mutation.error?.response?.data?.detail || 'Credenciales incorrectas'}
            </p>
          )}

          <Button
            type="submit"
            loading={mutation.isPending}
            className="w-full justify-center"
          >
            Entrar
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-500">
          ¿No tienes cuenta?{' '}
          <Link to="/register" className="text-primary-600 hover:underline font-medium">
            Registra tu negocio
          </Link>
        </p>
      </div>
    </div>
  )
}
```

- [ ] **Step 6: Escribir `frontend/src/pages/auth/RegisterPage.jsx`**

```jsx
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useNavigate, Link } from 'react-router-dom'
import { registerSchema } from '@/schemas/auth'
import { apiAuth } from '@/api/auth'
import { useAuthStore } from '@/store/auth'
import Input from '@/components/ui/Input'
import Button from '@/components/ui/Button'

export default function RegisterPage() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(registerSchema),
    defaultValues: { timezone: 'America/Bogota' },
  })

  const mutation = useMutation({
    mutationFn: apiAuth.register,
    onSuccess: (data) => {
      setAuth(data.access_token, { email: undefined })
      navigate('/admin')
    },
  })

  const onSubmit = (data) => mutation.mutate(data)

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 w-full max-w-md p-8">
        <div className="text-center mb-8">
          <span className="text-3xl">📅</span>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Registra tu negocio</h1>
          <p className="mt-1 text-sm text-gray-500">Crea tu sistema de reservas en minutos</p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            id="business_name"
            label="Nombre del negocio"
            placeholder="Mi Barbería"
            error={errors.business_name?.message}
            {...register('business_name')}
          />
          <div>
            <Input
              id="slug"
              label="URL de reservas"
              placeholder="mi-barberia"
              error={errors.slug?.message}
              {...register('slug')}
            />
            <p className="mt-1 text-xs text-gray-500">
              tureservas.com/b/<strong>mi-barberia</strong>
            </p>
          </div>
          <Input
            id="email"
            label="Tu email"
            type="email"
            placeholder="tu@negocio.com"
            error={errors.email?.message}
            {...register('email')}
          />
          <Input
            id="password"
            label="Contraseña"
            type="password"
            placeholder="Mínimo 8 caracteres"
            error={errors.password?.message}
            {...register('password')}
          />

          {mutation.isError && (
            <p className="text-sm text-red-600 text-center">
              {mutation.error?.response?.data?.detail || 'Error al registrar'}
            </p>
          )}

          <Button
            type="submit"
            loading={mutation.isPending}
            className="w-full justify-center"
          >
            Crear cuenta gratis
          </Button>
        </form>

        <p className="mt-6 text-center text-sm text-gray-500">
          ¿Ya tienes cuenta?{' '}
          <Link to="/login" className="text-primary-600 hover:underline font-medium">
            Inicia sesión
          </Link>
        </p>
      </div>
    </div>
  )
}
```

- [ ] **Step 7: Ejecutar todos los tests**

```powershell
npx vitest run
```

Esperado: 9 tests PASS (3 store + 6 schemas).

- [ ] **Step 8: Verificar en browser**

Navegar a `http://localhost:5173/login` — debe mostrar el formulario completo con estilos Tailwind.

- [ ] **Step 9: Commit**

```bash
git add frontend/src/schemas/auth.js frontend/src/schemas/auth.test.js frontend/src/pages/auth/
git commit -m "feat: add auth pages (login and register) with form validation"
```

---

## Task 7: Dashboard Page

**Files:**
- Create: `frontend/src/api/dashboard.js`
- Modify: `frontend/src/pages/admin/DashboardPage.jsx`

- [ ] **Step 1: Crear `frontend/src/api/dashboard.js`**

```javascript
import client from './client'

export const apiDashboard = {
  getStats: () =>
    client.get('/api/v1/admin/dashboard/stats').then((r) => r.data),
}
```

- [ ] **Step 2: Escribir `frontend/src/pages/admin/DashboardPage.jsx`**

```jsx
import { useQuery } from '@tanstack/react-query'
import { apiDashboard } from '@/api/dashboard'
import Spinner from '@/components/ui/Spinner'

function StatCard({ label, value, description, color = 'primary' }) {
  const colorMap = {
    primary: 'text-primary-600',
    green: 'text-green-600',
    orange: 'text-orange-600',
  }
  return (
    <div className="bg-white rounded-xl border border-gray-200 p-6">
      <p className="text-sm font-medium text-gray-500">{label}</p>
      <p className={`mt-2 text-3xl font-bold ${colorMap[color]}`}>{value ?? '—'}</p>
      {description && <p className="mt-1 text-xs text-gray-400">{description}</p>}
    </div>
  )
}

export default function DashboardPage() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: apiDashboard.getStats,
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />
  if (error) return (
    <div className="text-center mt-12 text-red-600">
      Error al cargar estadísticas: {error.message}
    </div>
  )

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">
          Resumen — {data.month}
        </h2>
        <p className="text-sm text-gray-500">Estadísticas del mes actual</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard
          label="Reservas este mes"
          value={data.total_bookings_this_month}
          color="primary"
        />
        <StatCard
          label="Confirmadas"
          value={data.confirmed_this_month}
          color="green"
        />
        <StatCard
          label="Próximas"
          value={data.upcoming}
          description="Reservas confirmadas por venir"
          color="orange"
        />
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/dashboard.js frontend/src/pages/admin/DashboardPage.jsx
git commit -m "feat: add dashboard page with monthly stats"
```

---

## Task 8: Services Page (CRUD)

**Files:**
- Create: `frontend/src/schemas/service.js`
- Create: `frontend/src/api/services.js`
- Modify: `frontend/src/pages/admin/ServicesPage.jsx`
- Test: `frontend/src/schemas/service.test.js`

- [ ] **Step 1: Crear `frontend/src/schemas/service.js`** y su test

```javascript
// frontend/src/schemas/service.test.js
import { describe, it, expect } from 'vitest'
import { serviceSchema } from './service'

describe('serviceSchema', () => {
  it('passes with valid data', () => {
    const result = serviceSchema.safeParse({ name: 'Corte', duration_min: 30, price: '15000' })
    expect(result.success).toBe(true)
  })
  it('fails with negative duration', () => {
    const result = serviceSchema.safeParse({ name: 'Corte', duration_min: -1, price: '0' })
    expect(result.success).toBe(false)
  })
  it('fails with empty name', () => {
    const result = serviceSchema.safeParse({ name: '', duration_min: 30, price: '0' })
    expect(result.success).toBe(false)
  })
})
```

```javascript
// frontend/src/schemas/service.js
import { z } from 'zod'

export const serviceSchema = z.object({
  name: z.string().min(1, 'Nombre requerido').max(200),
  duration_min: z.coerce.number().int().min(1, 'Mínimo 1 minuto').max(480, 'Máximo 8 horas'),
  price: z.coerce.string().default('0'),
})
```

- [ ] **Step 2: Ejecutar test**

```powershell
npx vitest run src/schemas/service.test.js
```

Esperado: 3 tests PASS.

- [ ] **Step 3: Crear `frontend/src/api/services.js`**

```javascript
import client from './client'

export const apiServices = {
  list: () =>
    client.get('/api/v1/admin/services').then((r) => r.data),

  create: (data) =>
    client.post('/api/v1/admin/services', data).then((r) => r.data),

  update: (id, data) =>
    client.patch(`/api/v1/admin/services/${id}`, data).then((r) => r.data),

  remove: (id) =>
    client.delete(`/api/v1/admin/services/${id}`),
}
```

- [ ] **Step 4: Escribir `frontend/src/pages/admin/ServicesPage.jsx`**

```jsx
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiServices } from '@/api/services'
import { serviceSchema } from '@/schemas/service'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

function ServiceForm({ defaultValues, onSubmit, isLoading }) {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(serviceSchema),
    defaultValues: defaultValues || { name: '', duration_min: 30, price: '0' },
  })
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Input label="Nombre" error={errors.name?.message} {...register('name')} />
      <Input label="Duración (minutos)" type="number" error={errors.duration_min?.message} {...register('duration_min')} />
      <Input label="Precio (COP)" type="number" error={errors.price?.message} {...register('price')} />
      <div className="flex justify-end gap-2 pt-2">
        <Button type="submit" loading={isLoading}>Guardar</Button>
      </div>
    </form>
  )
}

export default function ServicesPage() {
  const queryClient = useQueryClient()
  const [modal, setModal] = useState(null) // null | { mode: 'create' | 'edit', service?: object }

  const { data: services = [], isLoading } = useQuery({
    queryKey: ['services'],
    queryFn: apiServices.list,
  })

  const createMutation = useMutation({
    mutationFn: apiServices.create,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] })
      setModal(null)
    },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }) => apiServices.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['services'] })
      setModal(null)
    },
  })

  const deleteMutation = useMutation({
    mutationFn: apiServices.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['services'] }),
  })

  const handleSubmit = (data) => {
    if (modal?.mode === 'create') createMutation.mutate(data)
    else updateMutation.mutate({ id: modal.service.id, data })
  }

  const handleDelete = (service) => {
    if (confirm(`¿Eliminar "${service.name}"?`)) deleteMutation.mutate(service.id)
  }

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Servicios</h2>
          <p className="text-sm text-gray-500">{services.length} servicios registrados</p>
        </div>
        <Button onClick={() => setModal({ mode: 'create' })}>+ Agregar servicio</Button>
      </div>

      {services.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          No hay servicios. Agrega el primero.
        </div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {services.map((service) => (
            <div key={service.id} className="flex items-center justify-between px-4 py-3">
              <div>
                <p className="font-medium text-gray-900">{service.name}</p>
                <p className="text-sm text-gray-500">
                  {service.duration_min} min · ${Number(service.price).toLocaleString('es-CO')} COP
                </p>
              </div>
              <div className="flex gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  onClick={() => setModal({ mode: 'edit', service })}
                >
                  Editar
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  loading={deleteMutation.isPending}
                  onClick={() => handleDelete(service)}
                >
                  Eliminar
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        open={!!modal}
        onClose={() => setModal(null)}
        title={modal?.mode === 'create' ? 'Nuevo servicio' : 'Editar servicio'}
      >
        <ServiceForm
          defaultValues={modal?.service}
          onSubmit={handleSubmit}
          isLoading={createMutation.isPending || updateMutation.isPending}
        />
      </Modal>
    </div>
  )
}
```

- [ ] **Step 5: Commit**

```bash
git add frontend/src/schemas/service.js frontend/src/schemas/service.test.js frontend/src/api/services.js frontend/src/pages/admin/ServicesPage.jsx
git commit -m "feat: add services CRUD page with create/edit/delete modals"
```

---

## Task 9: Staff Page (CRUD)

**Files:**
- Create: `frontend/src/schemas/staff.js`
- Create: `frontend/src/api/staff.js`
- Modify: `frontend/src/pages/admin/StaffPage.jsx`

- [ ] **Step 1: Crear `frontend/src/schemas/staff.js`**

```javascript
import { z } from 'zod'

export const staffSchema = z.object({
  name: z.string().min(1, 'Nombre requerido').max(200),
  email: z.string().email('Email inválido').optional().or(z.literal('')),
})
```

- [ ] **Step 2: Crear `frontend/src/api/staff.js`**

```javascript
import client from './client'

export const apiStaff = {
  list: () =>
    client.get('/api/v1/admin/staff').then((r) => r.data),

  create: (data) =>
    client.post('/api/v1/admin/staff', data).then((r) => r.data),

  update: (id, data) =>
    client.patch(`/api/v1/admin/staff/${id}`, data).then((r) => r.data),

  remove: (id) =>
    client.delete(`/api/v1/admin/staff/${id}`),
}
```

- [ ] **Step 3: Escribir `frontend/src/pages/admin/StaffPage.jsx`**

```jsx
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiStaff } from '@/api/staff'
import { staffSchema } from '@/schemas/staff'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Modal from '@/components/ui/Modal'
import Spinner from '@/components/ui/Spinner'

function StaffForm({ defaultValues, onSubmit, isLoading }) {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(staffSchema),
    defaultValues: defaultValues || { name: '', email: '' },
  })
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Input label="Nombre completo" error={errors.name?.message} {...register('name')} />
      <Input label="Email (opcional)" type="email" error={errors.email?.message} {...register('email')} />
      <div className="flex justify-end pt-2">
        <Button type="submit" loading={isLoading}>Guardar</Button>
      </div>
    </form>
  )
}

export default function StaffPage() {
  const queryClient = useQueryClient()
  const [modal, setModal] = useState(null)

  const { data: staffList = [], isLoading } = useQuery({
    queryKey: ['staff'],
    queryFn: apiStaff.list,
  })

  const createMutation = useMutation({
    mutationFn: apiStaff.create,
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['staff'] }); setModal(null) },
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, data }) => apiStaff.update(id, data),
    onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['staff'] }); setModal(null) },
  })

  const deleteMutation = useMutation({
    mutationFn: apiStaff.remove,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['staff'] }),
  })

  const handleSubmit = (data) => {
    const payload = { name: data.name, ...(data.email ? { email: data.email } : {}) }
    if (modal?.mode === 'create') createMutation.mutate(payload)
    else updateMutation.mutate({ id: modal.staff.id, data: payload })
  }

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Empleados</h2>
          <p className="text-sm text-gray-500">{staffList.length} empleados registrados</p>
        </div>
        <Button onClick={() => setModal({ mode: 'create' })}>+ Agregar empleado</Button>
      </div>

      {staffList.length === 0 ? (
        <div className="text-center py-12 text-gray-400">No hay empleados. Agrega el primero.</div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {staffList.map((member) => (
            <div key={member.id} className="flex items-center justify-between px-4 py-3">
              <div>
                <p className="font-medium text-gray-900">{member.name}</p>
                {member.email && <p className="text-sm text-gray-500">{member.email}</p>}
              </div>
              <div className="flex gap-2">
                <Button variant="secondary" size="sm" onClick={() => setModal({ mode: 'edit', staff: member })}>
                  Editar
                </Button>
                <Button
                  variant="danger"
                  size="sm"
                  loading={deleteMutation.isPending}
                  onClick={() => confirm(`¿Eliminar a "${member.name}"?`) && deleteMutation.mutate(member.id)}
                >
                  Eliminar
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}

      <Modal
        open={!!modal}
        onClose={() => setModal(null)}
        title={modal?.mode === 'create' ? 'Nuevo empleado' : 'Editar empleado'}
      >
        <StaffForm
          defaultValues={modal?.staff}
          onSubmit={handleSubmit}
          isLoading={createMutation.isPending || updateMutation.isPending}
        />
      </Modal>
    </div>
  )
}
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/schemas/staff.js frontend/src/api/staff.js frontend/src/pages/admin/StaffPage.jsx
git commit -m "feat: add staff CRUD page"
```

---

## Task 10: Availability Page (Horarios)

**Files:**
- Create: `frontend/src/api/availability.js`
- Modify: `frontend/src/pages/admin/AvailabilityPage.jsx`

- [ ] **Step 1: Crear `frontend/src/api/availability.js`**

```javascript
import client from './client'

export const apiAvailability = {
  listRules: (staffId) =>
    client.get(`/api/v1/admin/availability/rules?staff_id=${staffId}`).then((r) => r.data),

  createRule: (data) =>
    client.post('/api/v1/admin/availability/rules', data).then((r) => r.data),

  deleteRule: (ruleId) =>
    client.delete(`/api/v1/admin/availability/rules/${ruleId}`),
}
```

- [ ] **Step 2: Escribir `frontend/src/pages/admin/AvailabilityPage.jsx`**

```jsx
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { apiStaff } from '@/api/staff'
import { apiAvailability } from '@/api/availability'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'
import Modal from '@/components/ui/Modal'

const DAYS = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']

function RuleForm({ staffId, onSubmit, isLoading }) {
  const { register, handleSubmit, reset } = useForm({
    defaultValues: { day_of_week: 0, start_time: '09:00', end_time: '18:00' },
  })
  const submit = (data) => {
    onSubmit({ ...data, staff_id: staffId, day_of_week: Number(data.day_of_week) })
    reset()
  }
  return (
    <form onSubmit={handleSubmit(submit)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Día de la semana</label>
        <select
          {...register('day_of_week')}
          className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
        >
          {DAYS.map((day, i) => (
            <option key={i} value={i}>{day}</option>
          ))}
        </select>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Desde</label>
          <input type="time" {...register('start_time')}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600" />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Hasta</label>
          <input type="time" {...register('end_time')}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600" />
        </div>
      </div>
      <div className="flex justify-end">
        <Button type="submit" loading={isLoading}>Agregar regla</Button>
      </div>
    </form>
  )
}

function StaffRules({ member }) {
  const queryClient = useQueryClient()
  const [showModal, setShowModal] = useState(false)

  const { data: rules = [], isLoading } = useQuery({
    queryKey: ['availability-rules', member.id],
    queryFn: () => apiAvailability.listRules(member.id),
  })

  const createRule = useMutation({
    mutationFn: apiAvailability.createRule,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['availability-rules', member.id] })
      setShowModal(false)
    },
  })

  const deleteRule = useMutation({
    mutationFn: apiAvailability.deleteRule,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['availability-rules', member.id] }),
  })

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-medium text-gray-900">{member.name}</h3>
        <Button size="sm" onClick={() => setShowModal(true)}>+ Regla</Button>
      </div>

      {isLoading ? (
        <Spinner size="sm" />
      ) : rules.length === 0 ? (
        <p className="text-sm text-gray-400">Sin horarios configurados</p>
      ) : (
        <div className="space-y-2">
          {rules.map((rule) => (
            <div key={rule.id} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
              <span className="text-sm">
                <span className="font-medium">{DAYS[rule.day_of_week]}</span>
                {' — '}
                {rule.start_time.slice(0, 5)} a {rule.end_time.slice(0, 5)}
              </span>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => confirm('¿Eliminar esta regla?') && deleteRule.mutate(rule.id)}
              >
                ✕
              </Button>
            </div>
          ))}
        </div>
      )}

      <Modal open={showModal} onClose={() => setShowModal(false)} title={`Horario — ${member.name}`}>
        <RuleForm
          staffId={member.id}
          onSubmit={(data) => createRule.mutate(data)}
          isLoading={createRule.isPending}
        />
      </Modal>
    </div>
  )
}

export default function AvailabilityPage() {
  const { data: staffList = [], isLoading } = useQuery({
    queryKey: ['staff'],
    queryFn: () => import('@/api/staff').then((m) => m.apiStaff.list()),
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  if (staffList.length === 0) {
    return (
      <div className="text-center py-12 text-gray-400">
        Primero agrega empleados en la sección Empleados.
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">Horarios de disponibilidad</h2>
        <p className="text-sm text-gray-500">Configura cuándo trabaja cada empleado</p>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {staffList.map((member) => (
          <StaffRules key={member.id} member={member} />
        ))}
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/availability.js frontend/src/pages/admin/AvailabilityPage.jsx
git commit -m "feat: add availability page with weekly schedule rules per staff"
```

---

## Task 11: Bookings Page

**Files:**
- Create: `frontend/src/api/bookings.js`
- Modify: `frontend/src/pages/admin/BookingsPage.jsx`

- [ ] **Step 1: Crear `frontend/src/api/bookings.js`**

```javascript
import client from './client'

export const apiBookings = {
  list: (status) => {
    const params = status ? `?booking_status=${status}` : ''
    return client.get(`/api/v1/admin/bookings${params}`).then((r) => r.data)
  },

  updateStatus: (id, data) =>
    client.patch(`/api/v1/admin/bookings/${id}/status`, data).then((r) => r.data),
}
```

- [ ] **Step 2: Escribir `frontend/src/pages/admin/BookingsPage.jsx`**

```jsx
import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiBookings } from '@/api/bookings'
import Badge from '@/components/ui/Badge'
import Button from '@/components/ui/Button'
import Spinner from '@/components/ui/Spinner'

const STATUS_OPTIONS = [
  { value: '', label: 'Todas' },
  { value: 'confirmed', label: 'Confirmadas' },
  { value: 'cancelled', label: 'Canceladas' },
  { value: 'completed', label: 'Completadas' },
  { value: 'no_show', label: 'No asistió' },
]

const TRANSITION_STATUSES = ['confirmed', 'cancelled', 'no_show', 'completed']

function formatDate(isoStr) {
  const d = new Date(isoStr)
  return d.toLocaleString('es-CO', {
    day: '2-digit', month: 'short', year: 'numeric',
    hour: '2-digit', minute: '2-digit', hour12: true,
  })
}

export default function BookingsPage() {
  const queryClient = useQueryClient()
  const [statusFilter, setStatusFilter] = useState('')

  const { data: bookings = [], isLoading } = useQuery({
    queryKey: ['bookings', statusFilter],
    queryFn: () => apiBookings.list(statusFilter || null),
  })

  const updateStatus = useMutation({
    mutationFn: ({ id, status }) => apiBookings.updateStatus(id, { status }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['bookings'] }),
  })

  if (isLoading) return <Spinner size="lg" className="mt-12" />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Reservas</h2>
          <p className="text-sm text-gray-500">{bookings.length} reservas</p>
        </div>
        <div className="flex gap-2 flex-wrap">
          {STATUS_OPTIONS.map((opt) => (
            <button
              key={opt.value}
              onClick={() => setStatusFilter(opt.value)}
              className={`px-3 py-1.5 text-sm rounded-lg border transition-colors ${
                statusFilter === opt.value
                  ? 'bg-primary-600 text-white border-primary-600'
                  : 'bg-white text-gray-600 border-gray-300 hover:bg-gray-50'
              }`}
            >
              {opt.label}
            </button>
          ))}
        </div>
      </div>

      {bookings.length === 0 ? (
        <div className="text-center py-12 text-gray-400">No hay reservas con este filtro.</div>
      ) : (
        <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
          {bookings.map((booking) => (
            <div key={booking.id} className="px-4 py-4">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 flex-wrap">
                    <p className="font-medium text-gray-900">{booking.client_name}</p>
                    <Badge status={booking.status} />
                  </div>
                  <p className="text-sm text-gray-500 mt-0.5">{booking.client_email}</p>
                  <p className="text-sm text-gray-500">{formatDate(booking.starts_at)}</p>
                  {booking.notes && (
                    <p className="text-xs text-gray-400 mt-1 italic">"{booking.notes}"</p>
                  )}
                </div>
                <div className="flex gap-1 flex-wrap justify-end">
                  {TRANSITION_STATUSES.filter((s) => s !== booking.status).map((s) => (
                    <Button
                      key={s}
                      variant="secondary"
                      size="sm"
                      loading={updateStatus.isPending}
                      onClick={() => updateStatus.mutate({ id: booking.id, status: s })}
                    >
                      {s === 'confirmed' ? 'Confirmar' :
                       s === 'cancelled' ? 'Cancelar' :
                       s === 'no_show' ? 'No asistió' : 'Completar'}
                    </Button>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/api/bookings.js frontend/src/pages/admin/BookingsPage.jsx
git commit -m "feat: add bookings management page with status filter and transitions"
```

---

## Task 12: Página pública de reservas

**Files:**
- Create: `frontend/src/api/public.js`
- Create: `frontend/src/schemas/booking.js`
- Modify: `frontend/src/pages/public/BookingPage.jsx`
- Modify: `frontend/src/pages/public/ConfirmationPage.jsx`
- Test: `frontend/src/schemas/booking.test.js`

- [ ] **Step 1: Crear `frontend/src/schemas/booking.js`** y su test

```javascript
// frontend/src/schemas/booking.test.js
import { describe, it, expect } from 'vitest'
import { bookingFormSchema } from './booking'

describe('bookingFormSchema', () => {
  it('passes with valid data', () => {
    const result = bookingFormSchema.safeParse({
      client_name: 'Juan Pérez',
      client_email: 'juan@example.com',
      client_phone: '3001234567',
    })
    expect(result.success).toBe(true)
  })
  it('fails with empty name', () => {
    const result = bookingFormSchema.safeParse({ client_name: '', client_email: 'a@b.com' })
    expect(result.success).toBe(false)
  })
  it('fails with invalid email', () => {
    const result = bookingFormSchema.safeParse({ client_name: 'Juan', client_email: 'not-email' })
    expect(result.success).toBe(false)
  })
  it('passes without phone (optional)', () => {
    const result = bookingFormSchema.safeParse({ client_name: 'Juan', client_email: 'a@b.com' })
    expect(result.success).toBe(true)
  })
})
```

```javascript
// frontend/src/schemas/booking.js
import { z } from 'zod'

export const bookingFormSchema = z.object({
  client_name: z.string().min(1, 'Nombre requerido').max(200),
  client_email: z.string().email('Email inválido'),
  client_phone: z.string().max(20).optional().or(z.literal('')),
  notes: z.string().max(2000).optional(),
})
```

- [ ] **Step 2: Ejecutar test**

```powershell
npx vitest run src/schemas/booking.test.js
```

Esperado: 4 tests PASS.

- [ ] **Step 3: Crear `frontend/src/api/public.js`**

```javascript
import client from './client'

export const apiPublic = {
  getSlots: ({ slug, serviceId, targetDate, staffId }) => {
    const params = new URLSearchParams({
      service_id: serviceId,
      target_date: targetDate,
      ...(staffId ? { staff_id: staffId } : {}),
    })
    return client.get(`/api/v1/public/${slug}/slots?${params}`).then((r) => r.data)
  },

  createBooking: ({ slug, data }) =>
    client.post(`/api/v1/public/${slug}/bookings`, data).then((r) => r.data),
}
```

- [ ] **Step 4: Escribir `frontend/src/pages/public/BookingPage.jsx`**

```jsx
import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { apiPublic } from '@/api/public'
import { apiServices } from '@/api/services'
import { bookingFormSchema } from '@/schemas/booking'
import Button from '@/components/ui/Button'
import Input from '@/components/ui/Input'
import Spinner from '@/components/ui/Spinner'

// Utilidad: YYYY-MM-DD del input date en hora local
function toLocalDateString(date) {
  const d = date || new Date()
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

// Paso 1: Selección de servicio
function StepService({ slug, onSelect }) {
  // Reutilizamos el endpoint admin — funciona porque es solo lectura; en producción habría un endpoint público de servicios
  const { data: services = [], isLoading } = useQuery({
    queryKey: ['public-services', slug],
    queryFn: () => import('@/api/client').then(({ default: client }) =>
      // Usamos directamente el endpoint de servicios activos del tenant via slug
      // Nota: el backend no expone un endpoint público de servicios; usamos el mismo cliente sin token
      // Los servicios se listan usando una llamada sin auth que retornará 401 a menos que se exponga
      // Para el MVP, la página de booking asume que se pasa el service_id por URL query param
      // o el admin comparte la URL directamente. Por ahora listamos servicios tras el login del admin
      // y compartimos URLs con el service_id incluido.
      // Si se desea, este flujo puede cambiarse para que el cliente seleccione el servicio directamente.
      client.get('/api/v1/admin/services').then((r) => r.data).catch(() => [])
    ),
  })

  if (isLoading) return <Spinner size="lg" className="mt-8" />

  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Elige un servicio</h2>
      {services.length === 0 ? (
        <p className="text-gray-500">Este negocio no tiene servicios disponibles.</p>
      ) : (
        <div className="grid gap-3">
          {services.filter(s => s.is_active).map((service) => (
            <button
              key={service.id}
              onClick={() => onSelect(service)}
              className="text-left bg-white border border-gray-200 rounded-xl p-4 hover:border-primary-600 hover:shadow-sm transition-all"
            >
              <p className="font-medium text-gray-900">{service.name}</p>
              <p className="text-sm text-gray-500 mt-1">
                {service.duration_min} min · ${Number(service.price).toLocaleString('es-CO')} COP
              </p>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

// Paso 2: Selección de fecha y slots
function StepDateTime({ slug, service, onSelect, onBack }) {
  const today = toLocalDateString(new Date())
  const [date, setDate] = useState(today)

  const { data: slots = [], isLoading, error } = useQuery({
    queryKey: ['slots', slug, service.id, date],
    queryFn: () => apiPublic.getSlots({ slug, serviceId: service.id, targetDate: date }),
    enabled: !!date,
  })

  function formatSlot(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleTimeString('es-CO', { hour: '2-digit', minute: '2-digit', hour12: true })
  }

  // The starts_at to send to the backend should be in local time (naive)
  // isoStr from slots is already in local time (tenant timezone)
  function slotLocalTime(isoStr) {
    // Remove timezone offset to get naive local time
    const d = new Date(isoStr)
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}T${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}:00`
  }

  return (
    <div>
      <button onClick={onBack} className="text-sm text-primary-600 hover:underline mb-4 flex items-center gap-1">
        ← Cambiar servicio
      </button>
      <h2 className="text-xl font-semibold text-gray-900 mb-1">Elige fecha y hora</h2>
      <p className="text-sm text-gray-500 mb-4">{service.name} · {service.duration_min} min</p>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-1">Fecha</label>
        <input
          type="date"
          value={date}
          min={today}
          onChange={(e) => setDate(e.target.value)}
          className="border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
        />
      </div>

      {isLoading ? (
        <Spinner size="md" />
      ) : error ? (
        <p className="text-red-600 text-sm">Error al cargar horarios</p>
      ) : slots.length === 0 ? (
        <p className="text-gray-500 text-sm">No hay horarios disponibles para este día.</p>
      ) : (
        <div className="grid grid-cols-3 sm:grid-cols-4 gap-2">
          {slots.map((slot) => (
            <button
              key={slot.starts_at}
              onClick={() => onSelect({ slot, service, date, localStartsAt: slotLocalTime(slot.starts_at) })}
              className="bg-white border border-gray-200 rounded-lg py-2 text-sm font-medium text-gray-700 hover:border-primary-600 hover:text-primary-600 transition-colors"
            >
              {formatSlot(slot.starts_at)}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}

// Paso 3: Formulario de datos del cliente
function StepForm({ slug, selection, onBack, onSuccess }) {
  const { slot, service, localStartsAt } = selection

  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(bookingFormSchema),
  })

  const mutation = useMutation({
    mutationFn: (formData) =>
      apiPublic.createBooking({
        slug,
        data: {
          service_id: service.id,
          staff_id: slot.staff_id,
          starts_at: localStartsAt,
          ...formData,
        },
      }),
    onSuccess: (data) => onSuccess(data),
  })

  function formatSlot(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleString('es-CO', {
      weekday: 'long', day: 'numeric', month: 'long',
      hour: '2-digit', minute: '2-digit', hour12: true,
    })
  }

  return (
    <div>
      <button onClick={onBack} className="text-sm text-primary-600 hover:underline mb-4">
        ← Cambiar horario
      </button>
      <h2 className="text-xl font-semibold text-gray-900 mb-1">Tus datos</h2>
      <div className="bg-primary-50 border border-primary-100 rounded-lg px-4 py-3 mb-4 text-sm">
        <p className="font-medium text-primary-800">{service.name}</p>
        <p className="text-primary-600">{formatSlot(slot.starts_at)} · {slot.staff_name}</p>
      </div>

      <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
        <Input label="Nombre completo" error={errors.client_name?.message} {...register('client_name')} />
        <Input label="Email" type="email" error={errors.client_email?.message} {...register('client_email')} />
        <Input label="Teléfono (opcional)" type="tel" error={errors.client_phone?.message} {...register('client_phone')} />
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Notas (opcional)</label>
          <textarea
            {...register('notes')}
            rows={3}
            className="block w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-600"
            placeholder="Alguna indicación especial..."
          />
        </div>

        {mutation.isError && (
          <p className="text-sm text-red-600">
            {mutation.error?.response?.data?.detail || 'Error al reservar. Intenta de nuevo.'}
          </p>
        )}

        <Button type="submit" loading={mutation.isPending} className="w-full justify-center">
          Confirmar reserva
        </Button>
      </form>
    </div>
  )
}

export default function BookingPage() {
  const { slug } = useParams()
  const navigate = useNavigate()
  const [step, setStep] = useState('service') // 'service' | 'datetime' | 'form'
  const [service, setService] = useState(null)
  const [selection, setSelection] = useState(null)

  const handleServiceSelect = (svc) => { setService(svc); setStep('datetime') }
  const handleSlotSelect = (sel) => { setSelection(sel); setStep('form') }
  const handleSuccess = (booking) => navigate(`/b/${slug}/confirmation`, { state: { booking } })

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-lg mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <span className="text-3xl">📅</span>
          <h1 className="mt-2 text-2xl font-bold text-gray-900">Reserva tu cita</h1>
        </div>

        <div className="bg-white rounded-xl border border-gray-200 p-6">
          {step === 'service' && (
            <StepService slug={slug} onSelect={handleServiceSelect} />
          )}
          {step === 'datetime' && (
            <StepDateTime
              slug={slug}
              service={service}
              onSelect={handleSlotSelect}
              onBack={() => setStep('service')}
            />
          )}
          {step === 'form' && (
            <StepForm
              slug={slug}
              selection={selection}
              onBack={() => setStep('datetime')}
              onSuccess={handleSuccess}
            />
          )}
        </div>
      </div>
    </div>
  )
}
```

**NOTA IMPORTANTE sobre el Paso 1 (selección de servicio):** El backend actual no expone un endpoint público de servicios. Para el MVP, la URL de reserva normalmente incluye el `service_id` como query param (el admin comparte la URL), o la página de booking usa el endpoint admin (que requiere token). La implementación anterior muestra el flujo completo; en producción sería necesario agregar `GET /api/v1/public/{slug}/services` en el backend. La función `StepService` tiene un fallback a lista vacía si no hay token.

- [ ] **Step 5: Escribir `frontend/src/pages/public/ConfirmationPage.jsx`**

```jsx
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import Button from '@/components/ui/Button'

export default function ConfirmationPage() {
  const { state } = useLocation()
  const { slug } = useParams()
  const navigate = useNavigate()
  const booking = state?.booking

  if (!booking) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-500">No hay información de la reserva.</p>
          <Button className="mt-4" onClick={() => navigate(`/b/${slug}`)}>
            Volver a reservar
          </Button>
        </div>
      </div>
    )
  }

  function formatDate(isoStr) {
    const d = new Date(isoStr)
    return d.toLocaleString('es-CO', {
      weekday: 'long', day: 'numeric', month: 'long', year: 'numeric',
      hour: '2-digit', minute: '2-digit', hour12: true,
    })
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-xl border border-gray-200 max-w-md w-full p-8 text-center">
        <div className="text-5xl mb-4">✅</div>
        <h1 className="text-2xl font-bold text-gray-900">¡Reserva confirmada!</h1>
        <p className="text-gray-500 mt-2">
          Te enviamos un correo de confirmación a <strong>{booking.client_email}</strong>
        </p>

        <div className="bg-gray-50 rounded-xl p-4 mt-6 text-left space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Nombre</span>
            <span className="font-medium text-gray-900">{booking.client_name}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Fecha y hora</span>
            <span className="font-medium text-gray-900">{formatDate(booking.starts_at)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-500">Estado</span>
            <span className="font-medium text-green-600">Confirmada</span>
          </div>
        </div>

        <Button
          className="mt-6 w-full justify-center"
          onClick={() => navigate(`/b/${slug}`)}
        >
          Hacer otra reserva
        </Button>
      </div>
    </div>
  )
}
```

- [ ] **Step 6: Ejecutar todos los tests**

```powershell
npx vitest run
```

Esperado: 16 tests PASS (3 store + 6 auth + 3 service + 4 booking).

- [ ] **Step 7: Commit**

```bash
git add frontend/src/api/public.js frontend/src/schemas/booking.js frontend/src/schemas/booking.test.js frontend/src/pages/public/
git commit -m "feat: add public booking flow with service/datetime/form steps and confirmation"
```

---

## Task 13: Endpoint público de servicios en el backend + integración final

**Files:**
- Modify: `backend/app/api/v1/public/slots.py` — agregar `GET /public/{slug}/services`
- Modify: `backend/app/api/v1/router.py`
- Modify: `frontend/src/pages/public/BookingPage.jsx` — usar el nuevo endpoint

**Contexto:** La página pública de reservas necesita listar los servicios del negocio sin autenticación para que el cliente pueda seleccionarlo. El backend necesita un endpoint público para esto.

- [ ] **Step 1: Agregar `GET /public/{slug}/services` al backend**

Crear `backend/app/api/v1/public/services.py`:

```python
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db, set_rls_tenant
from app.core.dependencies import get_tenant_by_slug
from app.models.service import Service
from app.schemas.service import ServiceOut

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/{slug}/services", response_model=list[ServiceOut])
async def list_public_services(slug: str, db: AsyncSession = Depends(get_db)):
    tenant = await get_tenant_by_slug(slug, db)
    await set_rls_tenant(db, str(tenant.id))
    result = await db.execute(
        select(Service).where(
            Service.tenant_id == tenant.id,
            Service.is_active.is_(True),
            Service.deleted_at.is_(None),
        )
    )
    return result.scalars().all()
```

- [ ] **Step 2: Registrar el nuevo router en `backend/app/api/v1/router.py`**

Leer el router.py actual y agregar:

```python
from app.api.v1.public.services import router as public_services_router
...
api_router.include_router(public_services_router)
```

- [ ] **Step 3: Correr tests del backend para verificar que no se rompió nada**

```powershell
cd C:\proyectos\reservas\backend
python -m pytest tests/ -v --tb=short
```

Esperado: 33 tests PASS.

- [ ] **Step 4: Agregar `frontend/src/api/public.js` — nuevo método**

Leer el archivo y agregar:

```javascript
listServices: (slug) =>
  client.get(`/api/v1/public/${slug}/services`).then((r) => r.data),
```

- [ ] **Step 5: Actualizar `StepService` en `BookingPage.jsx`**

Cambiar el query del StepService para usar el endpoint público:

```jsx
function StepService({ slug, onSelect }) {
  const { data: services = [], isLoading } = useQuery({
    queryKey: ['public-services', slug],
    queryFn: () => apiPublic.listServices(slug),
  })

  if (isLoading) return <Spinner size="lg" className="mt-8" />

  return (
    <div>
      <h2 className="text-xl font-semibold text-gray-900 mb-4">Elige un servicio</h2>
      {services.length === 0 ? (
        <p className="text-gray-500">Este negocio no tiene servicios disponibles.</p>
      ) : (
        <div className="grid gap-3">
          {services.map((service) => (
            <button
              key={service.id}
              onClick={() => onSelect(service)}
              className="text-left bg-white border border-gray-200 rounded-xl p-4 hover:border-primary-600 hover:shadow-sm transition-all"
            >
              <p className="font-medium text-gray-900">{service.name}</p>
              <p className="text-sm text-gray-500 mt-1">
                {service.duration_min} min · ${Number(service.price).toLocaleString('es-CO')} COP
              </p>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
```

- [ ] **Step 6: Verificar flujo completo en browser**

```powershell
# Terminal 1: backend
cd C:\proyectos\reservas\backend
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2: frontend
cd C:\proyectos\reservas\frontend
npm run dev
```

Flujo de verificación:
1. `http://localhost:5173/register` → registrar negocio "Mi Barbería" slug "mi-barberia"
2. Agregar servicio "Corte de cabello" 30 min $15000
3. Agregar empleado "Pedro González"
4. Configurar horario: Lunes-Viernes 09:00-18:00
5. `http://localhost:5173/b/mi-barberia` → seleccionar servicio → elegir fecha lunes → ver slots → completar formulario → confirmación

- [ ] **Step 7: Ejecutar todos los tests del frontend**

```powershell
cd C:\proyectos\reservas\frontend
npx vitest run
```

Esperado: 16 tests PASS.

- [ ] **Step 8: Commit final**

```bash
cd C:\proyectos\reservas
git add backend/app/api/v1/public/services.py backend/app/api/v1/router.py
git add frontend/src/
git commit -m "feat: add public services endpoint and complete booking flow integration"
```

---

## Self-Review

### Spec Coverage
- [x] Panel admin con JWT ✓
- [x] Login + Register ✓
- [x] Dashboard con stats ✓
- [x] CRUD servicios ✓
- [x] CRUD staff ✓
- [x] Horarios de disponibilidad por staff ✓
- [x] Listado y gestión de reservas con filtro por status ✓
- [x] Página pública de reservas por slug ✓
- [x] Flujo de 3 pasos: servicio → fecha/hora → formulario ✓
- [x] Confirmación post-booking ✓
- [x] Tests de schemas y store ✓

### Gaps identificados y cubiertos
- Endpoint público de servicios: cubierto en Task 13
- La disponibilidad en la página de reservas reutiliza el endpoint `/public/{slug}/slots` existente ✓
- El token JWT no se envía en la página pública (el cliente axios no tiene token para las rutas públicas) ✓

### No Placeholders
- Todos los pasos tienen código completo ✓
- No hay "TBD" o "implement later" ✓

### Type Consistency
- `service.id` (UUID string en JSON) usado consistentemente ✓
- `slot.staff_id` (UUID string) pasado correctamente al crear booking ✓
- `starts_at` en formato `YYYY-MM-DDTHH:MM:SS` (naive local) enviado al backend ✓
- `booking_status` (no `status`) en la query de bookings para evitar colisión ✓
