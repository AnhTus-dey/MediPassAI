import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Prescriptions = () => {
  const [prescriptions, setPrescriptions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPrescriptions();
  }, []);

  const fetchPrescriptions = async () => {
  try {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user'));

    if (!user?.id) {
      setPrescriptions([]);
      setLoading(false);
      return;
    }

    const res = await axios.get(`http://localhost:8000/api/prescriptions/patient/${user.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    });

    // ĐẢM BẢO prescriptions LUÔN LÀ MẢNG
    let prescriptionList = [];

    if (Array.isArray(res.data)) {
      prescriptionList = res.data;
    } else if (res.data && typeof res.data === 'object') {
      // Thử các key phổ biến mà backend hay bọc dữ liệu
      prescriptionList = res.data.prescriptions || 
                        res.data.data || 
                        res.data.results || 
                        res.data.items || 
                        [];
    }

    setPrescriptions(prescriptionList);
  } catch (err) {
    console.error('Error fetching prescriptions:', err);
    setPrescriptions([]); // Quan trọng: nếu lỗi thì vẫn là mảng rỗng
  } finally {
    setLoading(false);
  }
};

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">My Prescriptions</h1>
      
      {loading ? (
        <div className="text-center py-12">Loading...</div>
      ) : prescriptions.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          No prescriptions found
        </div>
      ) : (
        <div className="space-y-4">
          {prescriptions.map(rx => (
            <div key={rx.id} className="bg-white rounded-lg shadow-lg p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold">Prescription #{rx.id}</h3>
                  <p className="text-sm text-gray-600">
                    Date: {new Date(rx.created_at).toLocaleDateString()}
                  </p>
                  <p className="text-sm text-gray-600">
                    Doctor: Dr. {rx.doctor?.full_name}
                  </p>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs ${
                  rx.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {rx.status}
                </span>
              </div>

              <div className="border-t pt-4">
                <h4 className="font-medium mb-3">Medications:</h4>
                <div className="space-y-3">
                  {rx.items?.map((item, idx) => (
                    <div key={idx} className="bg-gray-50 p-4 rounded-lg">
                      <p className="font-medium">{item.medicine_name}</p>
                      <div className="grid grid-cols-3 gap-4 mt-2 text-sm text-gray-600">
                        <div>
                          <span className="font-medium">Dosage:</span> {item.dosage}
                        </div>
                        <div>
                          <span className="font-medium">Frequency:</span> {item.frequency}
                        </div>
                        <div>
                          <span className="font-medium">Duration:</span> {item.duration}
                        </div>
                      </div>
                      {item.instructions && (
                        <p className="mt-2 text-sm text-gray-700">
                          📝 {item.instructions}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {rx.notes && (
                <div className="mt-4 p-3 bg-yellow-50 border-l-4 border-yellow-400">
                  <p className="text-sm text-gray-700">
                    <strong>Doctor's Notes:</strong> {rx.notes}
                  </p>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default Prescriptions;
