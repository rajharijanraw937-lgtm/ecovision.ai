import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardLayout from './components/dashboard/DashboardLayout'
import DashboardHome from './pages/DashboardHome'
import WasteDetection from './pages/WasteDetection'
import CameraDetection from './pages/CameraDetection'
import RecyclingGuide from './pages/RecyclingGuide'
import RecyclingCentres from './pages/RecyclingCentres'
import CentreDetail from './pages/CentreDetail'
import PredictionHistory from './pages/PredictionHistory'
import EnvironmentalImpact from './pages/EnvironmentalImpact'
import Analytics from './pages/Analytics'
import WasteEducation from './pages/WasteEducation'
import ProfilePage from './pages/ProfilePage'
import AdminLayout from './components/admin/AdminLayout'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminUsers from './pages/admin/AdminUsers'
import AdminCentres from './pages/admin/AdminCentres'
import AdminPredictions from './pages/admin/AdminPredictions'
import AdminLogs from './pages/admin/AdminLogs'
import Rewards from './pages/Rewards'
import Notifications from './pages/Notifications'
import Community from './pages/Community'
import RecyclingMistakes from './pages/RecyclingMistakes'
import PredictionDetail from './pages/PredictionDetail'
import AdminModeration from './pages/admin/AdminModeration'
import AdminCategories from './pages/admin/AdminCategories'
import AdminQuiz from './pages/admin/AdminQuiz'
import AdminFeedback from './pages/admin/AdminFeedback'
import AdminModel from './pages/admin/AdminModel'
import AdminBroadcast from './pages/admin/AdminBroadcast'
import AdminInbox from './pages/admin/AdminInbox'
import AdminSettings from './pages/admin/AdminSettings'
import { ForgotPassword } from './pages/ForgotPassword'
import MyRecycling from './pages/MyRecycling'
import SmartRecommendation from './pages/SmartRecommendation'
import AdminAnalytics from './pages/admin/AdminAnalytics'
import AdminHealth from './pages/admin/AdminHealth'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuth()
  if (isLoading) return <div className="flex items-center justify-center h-screen"><div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-green-700"></div></div>
  if (!user) return <Navigate to="/login" replace />
  if (user.role === 'admin') return <Navigate to="/admin/dashboard" replace />  // admins use the Admin Console only
  return <>{children}</>
}

/** Login/register pages: an existing session goes to its own dashboard (role decided by the server). */
function GuestOnly({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuth()
  if (isLoading) return null
  if (user) return <Navigate to={user.role === 'admin' ? '/admin/dashboard' : '/dashboard'} replace />
  return <>{children}</>
}

function AdminRoute({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuth()
  if (isLoading) return null
  if (!user) return <Navigate to="/login" replace />
  if (user.role !== 'admin') return <Navigate to="/dashboard" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/signin" element={<Navigate to="/login" replace />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/admin/login" element={<Navigate to="/login" replace />} />
        <Route path="/forgot-password" element={<GuestOnly><ForgotPassword /></GuestOnly>} />
        <Route path="/admin/forgot-password" element={<Navigate to="/forgot-password" replace />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<PrivateRoute><DashboardLayout /></PrivateRoute>}>
          <Route index element={<DashboardHome />} />
          <Route path="detect" element={<WasteDetection />} />
          <Route path="camera" element={<CameraDetection />} />
          <Route path="recycling" element={<RecyclingGuide />} />
          <Route path="centres" element={<RecyclingCentres />} />
          <Route path="centres/:id" element={<CentreDetail />} />
          <Route path="history" element={<PredictionHistory />} />
          <Route path="history/:id" element={<PredictionDetail />} />
          <Route path="rewards" element={<Rewards />} />
          <Route path="notifications" element={<Notifications />} />
          <Route path="community" element={<Community />} />
          <Route path="mistakes" element={<RecyclingMistakes />} />
          <Route path="environmental" element={<EnvironmentalImpact />} />
          <Route path="my-recycling" element={<MyRecycling />} />
          <Route path="smart-recommendation" element={<SmartRecommendation />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="education" element={<WasteEducation />} />
          <Route path="profile" element={<ProfilePage />} />
        </Route>
        <Route path="/admin" element={<AdminRoute><AdminLayout /></AdminRoute>}>
          <Route index element={<Navigate to="/admin/dashboard" replace />} />
          <Route path="dashboard" element={<AdminDashboard />} />
          <Route path="users" element={<AdminUsers />} />
          <Route path="centres" element={<AdminCentres />} />
          <Route path="predictions" element={<AdminPredictions />} />
          <Route path="logs" element={<AdminLogs />} />
          <Route path="moderation" element={<AdminModeration />} />
          <Route path="categories" element={<AdminCategories />} />
          <Route path="quiz" element={<AdminQuiz />} />
          <Route path="feedback" element={<AdminFeedback />} />
          <Route path="model" element={<AdminModel />} />
          <Route path="broadcast" element={<AdminBroadcast />} />
          <Route path="notifications" element={<AdminInbox />} />
          <Route path="settings" element={<AdminSettings />} />
          <Route path="analytics" element={<AdminAnalytics />} />
          <Route path="health" element={<AdminHealth />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </AuthProvider>
  )
}
