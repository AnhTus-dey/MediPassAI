import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { Home as HomeIcon, UserPlus, Activity, LayoutDashboard } from 'lucide-react';

import Home from './pages/Home';
import PatientRegistration from './pages/PatientRegistration';
import SymptomChecker from './pages/SymptomChecker';
import Dashboard from './pages/Dashboard';

function App() {
  return (
    <Router>
      <div className="min-h-screen">
        {/* Navigation */}
        <nav className="bg-white shadow-lg sticky top-0 z-50">
          <div className="container mx-auto px-4">
            <div className="flex items-center justify-between h-16">
              <Link to="/" className="flex items-center gap-2 text-xl font-bold text-primary">
                <Activity className="w-8 h-8" />
                MediPass AI
              </Link>
              
              <div className="flex items-center gap-4">
                <Link 
                  to="/" 
                  className="flex items-center gap-2 px-4 py-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <HomeIcon className="w-5 h-5" />
                  <span className="hidden md:inline">Trang chủ</span>
                </Link>
                
                <Link 
                  to="/register" 
                  className="flex items-center gap-2 px-4 py-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <UserPlus className="w-5 h-5" />
                  <span className="hidden md:inline">Đăng ký</span>
                </Link>
                
                <Link 
                  to="/symptom-checker" 
                  className="flex items-center gap-2 px-4 py-2 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <Activity className="w-5 h-5" />
                  <span className="hidden md:inline">Chẩn đoán</span>
                </Link>
                
                <Link 
                  to="/dashboard" 
                  className="flex items-center gap-2 px-4 py-2 bg-primary text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  <LayoutDashboard className="w-5 h-5" />
                  <span className="hidden md:inline">Dashboard</span>
                </Link>
              </div>
            </div>
          </div>
        </nav>

        {/* Routes */}
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/register" element={<PatientRegistration />} />
          <Route path="/symptom-checker" element={<SymptomChecker />} />
          <Route path="/dashboard" element={<Dashboard />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
