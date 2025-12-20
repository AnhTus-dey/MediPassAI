import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

const DoctorDashboard = () => {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [doctorInfo, setDoctorInfo] = useState(null);
  const [stats, setStats] = useState({
    todayAppointments: 0,
    totalPatients: 0,
    completedToday: 0,
    pending: 0
  });

  const storedUser = localStorage.getItem('user');
  const currentUser = storedUser ? JSON.parse(storedUser) : {};
  const userId = currentUser?.id || '';

  useEffect(() => {
    if (currentUser?.role !== 'doctor') {
      alert('Bạn không có quyền truy cập trang này');
      window.location.href = '/';
      return;
    }

    if (!userId) {
      console.error('❌ No user_id found');
      alert('Không tìm thấy thông tin người dùng');
      return;
    }

    initializePage();
  }, []);

  const initializePage = async () => {
    try {
      setLoading(true);
      
      // Bước 1: Lấy doctor profile
      const doctorProfile = await fetchDoctorProfile();
      
      if (!doctorProfile) {
        alert('Không tìm thấy hồ sơ bác sĩ');
        return;
      }

      setDoctorInfo(doctorProfile);

      // Bước 2: Lấy appointments
      await fetchAppointments(doctorProfile.doctor_id || doctorProfile.id);
      
    } catch (err) {
      console.error('Error initializing page:', err);
      alert('Có lỗi khi tải dữ liệu');
    } finally {
      setLoading(false);
    }
  };

  const fetchDoctorProfile = async () => {
    try {
      const token = localStorage.getItem('token');
      
      console.log('🔍 Fetching doctor profile for user_id:', userId);
      
      const res = await axios.get(
        `http://localhost:8000/api/doctors/profile/${userId}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );

      if (res.data?.success && res.data?.doctor) {
        console.log('✅ Doctor profile found:', res.data.doctor);
        return res.data.doctor;
      }

      return null;
    } catch (err) {
      console.error('❌ Error fetching doctor profile:', err);
      return null;
    }
  };

  const fetchAppointments = async (doctorId) => {
    try {
      const token = localStorage.getItem('token');
      
      console.log('📋 Fetching appointments for doctor_id:', doctorId);
      
      const res = await axios.get(
        `http://localhost:8000/api/appointments/doctor/${doctorId}`,
        { headers: { Authorization: `Bearer ${token}` } }
      );
      
      let appointmentList = [];
      if (Array.isArray(res.data)) {
        appointmentList = res.data;
      } else if (res.data?.appointments) {
        appointmentList = res.data.appointments;
      }

      console.log('✅ Fetched appointments:', appointmentList.length);

      // Lọc appointments hôm nay
      const today = new Date().toISOString().split('T')[0];
      const todayAppts = appointmentList.filter(apt => 
        apt.appointment_date?.startsWith(today)
      );
      
      // Sắp xếp theo thời gian
      todayAppts.sort((a, b) => {
        const timeA = a.appointment_time || '00:00';
        const timeB = b.appointment_time || '00:00';
        return timeA.localeCompare(timeB);
      });

      setAppointments(todayAppts);
      
      // Tính stats
      setStats({
        todayAppointments: todayAppts.length,
        totalPatients: appointmentList.length,
        completedToday: todayAppts.filter(a => a.status === 'completed').length,
        pending: todayAppts.filter(a => a.status === 'scheduled' || a.status === 'confirmed').length
      });
    } catch (err) {
      console.error('❌ Error fetching appointments:', err);
      throw err;
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      scheduled: 'bg-blue-100 text-blue-800',
      confirmed: 'bg-green-100 text-green-800',
      completed: 'bg-gray-100 text-gray-800',
      cancelled: 'bg-red-100 text-red-800',
      no_show: 'bg-yellow-100 text-yellow-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const labels = {
      scheduled: 'Chờ xác nhận',
      confirmed: 'Đã xác nhận',
      completed: 'Hoàn thành',
      cancelled: 'Đã hủy',
      no_show: 'Không đến'
    };
    return labels[status] || status;
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-64 mx-auto mb-4"></div>
          <p className="text-gray-600">Đang tải dashboard...</p>
        </div>
      </div>
    );
  }

  if (!doctorInfo) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <p className="text-red-600 font-semibold mb-2">❌ Lỗi</p>
          <p className="text-gray-700">Không tìm thấy hồ sơ bác sĩ</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Doctor Dashboard</h1>
        <p className="text-gray-600">
          Xin chào, <span className="font-semibold">{doctorInfo.full_name}</span>
        </p>
        <p className="text-sm text-gray-500">
          {doctorInfo.specialization} | {doctorInfo.years_of_experience || 0} năm kinh nghiệm
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
        <div className="bg-blue-500 text-white rounded-lg shadow-lg p-6">
          <p className="text-blue-100 mb-1">Lịch hẹn hôm nay</p>
          <p className="text-3xl font-bold">{stats.todayAppointments}</p>
        </div>
        <div className="bg-green-500 text-white rounded-lg shadow-lg p-6">
          <p className="text-green-100 mb-1">Đã hoàn thành</p>
          <p className="text-3xl font-bold">{stats.completedToday}</p>
        </div>
        <div className="bg-orange-500 text-white rounded-lg shadow-lg p-6">
          <p className="text-orange-100 mb-1">Đang chờ</p>
          <p className="text-3xl font-bold">{stats.pending}</p>
        </div>
        <div className="bg-purple-500 text-white rounded-lg shadow-lg p-6">
          <p className="text-purple-100 mb-1">Tổng bệnh nhân</p>
          <p className="text-3xl font-bold">{stats.totalPatients}</p>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <Link
          to="/doctor/appointments"
          className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition text-center"
        >
          <div className="text-4xl mb-3">📋</div>
          <h3 className="text-lg font-semibold text-gray-800 mb-1">
            Quản lý lịch hẹn
          </h3>
          <p className="text-sm text-gray-600">
            Xem và cập nhật tất cả lịch hẹn
          </p>
        </Link>

        <Link
          to="/doctor/patients"
          className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition text-center"
        >
          <div className="text-4xl mb-3">👥</div>
          <h3 className="text-lg font-semibold text-gray-800 mb-1">
            Bệnh nhân của tôi
          </h3>
          <p className="text-sm text-gray-600">
            Xem hồ sơ và lịch sử khám bệnh
          </p>
        </Link>

        <Link
          to="/doctor/profile"
          className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition text-center"
        >
          <div className="text-4xl mb-3">⚙️</div>
          <h3 className="text-lg font-semibold text-gray-800 mb-1">
            Cài đặt hồ sơ
          </h3>
          <p className="text-sm text-gray-600">
            Cập nhật thông tin cá nhân
          </p>
        </Link>
      </div>

      {/* Today's Schedule */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-semibold">Lịch trình hôm nay</h2>
          <Link
            to="/doctor/appointments"
            className="text-blue-600 hover:text-blue-800 text-sm font-medium"
          >
            Xem tất cả →
          </Link>
        </div>

        {appointments.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl mb-4">📅</div>
            <p className="text-gray-500 text-lg font-medium mb-2">
              Không có lịch hẹn hôm nay
            </p>
            <p className="text-gray-400 text-sm">
              Bạn có thể nghỉ ngơi hoặc làm việc khác
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {appointments.map(apt => (
              <div
                key={apt.id}
                className="p-4 border rounded-lg hover:bg-gray-50 transition"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <p className="font-semibold text-gray-900">
                        {apt.patient?.full_name || `Bệnh nhân #${apt.patient_id}`}
                      </p>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(apt.status)}`}>
                        {getStatusLabel(apt.status)}
                      </span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 gap-2 text-sm">
                      <div>
                        <span className="text-gray-600">🕐 Giờ: </span>
                        <span className="font-medium text-blue-600">
                          {apt.appointment_time || 'N/A'}
                        </span>
                      </div>
                      <div>
                        <span className="text-gray-600">🏥 Khoa: </span>
                        <span className="font-medium">{apt.department || 'N/A'}</span>
                      </div>
                      {apt.patient?.phone_number && (
                        <div>
                          <span className="text-gray-600">📞 SĐT: </span>
                          <span className="font-medium">{apt.patient.phone_number}</span>
                        </div>
                      )}
                    </div>

                    {apt.reason && (
                      <p className="text-sm text-gray-600 mt-2">
                        <span className="font-medium">Lý do: </span>
                        {apt.reason}
                      </p>
                    )}
                  </div>

                  <Link
                    to={`/doctor/appointments`}
                    className="ml-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition text-sm whitespace-nowrap"
                  >
                    Chi tiết →
                  </Link>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Additional Info */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Performance */}
        <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-green-800 mb-3">
            📊 Hiệu suất làm việc
          </h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-700">Đánh giá trung bình:</span>
              <span className="font-bold text-green-700">
                ⭐ {doctorInfo.rating || 'N/A'}/5.0
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-700">Trạng thái:</span>
              <span className={`font-semibold ${
                doctorInfo.is_available ? 'text-green-600' : 'text-red-600'
              }`}>
                {doctorInfo.is_available ? '✓ Có sẵn' : '✕ Không có sẵn'}
              </span>
            </div>
          </div>
        </div>

        {/* Notifications */}
        <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold text-blue-800 mb-3">
            🔔 Thông báo
          </h3>
          <div className="space-y-2 text-sm">
            <p className="text-gray-700">
              • {stats.pending} lịch hẹn cần xử lý
            </p>
            <p className="text-gray-700">
              • {stats.todayAppointments} cuộc hẹn hôm nay
            </p>
            <p className="text-gray-700">
              • Hệ thống đang hoạt động bình thường
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DoctorDashboard;