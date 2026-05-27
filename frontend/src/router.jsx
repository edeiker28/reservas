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
