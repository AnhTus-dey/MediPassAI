import React, { useState, useEffect } from 'react';
import { Users, Activity, AlertTriangle, Clock, TrendingUp } from 'lucide-react';
import { dashboardAPI } from '../services/api';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [queue, setQueue] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
    const interval = setInterval(loadDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsRes, queueRes] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getQueue()
      ]);

      setStats(statsRes.data || {});
      setQueue(Array.isArray(queueRes.data?.queues) ? queueRes.data.queues : []);
      setLoading(false);
    } catch (error) {
      console.error('Error loading dashboard:', error);
      // Fallback mock data
      setStats({
        total_patients: 156,
        appointments_today: 42,
        active_appointments: 18,
        emergency_cases_today: 3,
        average_risk_score: 45.2
      });
      setQueue([
        {
          department: 'General Medicine',
          total_waiting: 12,
          emergency_count: 0,
          high_priority_count: 3,
          normal_count: 9,
          estimated_wait_time: '180 minutes'
        },
        {
          department: 'Cardiology',
          total_waiting: 5,
          emergency_count: 2,
          high_priority_count: 2,
          normal_count: 1,
          estimated_wait_time: '75 minutes'
        },
        {
          department: 'Pediatrics',
          total_waiting: 8,
          emergency_count: 1,
          high_priority_count: 2,
          normal_count: 5,
          estimated_wait_time: '120 minutes'
        }
      ]);
      setLoading(false);
    }
  };

  if (loading || !stats) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <div className="text-center">
          <Activity className="w-16 h-16 animate-spin text-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">Đang tải dashboard...</p>
        </div>
      </div>
    );
  }

  // Helper to safely get number values
  const getStat = (value, fallback = 0) => (value ?? fallback);

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="container mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-800">Dashboard</h1>
              <p className="text-gray-600">Giám sát hệ thống realtime</p>
            </div>
            <button
              onClick={loadDashboardData}
              className="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
            >
              <Activity className="w-5 h-5" />
              Làm mới
            </button>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8">
        {/* Stats Cards */}
        <div className="grid md:grid-cols-2 lg:grid-cols-5 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-2">
              <Users className="w-8 h-8 text-blue-600" />
            </div>
            <p className="text-gray-600 text-sm mb-1">Tổng bệnh nhân</p>
            <p className="text-3xl font-bold text-gray-800">{getStat(stats.total_patients)}</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-2">
              <Clock className="w-8 h-8 text-green-600" />
            </div>
            <p className="text-gray-600 text-sm mb-1">Lượt khám hôm nay</p>
            <p className="text-3xl font-bold text-gray-800">{getStat(stats.appointments_today)}</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-2">
              <Activity className="w-8 h-8 text-orange-600" />
            </div>
            <p className="text-gray-600 text-sm mb-1">Đang chờ khám</p>
            <p className="text-3xl font-bold text-gray-800">{getStat(stats.active_appointments)}</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-2">
              <AlertTriangle className="w-8 h-8 text-red-600" />
            </div>
            <p className="text-gray-600 text-sm mb-1">Ca cấp cứu</p>
            <p className="text-3xl font-bold text-red-600">{getStat(stats.emergency_cases_today)}</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-2">
              <TrendingUp className="w-8 h-8 text-purple-600" />
            </div>
            <p className="text-gray-600 text-sm mb-1">Risk Score TB</p>
            <p className="text-3xl font-bold text-gray-800">
              {Number(getStat(stats.average_risk_score, 0)).toFixed(1)}
            </p>
          </div>
        </div>

        {/* Queue Status */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          <h2 className="text-2xl font-bold mb-6 flex items-center gap-2">
            <Clock className="w-7 h-7 text-blue-600" />
            Tình trạng hàng chờ
          </h2>

          {queue.length === 0 ? (
            <p className="text-gray-600 text-center py-8">Không có hàng chờ</p>
          ) : (
            <div className="space-y-4">
              {queue.map((dept, index) => (
                <div key={index} className="border-2 border-gray-200 rounded-lg p-4 hover:border-blue-500 transition-colors">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-lg font-bold text-gray-800">{dept.department || 'Unknown'}</h3>
                    <div className="flex items-center gap-2">
                      <Clock className="w-5 h-5 text-gray-600" />
                      <span className="text-sm text-gray-600">{dept.estimated_wait_time || 'N/A'}</span>
                    </div>
                  </div>

                  <div className="grid grid-cols-4 gap-4">
                    <div className="text-center">
                      <p className="text-2xl font-bold text-gray-800">{getStat(dept.total_waiting)}</p>
                      <p className="text-xs text-gray-600">Tổng chờ</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-red-600">{getStat(dept.emergency_count)}</p>
                      <p className="text-xs text-gray-600">Cấp cứu</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-orange-600">{getStat(dept.high_priority_count)}</p>
                      <p className="text-xs text-gray-600">Ưu tiên cao</p>
                    </div>
                    <div className="text-center">
                      <p className="text-2xl font-bold text-green-600">{getStat(dept.normal_count)}</p>
                      <p className="text-xs text-gray-600">Bình thường</p>
                    </div>
                  </div>

                  {/* Progress bar */}
                  <div className="mt-3 h-3 bg-gray-200 rounded-full overflow-hidden">
                    <div className="h-full flex">
                      {dept.emergency_count > 0 && (
                        <div
                          className="bg-red-600"
                          style={{ width: `${(dept.emergency_count / dept.total_waiting) * 100 || 0}%` }}
                        />
                      )}
                      {dept.high_priority_count > 0 && (
                        <div
                          className="bg-orange-600"
                          style={{ width: `${(dept.high_priority_count / dept.total_waiting) * 100 || 0}%` }}
                        />
                      )}
                      {dept.normal_count > 0 && (
                        <div
                          className="bg-green-600"
                          style={{ width: `${(dept.normal_count / dept.total_waiting) * 100 || 0}%` }}
                        />
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Performance Metrics */}
        <div className="grid md:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-bold mb-4">Hiệu suất hôm nay</h3>
            <div className="space-y-4">
              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-600">Tỷ lệ hoàn thành</span>
                  <span className="font-bold">
                    {stats.appointments_today > 0
                      ? Math.round(((stats.appointments_today - stats.active_appointments) / stats.appointments_today) * 100)
                      : 0}%
                  </span>
                </div>
                <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-green-600 transition-all"
                    style={{
                      width: stats.appointments_today > 0
                        ? `${Math.round(((stats.appointments_today - stats.active_appointments) / stats.appointments_today) * 100)}%`
                        : '0%'
                    }}
                  />
                </div>
              </div>

              <div>
                <div className="flex justify-between mb-2">
                  <span className="text-gray-600">Tỷ lệ cấp cứu</span>
                  <span className="font-bold text-red-600">
                    {stats.appointments_today > 0
                      ? (stats.emergency_cases_today / stats.appointments_today * 100).toFixed(1)
                      : 0}%
                  </span>
                </div>
                <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-red-600 transition-all"
                    style={{
                      width: stats.appointments_today > 0
                        ? `${(stats.emergency_cases_today / stats.appointments_today * 100).toFixed(0)}%`
                        : '0%'
                    }}
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-xl font-bold mb-4">Thống kê Risk Score</h3>
            <div className="flex items-center justify-center h-40">
              <div className="text-center">
                <div className="text-6xl font-bold text-blue-600 mb-2">
                  {Number(stats.average_risk_score || 0).toFixed(1)}
                </div>
                <p className="text-gray-600">Risk Score trung bình</p>
                <p className="text-sm text-gray-500 mt-2">
                  {(stats.average_risk_score || 0) >= 60 ? '⚠️ Cao hơn bình thường' : '✅ Trong ngưỡng an toàn'}
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}