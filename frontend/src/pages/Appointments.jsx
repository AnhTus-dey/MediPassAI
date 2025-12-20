import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Appointments = () => {
  const [appointments, setAppointments] = useState([]);
  const [doctors, setDoctors] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(false);
  const [fetchLoading, setFetchLoading] = useState(true);

  // LẤY THÔNG TIN NGƯỜI DÙNG ĐANG ĐĂNG NHẬP
  const storedUser = localStorage.getItem('user');
  const currentUser = storedUser ? JSON.parse(storedUser) : {};
  const patientId = currentUser?.id || ''; // Đây chính là patient_id
  const patientName = currentUser?.full_name || 'Bệnh nhân';

  const [formData, setFormData] = useState({
    patient_id: patientId,      // Tự động điền
    doctor_id: '',
    department: '',             // Bắt buộc theo backend
    appointment_date: '',
    appointment_time: '',
    reason: '',
    notes: ''
  });

  // Cập nhật patient_id nếu reload trang hoặc user thay đổi
  useEffect(() => {
    if (patientId && formData.patient_id !== patientId) {
      setFormData(prev => ({ ...prev, patient_id: patientId }));
    }
  }, [patientId, formData.patient_id]);

  useEffect(() => {
    fetchAppointments();
    fetchDoctors();
  }, []);

  const fetchAppointments = async () => {
    try {
      setFetchLoading(true);
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:8000/api/appointments', {
        headers: { Authorization: `Bearer ${token}` }
      });

      let appointmentList = [];
      if (Array.isArray(res.data)) {
        appointmentList = res.data;
      } else if (res.data?.appointments && Array.isArray(res.data.appointments)) {
        appointmentList = res.data.appointments;
      } else if (res.data?.data && Array.isArray(res.data.data)) {
        appointmentList = res.data.data;
      } else {
        console.warn('Unexpected appointments response format:', res.data);
        appointmentList = [];
      }

      setAppointments(appointmentList);
    } catch (err) {
      console.error('Error fetching appointments:', err);
      setAppointments([]);
      alert('Failed to load appointments');
    } finally {
      setFetchLoading(false);
    }
  };

  const fetchDoctors = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:8000/api/doctors', {
        headers: { Authorization: `Bearer ${token}` }
      });

      let doctorList = [];
      if (Array.isArray(res.data)) {
        doctorList = res.data;
      } else if (res.data?.doctors && Array.isArray(res.data.doctors)) {
        doctorList = res.data.doctors;
      } else if (res.data?.data && Array.isArray(res.data.data)) {
        doctorList = res.data.data;
      }

      setDoctors(doctorList);
    } catch (err) {
      console.error('Error fetching doctors:', err);
      setDoctors([]);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!patientId) {
      alert('Không tìm thấy thông tin bệnh nhân. Vui lòng đăng nhập lại.');
      return;
    }
    if (!formData.department) {
      alert('Vui lòng chọn khoa khám');
      return;
    }

    setLoading(true);

    try {
      const token = localStorage.getItem('token');
      await axios.post('http://localhost:8000/api/appointments', formData, {
        headers: { Authorization: `Bearer ${token}` }
      });

      alert('Đặt lịch khám thành công!');
      setShowForm(false);
      fetchAppointments();
      setFormData({
        patient_id: patientId,
        doctor_id: '',
        department: '',
        appointment_date: '',
        appointment_time: '',
        reason: '',
        notes: ''
      });
    } catch (err) {
      const message = err.response?.data?.detail || err.response?.data?.message || err.message;
      alert('Lỗi khi đặt lịch: ' + message);
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async (id) => {
    if (!window.confirm('Bạn có chắc muốn hủy lịch hẹn này?')) return;

    try {
      const token = localStorage.getItem('token');
      await axios.put(
        `http://localhost:8000/api/appointments/${id}`,
        { status: 'cancelled' },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      alert('Đã hủy lịch hẹn');
      fetchAppointments();
    } catch (err) {
      alert('Lỗi khi hủy lịch hẹn');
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

  if (fetchLoading) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-gray-600">Đang tải lịch hẹn...</p>
      </div>
    );
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Lịch hẹn khám bệnh</h1>
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition"
        >
          {showForm ? 'Hủy' : 'Đặt lịch mới'}
        </button>
      </div>

      {/* Booking Form */}
      {showForm && (
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-xl font-semibold mb-4">Đặt lịch khám mới</h2>

          {/* Thông tin bệnh nhân */}
          <div className="mb-6 p-4 bg-blue-50 rounded-lg">
            <p className="text-sm text-gray-600">Đặt lịch cho:</p>
            <p className="font-semibold text-blue-900">
              {patientName} (ID: {patientId || 'Chưa xác định'})
            </p>
          </div>

          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Doctor */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Bác sĩ</label>
              <select
                required
                value={formData.doctor_id}
                onChange={(e) => setFormData({ ...formData, doctor_id: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Chọn bác sĩ</option>
                {doctors.map((doc) => (
                  <option key={doc.id} value={doc.id}>
                    Dr. {doc.full_name} - {doc.specialization}
                  </option>
                ))}
              </select>
            </div>

            {/* Department - BẮT BUỘC */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Khoa khám</label>
              <select
                required
                value={formData.department}
                onChange={(e) => setFormData({ ...formData, department: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="">Chọn khoa</option>
                <option value="Internal Medicine">Nội khoa</option>
                <option value="Cardiology">Tim mạch</option>
                <option value="Pediatrics">Nhi khoa</option>
                <option value="Orthopedics">Chấn thương chỉnh hình</option>
                <option value="General Medicine">Nội tổng quát</option>
                {/* Thêm các khoa khác nếu cần */}
              </select>
            </div>

            {/* Date */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Ngày khám</label>
              <input
                type="date"
                required
                min={new Date().toISOString().split('T')[0]} // Không cho chọn ngày quá khứ
                value={formData.appointment_date}
                onChange={(e) => setFormData({ ...formData, appointment_date: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Time */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Giờ khám</label>
              <input
                type="time"
                required
                value={formData.appointment_time}
                onChange={(e) => setFormData({ ...formData, appointment_time: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Reason */}
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-2">Lý do khám</label>
              <input
                type="text"
                required
                value={formData.reason}
                onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Notes */}
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-2">Ghi chú (tùy chọn)</label>
              <textarea
                value={formData.notes}
                onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
                rows="3"
              />
            </div>

            {/* Submit */}
            <div className="md:col-span-2">
              <button
                type="submit"
                disabled={loading}
                className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Đang đặt lịch...' : 'Đặt lịch khám'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Appointments List */}
      <div className="space-y-4">
        {appointments.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
            Chưa có lịch hẹn nào
          </div>
        ) : (
          appointments.map((apt) => (
            <div key={apt.id} className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-3">
                    <h3 className="text-lg font-semibold text-gray-800">
                      Lịch hẹn #{apt.id}
                    </h3>
                    <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(apt.status)}`}>
                      {apt.status || 'unknown'}
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-600">Bác sĩ</p>
                      <p className="font-medium">Dr. {apt.doctor?.full_name || 'Chưa xác định'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Khoa</p>
                      <p className="font-medium">{apt.department || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Ngày & Giờ</p>
                      <p className="font-medium">
                        {apt.appointment_date
                          ? new Date(apt.appointment_date).toLocaleDateString('vi-VN')
                          : 'N/A'} tại {apt.appointment_time || 'N/A'}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Lý do</p>
                      <p className="font-medium">{apt.reason || 'Không ghi rõ'}</p>
                    </div>
                  </div>

                  {apt.notes && (
                    <div className="mt-4">
                      <p className="text-sm text-gray-600">Ghi chú</p>
                      <p className="text-gray-700 italic">{apt.notes}</p>
                    </div>
                  )}
                </div>

                {apt.status === 'scheduled' && (
                  <button
                    onClick={() => handleCancel(apt.id)}
                    className="ml-6 px-5 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition"
                  >
                    Hủy lịch
                  </button>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Appointments;