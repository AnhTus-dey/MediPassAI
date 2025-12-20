import React from 'react'
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
  Link
} from 'react-router-dom'
import {
  Menu,
  X,
  Bell,
  User,
  LogOut,
  Home,
  Calendar,
  Users,
  Activity,
  FileText,
  TestTube,
  FolderOpen,
  CreditCard,
  Camera,
  LayoutDashboard,
  Stethoscope,
  View
} from 'lucide-react'

// Auth pages
import Login from './pages/Login'
import Register from './pages/Register'

// Common pages
import HomePage from './pages/Home'

// Patient pages
import Dashboard from './pages/Dashboard'
import PatientRegistration from './pages/PatientRegistration'
import SymptomChecker from './pages/SymptomChecker'
import Appointments from './pages/Appointments'
import Doctors from './pages/Doctors'
import Prescriptions from './pages/Prescriptions'
import LabTests from './pages/LabTests'
import MedicalRecords from './pages/MedicalRecords'
import Profile from './pages/Profile'
import Payments from './pages/Payments'
import Notifications from './pages/Notifications'

// Admin pages
import AdminDashboard from './pages/AdminDashboard'
import CameraMonitoring from './pages/CameraMonitoring'

// Doctor pages
import DoctorDashboard from './pages/DoctorDashboard'
import DoctorAppointments from './pages/DoctorAppointments'
import PatientDetails from './pages/PatientDetails'
import PatientList from './pages/PatientList'
// 404 Page
const NotFound = () => (
  <div className='min-h-screen flex items-center justify-center bg-gray-50'>
    <div className='text-center'>
      <h1 className='text-6xl font-bold text-gray-800 mb-4'>404</h1>
      <p className='text-xl text-gray-600 mb-8'>Page not found</p>
      <Link
        to='/'
        className='bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700'
      >
        Back to Home
      </Link>
    </div>
  </div>
)

