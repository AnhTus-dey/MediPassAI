import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Link } from 'react-router-dom';
import { Eye } from 'lucide-react';

const DoctorAppointments = () => {
  const [appointments, setAppointments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState('all');
  const [actionLoading, setActionLoading] = useState({});
  const [doctorInfo, setDoctorInfo] = useState(null);

  // Lấy user từ localStorage
  const storedUser = localStorage.getItem('user');
  const currentUser = storedUser ? JSON.parse(storedUser) : {};
  const userId = currentUser?.id || '';

  useEffect(() => {
    // Kiểm tra role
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
      
      // Bước 1: Lấy doctor_id từ backend
      const doctorProfile = await fetchDoctorProfile();
      
      if (!doctorProfile) {
        alert('Không tìm thấy hồ sơ bác sĩ. Vui lòng liên hệ quản trị viên.');
        return;
      }

      setDoctorInfo(doctorProfile);

      // Bước 2: Lấy danh sách appointments
      await fetchDoctorAppointments(doctorProfile.doctor_id || doctorProfile.id);
      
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

  const fetchDoctorAppointments = async (doctorId) => {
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

      // Sắp xếp: scheduled/confirmed trước, mới nhất trước
      appointmentList.sort((a, b) => {
        const statusPriority = {
          scheduled: 1,
          confirmed: 2,
          completed: 3,
          cancelled: 4,
          no_show: 5
        };
        const priorityDiff = (statusPriority[a.status] || 99) - (statusPriority[b.status] || 99);
        if (priorityDiff !== 0) return priorityDiff;
        
        return new Date(b.created_at || 0) - new Date(a.created_at || 0);
      });

      setAppointments(appointmentList);
    } catch (err) {
      console.error('❌ Error fetching appointments:', err);
      throw err;
    }
  };

  const updateAppointmentStatus = async (appointmentId, newStatus) => {
    if (!window.confirm(`Bạn có chắc muốn ${getStatusActionText(newStatus)}?`)) {
      return;
    }

    setActionLoading(prev => ({ ...prev, [appointmentId]: true }));

    try {
      const token = localStorage.getItem('token');
      await axios.put(
        `http://localhost:8000/api/appointments/${appointmentId}`,
        { status: newStatus },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      alert(`Đã ${getStatusActionText(newStatus)} thành công!`);
      
      // Refresh lại appointments
      if (doctorInfo) {
        await fetchDoctorAppointments(doctorInfo.doctor_id || doctorInfo.id);
      }
    } catch (err) {
      const message = err.response?.data?.detail || 'Có lỗi xảy ra';
      alert(`Lỗi: ${message}`);
    } finally {
      setActionLoading(prev => ({ ...prev, [appointmentId]: false }));
    }
  };

  const getStatusActionText = (status) => {
    const texts = {
      confirmed: 'xác nhận lịch hẹn',
      completed: 'đánh dấu hoàn thành',
      cancelled: 'hủy lịch hẹn',
      no_show: 'đánh dấu không đến'
    };
    return texts[status] || 'cập nhật';
  };

  const getStatusColor = (status) => {
    const colors = {
      scheduled: 'bg-blue-100 text-blue-800 border-blue-300',
      confirmed: 'bg-green-100 text-green-800 border-green-300',
      completed: 'bg-gray-100 text-gray-800 border-gray-300',
      cancelled: 'bg-red-100 text-red-800 border-red-300',
      no_show: 'bg-yellow-100 text-yellow-800 border-yellow-300'
    };
    return colors[status] || 'bg-gray-100 text-gray-800 border-gray-300';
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

  const getPriorityColor = (priority) => {
    const colors = {
      emergency: 'text-red-600 font-bold',
      high: 'text-orange-600 font-semibold',
      normal: 'text-gray-600'
    };
    return colors[priority] || 'text-gray-600';
  };

  const getPriorityLabel = (priority) => {
    const labels = {
      emergency: '🚨 Khẩn cấp',
      high: '⚠️ Ưu tiên',
      normal: 'Bình thường'
    };
    return labels[priority] || priority;
  };

  // Lọc appointments theo status
  const filteredAppointments = appointments.filter(apt => {
    if (filterStatus === 'all') return true;
    if (filterStatus === 'active') {
      return apt.status === 'scheduled' || apt.status === 'confirmed';
    }
    return apt.status === filterStatus;
  });

  // Thống kê
  const stats = {
    total: appointments.length,
    scheduled: appointments.filter(a => a.status === 'scheduled').length,
    confirmed: appointments.filter(a => a.status === 'confirmed').length,
    completed: appointments.filter(a => a.status === 'completed').length,
    cancelled: appointments.filter(a => a.status === 'cancelled').length
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-64 mx-auto mb-4"></div>
          <p className="text-gray-600">Đang tải dữ liệu...</p>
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
          <p className="text-sm text-gray-600 mt-2">Vui lòng liên hệ quản trị viên</p>
        </div>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">
          Lịch hẹn của bác sĩ
        </h1>
        <p className="text-gray-600">
          Xin chào, <span className="font-semibold">{doctorInfo.full_name}</span>
        </p>
        <p className="text-sm text-gray-500">
          ID: {doctorInfo.doctor_id || doctorInfo.id} | {doctorInfo.specialization}
        </p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
        <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
          <p className="text-sm text-blue-600 mb-1">Tổng số</p>
          <p className="text-2xl font-bold text-blue-900">{stats.total}</p>
        </div>
        <div className="bg-yellow-50 rounded-lg p-4 border border-yellow-200">
          <p className="text-sm text-yellow-600 mb-1">Chờ xác nhận</p>
          <p className="text-2xl font-bold text-yellow-900">{stats.scheduled}</p>
        </div>
        <div className="bg-green-50 rounded-lg p-4 border border-green-200">
          <p className="text-sm text-green-600 mb-1">Đã xác nhận</p>
          <p className="text-2xl font-bold text-green-900">{stats.confirmed}</p>
        </div>
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <p className="text-sm text-gray-600 mb-1">Hoàn thành</p>
          <p className="text-2xl font-bold text-gray-900">{stats.completed}</p>
        </div>
        <div className="bg-red-50 rounded-lg p-4 border border-red-200">
          <p className="text-sm text-red-600 mb-1">Đã hủy</p>
          <p className="text-2xl font-bold text-red-900">{stats.cancelled}</p>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="bg-white rounded-lg shadow-md p-4 mb-6">
        <div className="flex flex-wrap gap-2">
          {[
            { key: 'all', label: 'Tất cả', count: stats.total },
            { key: 'active', label: 'Đang hoạt động', count: stats.scheduled + stats.confirmed },
            { key: 'scheduled', label: 'Chờ xác nhận', count: stats.scheduled },
            { key: 'confirmed', label: 'Đã xác nhận', count: stats.confirmed },
            { key: 'completed', label: 'Hoàn thành', count: stats.completed }
          ].map(filter => (
            <button
              key={filter.key}
              onClick={() => setFilterStatus(filter.key)}
              className={`px-4 py-2 rounded-lg font-medium transition ${
                filterStatus === filter.key
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {filter.label} ({filter.count})
            </button>
          ))}
        </div>
      </div>

      {/* Appointments List */}
      <div className="space-y-4">
        {filteredAppointments.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
            {filterStatus === 'all' 
              ? 'Chưa có lịch hẹn nào'
              : `Không có lịch hẹn ${getStatusLabel(filterStatus).toLowerCase()}`
            }
          </div>
        ) : (
          filteredAppointments.map((apt) => (
            <div
              key={apt.id}
              className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition"
            >
              <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-4">
                {/* Left: Info */}
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-3">
                    <h3 className="text-xl font-semibold text-gray-800">
                      Lịch hẹn #{apt.id}
                    </h3>
                    <span className={`px-3 py-1 rounded-full text-xs font-medium border ${getStatusColor(apt.status)}`}>
                      {getStatusLabel(apt.status)}
                    </span>
                    <span className={`text-sm ${getPriorityColor(apt.priority)}`}>
                      {getPriorityLabel(apt.priority)}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                    <div>
                      <p className="text-sm text-gray-600">Bệnh nhân</p>
                      <p className="font-semibold text-gray-900">
                        {apt.patient?.full_name || `ID: ${apt.patient_id}`}
                      </p>
                      {apt.patient?.phone_number && (
                        <p className="text-sm text-gray-600">
                          📞 {apt.patient.phone_number}
                        </p>
                      )}
                      <Link
  to={`/doctor/patients/${apt.patient_id}`}
  className="text-blue-600 hover:text-blue-700 font-medium inline-flex items-center gap-1"
>
  Xem chi tiết <Eye className="w-4 h-4" />
</Link>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600">Ngày & Giờ</p>
                      <p className="font-semibold text-gray-900">
                        📅 {apt.appointment_date
                          ? new Date(apt.appointment_date).toLocaleDateString('vi-VN')
                          : 'N/A'}
                      </p>
                      <p className="text-sm text-gray-600">
                        🕐 {apt.appointment_time || 'N/A'}
                      </p>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600">Khoa khám</p>
                      <p className="font-medium text-gray-900">
                        {apt.department || 'N/A'}
                      </p>
                    </div>

                    <div>
                      <p className="text-sm text-gray-600">Lý do khám</p>
                      <p className="font-medium text-gray-900">
                        {apt.reason || 'Không ghi rõ'}
                      </p>
                    </div>
                  </div>

                  {apt.notes && (
                    <div className="bg-gray-50 rounded-lg p-3">
                      <p className="text-sm text-gray-600 mb-1">Ghi chú từ bệnh nhân:</p>
                      <p className="text-gray-700 italic">{apt.notes}</p>
                    </div>
                  )}

                  <div className="mt-3 text-xs text-gray-500">
                    Đặt lúc: {apt.created_at 
                      ? new Date(apt.created_at).toLocaleString('vi-VN')
                      : 'N/A'
                    }
                  </div>
                </div>

                {/* Right: Actions */}
                <div className="flex flex-col gap-2 min-w-[160px]">
                  {apt.status === 'scheduled' && (
                    <>
                      <button
                        onClick={() => updateAppointmentStatus(apt.id, 'confirmed')}
                        disabled={actionLoading[apt.id]}
                        className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
                      >
                        {actionLoading[apt.id] ? '...' : '✓ Xác nhận'}
                      </button>
                      <button
                        onClick={() => updateAppointmentStatus(apt.id, 'cancelled')}
                        disabled={actionLoading[apt.id]}
                        className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 disabled:opacity-50 disabled:cursor-not-allowed transition"
                      >
                        {actionLoading[apt.id] ? '...' : '✕ Hủy lịch'}
                      </button>
                    </>
                  )}

                  {apt.status === 'confirmed' && (
                    <>
                      <button
                        onClick={() => updateAppointmentStatus(apt.id, 'completed')}
                        disabled={actionLoading[apt.id]}
                        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition"
                      >
                        {actionLoading[apt.id] ? '...' : '✓ Hoàn thành'}
                      </button>
                      <button
                        onClick={() => updateAppointmentStatus(apt.id, 'no_show')}
                        disabled={actionLoading[apt.id]}
                        className="px-4 py-2 bg-yellow-100 text-yellow-700 rounded-lg hover:bg-yellow-200 disabled:opacity-50 disabled:cursor-not-allowed transition"
                      >
                        {actionLoading[apt.id] ? '...' : '⚠ Không đến'}
                      </button>
                      <button
                        onClick={() => updateAppointmentStatus(apt.id, 'cancelled')}
                        disabled={actionLoading[apt.id]}
                        className="px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 disabled:opacity-50 disabled:cursor-not-allowed transition"
                      >
                        {actionLoading[apt.id] ? '...' : '✕ Hủy'}
                      </button>
                    </>
                  )}

                  {(apt.status === 'completed' || apt.status === 'cancelled' || apt.status === 'no_show') && (
                    <div className="text-center py-2 text-gray-500 text-sm">
                      Đã kết thúc
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default DoctorAppointments;