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
