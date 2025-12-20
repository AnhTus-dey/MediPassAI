import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Notifications = () => {
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    fetchNotifications();
    fetchUnreadCount();
  }, []);

  const fetchNotifications = async () => {
  try {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user'));
    
    if (!user?.id) {
      setNotifications([]);
      return;
    }

    const res = await axios.get(`http://localhost:8000/api/notifications/patient/${user.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    });

    // An toàn nhất: luôn chuyển thành mảng
    let notificationList = [];
    if (Array.isArray(res.data)) {
      notificationList = res.data;
    } else if (res.data && typeof res.data === 'object') {
      // Nếu backend bọc trong object, thử các key phổ biến
      notificationList = res.data.notifications || res.data.data || res.data.results || [];
    }

    setNotifications(notificationList);
  } catch (err) {
    console.error('Error fetching notifications:', err);
    setNotifications([]); // Không để state bị undefined/null/object
  }
};

  const fetchUnreadCount = async () => {
    try {
      const token = localStorage.getItem('token');
      const user = JSON.parse(localStorage.getItem('user'));
      const res = await axios.get(`http://localhost:8000/api/notifications/unread-count/patient/${user.id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUnreadCount(res.data.unread_count);
    } catch (err) {
      console.error('Error:', err);
    }
  };

  const markAsRead = async (id) => {
    try {
      const token = localStorage.getItem('token');
      await axios.put(`http://localhost:8000/api/notifications/${id}/read`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      fetchNotifications();
      fetchUnreadCount();
    } catch (err) {
      console.error('Error:', err);
    }
  };

  const markAllAsRead = async () => {
    for (const notif of notifications.filter(n => !n.is_read)) {
      await markAsRead(notif.id);
    }
  };

  const getPriorityColor = (priority) => {
    const colors = {
      high: 'border-l-4 border-red-500 bg-red-50',
      medium: 'border-l-4 border-yellow-500 bg-yellow-50',
      low: 'border-l-4 border-blue-500 bg-blue-50'
    };
    return colors[priority] || '';
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-3xl font-bold">Notifications</h1>
          {unreadCount > 0 && (
            <p className="text-gray-600 mt-1">
              {unreadCount} unread notification{unreadCount > 1 ? 's' : ''}
            </p>
          )}
        </div>
        {unreadCount > 0 && (
          <button
            onClick={markAllAsRead}
            className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
          >
            Mark All as Read
          </button>
        )}
      </div>

      <div className="space-y-3">
        {notifications.length === 0 ? (
          <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
            No notifications
          </div>
        ) : (
          notifications.map(notif => (
            <div
              key={notif.id}
              className={`bg-white rounded-lg shadow p-6 ${getPriorityColor(notif.priority)} ${
                !notif.is_read ? 'ring-2 ring-blue-200' : ''
              }`}
            >
              <div className="flex justify-between items-start">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-lg font-semibold">{notif.type}</h3>
                    {!notif.is_read && (
                      <span className="px-2 py-1 bg-blue-600 text-white text-xs rounded-full">
                        New
                      </span>
                    )}
                    <span className={`px-2 py-1 rounded-full text-xs ${
                      notif.priority === 'high' ? 'bg-red-100 text-red-800' :
                      notif.priority === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {notif.priority}
                    </span>
                  </div>
                  
                  <p className="text-gray-700 mb-2">{notif.message}</p>
                  
                  <p className="text-sm text-gray-500">
                    {new Date(notif.created_at).toLocaleString()}
                  </p>
                </div>

                {!notif.is_read && (
                  <button
                    onClick={() => markAsRead(notif.id)}
                    className="ml-4 px-4 py-2 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200"
                  >
                    Mark as Read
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

export default Notifications;