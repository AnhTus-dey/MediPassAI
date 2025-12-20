import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

const AdminDashboard = () => {
  const [stats, setStats] = useState({
    totalPatients: 0,
    totalDoctors: 0,
    totalAppointments: 0,
    activeUsers: 0,
    revenue: 0,
    pendingPayments: 0
  });

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const token = localStorage.getItem('token');
      // Fetch all stats
      const [patients, doctors, appointments] = await Promise.all([
        axios.get('http://localhost:8000/api/patients', {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get('http://localhost:8000/api/doctors', {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get('http://localhost:8000/api/appointments', {
          headers: { Authorization: `Bearer ${token}` }
        })
      ]);

      setStats({
        totalPatients: patients.data.length,
        totalDoctors: doctors.data.length,
        totalAppointments: appointments.data.length,
        activeUsers: patients.data.length + doctors.data.length,
        revenue: 125000,
        pendingPayments: 15000
      });
    } catch (err) {
      console.error('Error:', err);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Admin Dashboard</h1>
        <p className="text-gray-600">System Overview & Management</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-lg shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-100 mb-1">Total Patients</p>
              <p className="text-3xl font-bold">{stats.totalPatients}</p>
            </div>
            <div className="text-5xl opacity-50">👥</div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-green-500 to-green-600 rounded-lg shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-100 mb-1">Total Doctors</p>
              <p className="text-3xl font-bold">{stats.totalDoctors}</p>
            </div>
            <div className="text-5xl opacity-50">👨‍⚕️</div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-purple-500 to-purple-600 rounded-lg shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-purple-100 mb-1">Appointments</p>
              <p className="text-3xl font-bold">{stats.totalAppointments}</p>
            </div>
            <div className="text-5xl opacity-50">📅</div>
          </div>
        </div>

        <div className="bg-gradient-to-br from-orange-500 to-orange-600 rounded-lg shadow-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-orange-100 mb-1">Revenue</p>
              <p className="text-3xl font-bold">${stats.revenue.toLocaleString()}</p>
            </div>
            <div className="text-5xl opacity-50">💰</div>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
          <div className="grid grid-cols-2 gap-4">
            <Link to="/admin/users" className="p-4 border-2 border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition text-center">
              <div className="text-3xl mb-2">👥</div>
              <p className="font-medium">Manage Users</p>
            </Link>
            <Link to="/admin/doctors" className="p-4 border-2 border-gray-200 rounded-lg hover:border-green-500 hover:bg-green-50 transition text-center">
              <div className="text-3xl mb-2">👨‍⚕️</div>
              <p className="font-medium">Manage Doctors</p>
            </Link>
            <Link to="/camera-monitoring" className="p-4 border-2 border-gray-200 rounded-lg hover:border-purple-500 hover:bg-purple-50 transition text-center">
              <div className="text-3xl mb-2">📹</div>
              <p className="font-medium">Camera System</p>
            </Link>
            <Link to="/admin/reports" className="p-4 border-2 border-gray-200 rounded-lg hover:border-orange-500 hover:bg-orange-50 transition text-center">
              <div className="text-3xl mb-2">📊</div>
              <p className="font-medium">View Reports</p>
            </Link>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold mb-4">System Status</h2>
          <div className="space-y-4">
            <div className="flex justify-between items-center p-3 bg-green-50 rounded-lg">
              <span className="font-medium">Server Status</span>
              <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">Online</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-green-50 rounded-lg">
              <span className="font-medium">Database</span>
              <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">Healthy</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-green-50 rounded-lg">
              <span className="font-medium">VNPT Services</span>
              <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm">Connected</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-yellow-50 rounded-lg">
              <span className="font-medium">Backup Status</span>
              <span className="px-3 py-1 bg-yellow-100 text-yellow-800 rounded-full text-sm">Pending</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
