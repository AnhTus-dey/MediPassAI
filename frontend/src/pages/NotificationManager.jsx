import React, { useState, useEffect } from 'react';
import axios from 'axios';

const NotificationManager = () => {
  const [patients, setPatients] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [showSendForm, setShowSendForm] = useState(false);
  const [selectedType, setSelectedType] = useState('custom');
  
  const [formData, setFormData] = useState({
    patient_id: '',
    channels: ['email'],
    notification_type: 'custom',
    title: '',
    message: '',
    priority: 'medium'
  });

  const [sendResult, setSendResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchPatients();
    fetchAppointments();
  }, []);

  const fetchPatients = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:8000/api/patients', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setPatients(res.data);
    } catch (err) {
      console.error('Error:', err);
    }
  };

  const fetchAppointments = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await axios.get('http://localhost:8000/api/appointments', {
        headers: { Authorization: `Bearer ${token}` }
      });
      setAppointments(res.data);
    } catch (err) {
      console.error('Error:', err);
    }
  };

  const handleChannelToggle = (channel) => {
    if (formData.channels.includes(channel)) {
      setFormData({
        ...formData,
        channels: formData.channels.filter(c => c !== channel)
      });
    } else {
      setFormData({
        ...formData,
        channels: [...formData.channels, channel]
      });
    }
  };

  const handleSendNotification = async (e) => {
    e.preventDefault();
    setLoading(true);
    setSendResult(null);

    try {
      const token = localStorage.getItem('token');
      
      // Prepare data based on type
      let data = {};
      
      if (selectedType === 'custom') {
        data = {
          patient_id: parseInt(formData.patient_id),
          channels: formData.channels,
          notification_type: 'custom',
          data: {
            title: formData.title,
            body: formData.message,
            priority: formData.priority
          }
        };
      }

      const res = await axios.post(
        'http://localhost:8000/api/notifications/send',
        data,
        { headers: { Authorization: `Bearer ${token}` }}
      );

      setSendResult({
        success: true,
        data: res.data
      });
      
      // Reset form
      setFormData({
        patient_id: '',
        channels: ['email'],
        notification_type: 'custom',
        title: '',
        message: '',
        priority: 'medium'
      });
      
      setShowSendForm(false);

    } catch (err) {
      setSendResult({
        success: false,
        error: err.response?.data?.detail || err.message
      });
    } finally {
      setLoading(false);
    }
  };

  const handleSendAppointmentReminder = async (appointmentId) => {
    if (!window.confirm('Send appointment reminder?')) return;

    try {
      const token = localStorage.getItem('token');
      await axios.post(
        `http://localhost:8000/api/notifications/send-appointment-reminder/${appointmentId}`,
        { channels: ['email', 'sms', 'zalo'] },
        { headers: { Authorization: `Bearer ${token}` }}
      );
      alert('Reminder sent successfully!');
    } catch (err) {
      alert('Error sending reminder: ' + err.message);
    }
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-2">Notification Manager</h1>
        <p className="text-gray-600">Send notifications via Email, SMS, Zalo, Push</p>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-6">
        <div className="bg-blue-500 text-white rounded-lg shadow-lg p-6">
          <div className="text-3xl mb-2">📧</div>
          <p className="text-sm opacity-80">Email</p>
          <p className="text-2xl font-bold">Active</p>
        </div>
        <div className="bg-green-500 text-white rounded-lg shadow-lg p-6">
          <div className="text-3xl mb-2">📱</div>
          <p className="text-sm opacity-80">SMS</p>
          <p className="text-2xl font-bold">Ready</p>
        </div>
        <div className="bg-purple-500 text-white rounded-lg shadow-lg p-6">
          <div className="text-3xl mb-2">💬</div>
          <p className="text-sm opacity-80">Zalo</p>
          <p className="text-2xl font-bold">Connected</p>
        </div>
        <div className="bg-orange-500 text-white rounded-lg shadow-lg p-6">
          <div className="text-3xl mb-2">🔔</div>
          <p className="text-sm opacity-80">Push</p>
          <p className="text-2xl font-bold">Enabled</p>
        </div>
      </div>

      {/* Send Result */}
      {sendResult && (
        <div className={`mb-6 p-4 rounded-lg ${
          sendResult.success 
            ? 'bg-green-50 border border-green-200' 
            : 'bg-red-50 border border-red-200'
        }`}>
          {sendResult.success ? (
            <div>
              <p className="font-semibold text-green-800 mb-2">✅ Notification Sent!</p>
              {sendResult.data.channels && (
                <div className="text-sm text-green-700">
                  <p>Channels:</p>
                  <ul className="list-disc list-inside">
                    {Object.entries(sendResult.data.channels).map(([channel, result]) => (
                      <li key={channel}>
                        {channel}: {result.success ? '✅ Success' : '❌ Failed'}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ) : (
            <p className="text-red-800">❌ Error: {sendResult.error}</p>
          )}
        </div>
      )}

      {/* Action Buttons */}
      <div className="flex gap-4 mb-6">
        <button
          onClick={() => setShowSendForm(!showSendForm)}
          className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 font-semibold"
        >
          {showSendForm ? 'Cancel' : 'Send Custom Notification'}
        </button>
      </div>

      {/* Send Form */}
      {showSendForm && (
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <h2 className="text-xl font-semibold mb-4">Send Notification</h2>
          
          <form onSubmit={handleSendNotification} className="space-y-4">
            {/* Patient Selection */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Select Patient *
              </label>
              <select
                value={formData.patient_id}
                onChange={(e) => setFormData({...formData, patient_id: e.target.value})}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                required
              >
                <option value="">Choose patient...</option>
                {patients.map(patient => (
                  <option key={patient.id} value={patient.id}>
                    {patient.full_name} - {patient.email}
                  </option>
                ))}
              </select>
            </div>

            {/* Channels */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Notification Channels *
              </label>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {['email', 'sms', 'zalo', 'push'].map(channel => (
                  <label
                    key={channel}
                    className={`flex items-center justify-center p-4 border-2 rounded-lg cursor-pointer transition ${
                      formData.channels.includes(channel)
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-blue-300'
                    }`}
                  >
                    <input
                      type="checkbox"
                      checked={formData.channels.includes(channel)}
                      onChange={() => handleChannelToggle(channel)}
                      className="hidden"
                    />
                    <div className="text-center">
                      <div className="text-2xl mb-1">
                        {channel === 'email' && '📧'}
                        {channel === 'sms' && '📱'}
                        {channel === 'zalo' && '💬'}
                        {channel === 'push' && '🔔'}
                      </div>
                      <span className="text-sm font-medium capitalize">{channel}</span>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Priority */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Priority
              </label>
              <select
                value={formData.priority}
                onChange={(e) => setFormData({...formData, priority: e.target.value})}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            {/* Title */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Title *
              </label>
              <input
                type="text"
                value={formData.title}
                onChange={(e) => setFormData({...formData, title: e.target.value})}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                placeholder="Notification title..."
                required
              />
            </div>

            {/* Message */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Message *
              </label>
              <textarea
                value={formData.message}
                onChange={(e) => setFormData({...formData, message: e.target.value})}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                rows="4"
                placeholder="Your message..."
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading || formData.channels.length === 0}
              className="w-full bg-blue-600 text-white py-3 rounded-lg font-semibold hover:bg-blue-700 disabled:bg-gray-400"
            >
              {loading ? 'Sending...' : 'Send Notification'}
            </button>
          </form>
        </div>
      )}

      {/* Upcoming Appointments - Quick Send */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-xl font-semibold mb-4">Upcoming Appointments - Send Reminders</h2>
        
        <div className="space-y-3">
          {appointments.filter(apt => apt.status === 'scheduled').slice(0, 10).map(apt => (
            <div key={apt.id} className="flex justify-between items-center p-4 border rounded-lg hover:bg-gray-50">
              <div className="flex-1">
                <p className="font-semibold">{apt.patient?.full_name}</p>
                <p className="text-sm text-gray-600">
                  Dr. {apt.doctor?.full_name} - {new Date(apt.appointment_date).toLocaleDateString()} {apt.appointment_time}
                </p>
              </div>
              <button
                onClick={() => handleSendAppointmentReminder(apt.id)}
                className="ml-4 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                Send Reminder
              </button>
            </div>
          ))}
          
          {appointments.filter(apt => apt.status === 'scheduled').length === 0 && (
            <p className="text-center text-gray-500 py-8">No upcoming appointments</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default NotificationManager;