function App () {
  const [isAuthenticated, setIsAuthenticated] = React.useState(false)
  const [userRole, setUserRole] = React.useState<string | null>(null)
  const [isLoading, setIsLoading] = React.useState(true)
  const [user, setUser] = React.useState<any>(null)
  const [unreadCount, setUnreadCount] = React.useState(0)
  const [mobileMenuOpen, setMobileMenuOpen] = React.useState(false)

  React.useEffect(() => {
    checkAuth()
    window.addEventListener('storage', checkAuth)
    return () => window.removeEventListener('storage', checkAuth)
  }, [])

  const checkAuth = async () => {
    setIsLoading(true)
    const token = localStorage.getItem('token')
    const role = localStorage.getItem('role')
    const userData = localStorage.getItem('user')

    setIsAuthenticated(!!token)
    setUserRole(role)

    if (userData) {
      setUser(JSON.parse(userData))
    }

    if (token && role === 'patient') {
      await fetchUnreadCount()
    }

    setIsLoading(false)
  }

  const fetchUnreadCount = async () => {
    try {
      const userData = JSON.parse(localStorage.getItem('user') || '{}')
      const token = localStorage.getItem('token')
      if (!userData.id || !token) return

      const res = await fetch(
        `http://localhost:8000/api/notifications/unread-count/patient/${userData.id}`,
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      )
      const data = await res.json()
      setUnreadCount(data.unread_count || 0)
    } catch (err) {
      console.error('Error fetching unread count:', err)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    localStorage.removeItem('role')
    localStorage.removeItem('isAuthenticated')
    setIsAuthenticated(false)
    setUserRole(null)
    setUser(null)
    setMobileMenuOpen(false)
    window.location.href = '/login'
  }

  // Protected Route Component
  const ProtectedRoute = ({
    children,
    allowedRoles
  }: {
    children: React.ReactNode
    allowedRoles?: string[]
  }) => {
    if (isLoading) {
      return (
        <div className='min-h-screen flex items-center justify-center bg-gray-50'>
          <div className='text-center'>
            <div className='animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto'></div>
            <p className='mt-4 text-gray-600'>Đang tải...</p>
          </div>
        </div>
      )
    }

    if (!isAuthenticated) {
      return <Navigate to='/login' replace />
    }

    if (allowedRoles && userRole && !allowedRoles.includes(userRole)) {
      return <Navigate to={`/${userRole}/dashboard`} replace />
    }

    return <>{children}</>
  }

  // Role-based Navigation
  const renderNavigation = () => {
    if (!isAuthenticated) return null

    const NavLink = ({ to, children, icon: Icon, badge }: any) => (
      <Link
        to={to}
        onClick={() => setMobileMenuOpen(false)}
        className='flex items-center gap-2 px-3 py-2 rounded-lg text-gray-700 hover:bg-gray-100 hover:text-blue-600 transition-all duration-200 relative group'
      >
        {Icon && <Icon className='w-4 h-4' />}
        <span>{children}</span>
        {badge > 0 && (
          <span className='absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center animate-pulse'>
            {badge}
          </span>
        )}
      </Link>
    )

    // Admin Navigation
    if (userRole === 'admin') {
      return (
        <nav className='bg-white shadow-md sticky top-0 z-50 backdrop-blur-sm bg-white/95'>
          <div className='container mx-auto px-4'>
            <div className='flex justify-between items-center py-3'>
              {/* Logo */}
              <Link
                to='/admin/dashboard'
                className='flex items-center gap-2 text-xl font-bold text-purple-600 hover:text-purple-700 transition-colors'
              >
                <div className='bg-purple-100 p-2 rounded-lg'>
                  <Stethoscope className='w-6 h-6' />
                </div>
                <span className='hidden sm:inline'>MediPass AI</span>
                <span className='text-sm font-normal text-gray-500'>Admin</span>
              </Link>

              {/* Desktop Navigation */}
              <div className='hidden lg:flex items-center space-x-1'>
                <NavLink to='/admin/dashboard' icon={LayoutDashboard}>
                  Dashboard
                </NavLink>
                <NavLink to='/camera-monitoring' icon={Camera}>
                  Camera
                </NavLink>
                <NavLink to='/doctors' icon={Users}>
                  Doctors
                </NavLink>
                <NavLink to='/appointments' icon={Calendar}>
                  Appointments
                </NavLink>
              </div>

              {/* Right Side */}
              <div className='flex items-center gap-3'>
                <Link
                  to='/profile'
                  className='hidden md:flex items-center gap-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-gray-100 transition-all'
                >
                  <User className='w-4 h-4' />
                  <span className='text-sm'>{user?.name || 'Profile'}</span>
                </Link>
                <button
                  onClick={handleLogout}
                  className='hidden md:flex items-center gap-2 bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-all shadow-sm hover:shadow-md'
                >
                  <LogOut className='w-4 h-4' />
                  <span className='text-sm'>Logout</span>
                </button>

                {/* Mobile Menu Button */}
                <button
                  onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                  className='lg:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors'
                >
                  {mobileMenuOpen ? (
                    <X className='w-6 h-6' />
                  ) : (
                    <Menu className='w-6 h-6' />
                  )}
                </button>
              </div>
            </div>

            {/* Mobile Menu */}
            {mobileMenuOpen && (
              <div className='lg:hidden py-4 border-t border-gray-200 animate-in slide-in-from-top duration-200'>
                <div className='flex flex-col space-y-1'>
                  <NavLink to='/admin/dashboard' icon={LayoutDashboard}>
                    Dashboard
                  </NavLink>
                  <NavLink to='/camera-monitoring' icon={Camera}>
                    Camera Monitoring
                  </NavLink>
                  <NavLink to='/doctors' icon={Users}>
                    Doctors
                  </NavLink>
                  <NavLink to='/appointments' icon={Calendar}>
                    Appointments
                  </NavLink>
                  <div className='border-t border-gray-200 my-2'></div>
                  <NavLink to='/profile' icon={User}>
                    Profile
                  </NavLink>
                  <button
                    onClick={handleLogout}
                    className='flex items-center gap-2 px-3 py-2 rounded-lg text-red-600 hover:bg-red-50 transition-all'
                  >
                    <LogOut className='w-4 h-4' />
                    <span>Logout</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </nav>
      )
    }

    // Doctor Navigation
    if (userRole === 'doctor') {
      return (
        <nav className='bg-white shadow-md sticky top-0 z-50 backdrop-blur-sm bg-white/95'>
          <div className='container mx-auto px-4'>
            <div className='flex justify-between items-center py-3'>
              <Link
                to='/doctor/dashboard'
                className='flex items-center gap-2 text-xl font-bold text-green-600 hover:text-green-700 transition-colors'
              >
                <div className='bg-green-100 p-2 rounded-lg'>
                  <Stethoscope className='w-6 h-6' />
                </div>
                <span className='hidden sm:inline'>MediPass AI</span>
                <span className='text-sm font-normal text-gray-500'>
                  Doctor
                </span>
              </Link>

              <div className='hidden lg:flex items-center space-x-1'>
                <NavLink to='/doctor/dashboard' icon={LayoutDashboard}>
                  Dashboard
                </NavLink>
                <NavLink to='/doctor/appointments' icon={Calendar}>
                  Appointments
                </NavLink>
                <NavLink to='/prescriptions' icon={FileText}>
                  Prescriptions
                </NavLink>
                <NavLink to='/lab-tests' icon={TestTube}>
                  Lab Tests
                </NavLink>
                <NavLink to='/patients' icon={View}>
                  Patients
                </NavLink>
              </div>

              <div className='flex items-center gap-3'>
                <Link
                  to='/profile'
                  className='hidden md:flex items-center gap-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-gray-100 transition-all'
                >
                  <User className='w-4 h-4' />
                  <span className='text-sm'>{user?.name || 'Profile'}</span>
                </Link>
                <button
                  onClick={handleLogout}
                  className='hidden md:flex items-center gap-2 bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-all shadow-sm hover:shadow-md'
                >
                  <LogOut className='w-4 h-4' />
                  <span className='text-sm'>Logout</span>
                </button>

                <button
                  onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                  className='lg:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors'
                >
                  {mobileMenuOpen ? (
                    <X className='w-6 h-6' />
                  ) : (
                    <Menu className='w-6 h-6' />
                  )}
                </button>
              </div>
            </div>

            {mobileMenuOpen && (
              <div className='lg:hidden py-4 border-t border-gray-200 animate-in slide-in-from-top duration-200'>
                <div className='flex flex-col space-y-1'>
                  <NavLink to='/doctor/dashboard' icon={LayoutDashboard}>
                    Dashboard
                  </NavLink>
                  <NavLink to='/appointments' icon={Calendar}>
                    Appointments
                  </NavLink>
                  <NavLink to='/prescriptions' icon={FileText}>
                    Prescriptions
                  </NavLink>
                  <NavLink to='/lab-tests' icon={TestTube}>
                    Lab Tests
                  </NavLink>
                  <div className='border-t border-gray-200 my-2'></div>
                  <NavLink to='/profile' icon={User}>
                    Profile
                  </NavLink>
                  <button
                    onClick={handleLogout}
                    className='flex items-center gap-2 px-3 py-2 rounded-lg text-red-600 hover:bg-red-50 transition-all'
                  >
                    <LogOut className='w-4 h-4' />
                    <span>Logout</span>
                  </button>
                </div>
              </div>
            )}
          </div>
        </nav>
      )
    }

    // Patient Navigation (default)
    return (
      <nav className='bg-white shadow-md sticky top-0 z-50 backdrop-blur-sm bg-white/95'>
        <div className='container mx-auto px-4'>
          <div className='flex justify-between items-center py-3'>
            <Link
              to='/'
              className='flex items-center gap-2 text-xl font-bold text-blue-600 hover:text-blue-700 transition-colors'
            >
              <div className='bg-blue-100 p-2 rounded-lg'>
                <Stethoscope className='w-6 h-6' />
              </div>
              <span className='hidden sm:inline'>MediPass AI</span>
            </Link>

            <div className='hidden lg:flex items-center space-x-1'>
              {/* <NavLink to="/patient/dashboard" icon={LayoutDashboard}>Dashboard</NavLink> */}
              <NavLink to='/register-patient' icon={User}>
                Đăng ký khám
              </NavLink>
              <NavLink to='/appointments' icon={Calendar}>
                Appointments
              </NavLink>
              <NavLink to='/doctors' icon={Users}>
                Doctors
              </NavLink>
              <NavLink to='/camera-monitoring' icon={Camera}>
                  Camera
                </NavLink>
              <NavLink to='/symptom-checker' icon={Activity}>
                Symptom Checker
              </NavLink>
              <NavLink to='/prescriptions' icon={FileText}>
                Prescriptions
              </NavLink>
              <NavLink to='/lab-tests' icon={TestTube}>
                Lab Tests
              </NavLink>
              {/* <NavLink to="/medical-records" icon={FolderOpen}>Records</NavLink> */}
              {/* <NavLink to="/payments" icon={CreditCard}>Payments</NavLink> */}
              <NavLink to='/notifications' icon={Bell} badge={unreadCount}>
                Notifications
              </NavLink>
            </div>

            <div className='flex items-center gap-3'>
              <Link
                to='/profile'
                className='hidden md:flex items-center gap-2 px-4 py-2 rounded-lg text-gray-700 hover:bg-gray-100 transition-all'
              >
                <User className='w-4 h-4' />
                <span className='text-sm'>{user?.name || 'Profile'}</span>
              </Link>
              <button
                onClick={handleLogout}
                className='hidden md:flex items-center gap-2 bg-red-600 text-white px-4 py-2 rounded-lg hover:bg-red-700 transition-all shadow-sm hover:shadow-md'
              >
                <LogOut className='w-4 h-4' />
                <span className='text-sm'>Logout</span>
              </button>

              <button
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
                className='lg:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors'
              >
                {mobileMenuOpen ? (
                  <X className='w-6 h-6' />
                ) : (
                  <Menu className='w-6 h-6' />
                )}
              </button>
            </div>
          </div>

          {mobileMenuOpen && (
            <div className='lg:hidden py-4 border-t border-gray-200 animate-in slide-in-from-top duration-200'>
              <div className='flex flex-col space-y-1'>
                <NavLink to='/patient/dashboard' icon={LayoutDashboard}>
                  Dashboard
                </NavLink>
                <NavLink to='/register-patient' icon={User}>
                  Đăng ký khám (eKYC)
                </NavLink>
                <NavLink to='/appointments' icon={Calendar}>
                  Appointments
                </NavLink>
                <NavLink to='/doctors' icon={Users}>
                  Doctors
                </NavLink>
                <NavLink to='/symptom-checker' icon={Activity}>
                  Symptom Checker
                </NavLink>
                <NavLink to='/prescriptions' icon={FileText}>
                  Prescriptions
                </NavLink>
                <NavLink to='/lab-tests' icon={TestTube}>
                  Lab Tests
                </NavLink>
                <NavLink to='/medical-records' icon={FolderOpen}>
                  Medical Records
                </NavLink>
                <NavLink to='/payments' icon={CreditCard}>
                  Payments
                </NavLink>
                <NavLink to='/notifications' icon={Bell} badge={unreadCount}>
                  Notifications
                </NavLink>
                <div className='border-t border-gray-200 my-2'></div>
                <NavLink to='/profile' icon={User}>
                  Profile
                </NavLink>
                <button
                  onClick={handleLogout}
                  className='flex items-center gap-2 px-3 py-2 rounded-lg text-red-600 hover:bg-red-50 transition-all'
                >
                  <LogOut className='w-4 h-4' />
                  <span>Logout</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </nav>
    )
  }

  return (
    <Router>
      <div className='min-h-screen bg-gray-50'>
        {renderNavigation()}

        <Routes>
          <Route path='/' element={<HomePage />} />
          <Route path='/login' element={<Login />} />
          <Route path='/register' element={<Register />} />

          <Route
            path='/register-patient'
            element={
              <ProtectedRoute allowedRoles={['patient', 'admin']}>
                <PatientRegistration />
              </ProtectedRoute>
            }
          />

          <Route
            path='/admin/dashboard'
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <AdminDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path='/camera-monitoring'
            element={
              <ProtectedRoute allowedRoles={['admin', 'patient']}>
                <CameraMonitoring />
              </ProtectedRoute>
            }
          />

          <Route
            path='/doctor/dashboard'
            element={
              <ProtectedRoute allowedRoles={['doctor']}>
                <DoctorDashboard />
              </ProtectedRoute>
            }
          />
          <Route path='/doctor/appointments' element={<DoctorAppointments />} />
          <Route path='/patients' element={<PatientList />} />
          <Route
            path='/patient/dashboard'
            element={
              <ProtectedRoute allowedRoles={['patient']}>
                <Dashboard />
              </ProtectedRoute>
            }
          />
<Route
  path="/doctor/patients/:patientId"
  element={
    <ProtectedRoute allowedRoles={['doctor']}>
      <PatientDetails />
    </ProtectedRoute>
  }
/>
          <Route
            path='/dashboard'
            element={
              <ProtectedRoute>
                {userRole === 'admin' && (
                  <Navigate to='/admin/dashboard' replace />
                )}
                {userRole === 'doctor' && (
                  <Navigate to='/doctor/dashboard' replace />
                )}
                {userRole === 'patient' && (
                  <Navigate to='/patient/dashboard' replace />
                )}
                {!userRole && <Navigate to='/login' replace />}
              </ProtectedRoute>
            }
          />

          <Route
            path='/appointments'
            element={
              <ProtectedRoute>
                <Appointments />
              </ProtectedRoute>
            }
          />
          <Route
            path='/doctors'
            element={
              <ProtectedRoute>
                <Doctors />
              </ProtectedRoute>
            }
          />
          <Route
            path='/symptom-checker'
            element={
              <ProtectedRoute allowedRoles={['patient']}>
                <SymptomChecker />
              </ProtectedRoute>
            }
          />
          <Route
            path='/prescriptions'
            element={
              <ProtectedRoute>
                <Prescriptions />
              </ProtectedRoute>
            }
          />
          <Route
            path='/lab-tests'
            element={
              <ProtectedRoute>
                <LabTests />
              </ProtectedRoute>
            }
          />
          <Route
            path='/medical-records'
            element={
              <ProtectedRoute allowedRoles={['patient', 'doctor']}>
                <MedicalRecords />
              </ProtectedRoute>
            }
          />
          <Route
            path='/profile'
            element={
              <ProtectedRoute>
                <Profile />
              </ProtectedRoute>
            }
          />
          <Route
            path='/payments'
            element={
              <ProtectedRoute allowedRoles={['patient']}>
                <Payments />
              </ProtectedRoute>
            }
          />
          <Route
            path='/notifications'
            element={
              <ProtectedRoute allowedRoles={['patient']}>
                <Notifications />
              </ProtectedRoute>
            }
          />

          <Route path='*' element={<NotFound />} />
        </Routes>
      </div>
    </Router>
  )
}

export default App
