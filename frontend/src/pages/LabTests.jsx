import React, { useState, useEffect } from 'react';
import axios from 'axios';

const LabTests = () => {
  const [tests, setTests] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTests();
  }, []);

  const fetchTests = async () => {
  setLoading(true);
  try {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user'));

    const res = await axios.get(`http://localhost:8000/api/lab-tests/patient/${user.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    });

    // An toàn tuyệt đối: luôn chuyển thành mảng
    const data = Array.isArray(res.data)
      ? res.data
      : res.data?.tests || res.data?.data || res.data?.results || [];

    setTests(data);
  } catch (err) {
    console.error('Error:', err);
    setTests([]);
  } finally {
    setLoading(false);
  }
};

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      in_progress: 'bg-blue-100 text-blue-800',
      completed: 'bg-green-100 text-green-800',
      cancelled: 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100';
  };

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Lab Tests & Results</h1>
      
      {loading ? (
        <div className="text-center py-12">Loading...</div>
      ) : tests.length === 0 ? (
        <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          No lab tests found
        </div>
      ) : (
        <div className="space-y-4">
          {tests.map(test => (
            <div key={test.id} className="bg-white rounded-lg shadow-lg p-6">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold">{test.test_name}</h3>
                  <p className="text-sm text-gray-600">Test ID: #{test.id}</p>
                  <p className="text-sm text-gray-600">
                    Ordered: {new Date(test.test_date).toLocaleDateString()}
                  </p>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(test.status)}`}>
                  {test.status}
                </span>
              </div>

              {test.status === 'completed' && test.results && (
                <div className="border-t pt-4">
                  <h4 className="font-medium mb-3">Test Results:</h4>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    {test.results.map((result, idx) => (
                      <div key={idx} className="flex justify-between items-center py-2 border-b last:border-0">
                        <span className="font-medium">{result.test_parameter}</span>
                        <div className="text-right">
                          <span className={`font-semibold ${
                            result.result_status === 'normal' ? 'text-green-600' :
                            result.result_status === 'high' ? 'text-red-600' :
                            result.result_status === 'low' ? 'text-orange-600' :
                            'text-gray-600'
                          }`}>
                            {result.result_value} {result.unit}
                          </span>
                          <p className="text-xs text-gray-500">
                            Normal: {result.reference_range}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {test.notes && (
                <div className="mt-4 p-3 bg-blue-50 border-l-4 border-blue-400">
                  <p className="text-sm">
                    <strong>Notes:</strong> {test.notes}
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

export default LabTests;
