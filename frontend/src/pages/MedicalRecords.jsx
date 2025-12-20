import React, { useState, useEffect } from 'react';
import axios from 'axios';

const MedicalRecords = () => {
  const [records, setRecords] = useState({
    diagnoses: [],
    prescriptions: [],
    labTests: [],
    imaging: []
  });
  const [activeTab, setActiveTab] = useState('all');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchRecords();
  }, []);

  const fetchRecords = async () => {
    try {
      setLoading(true);
      setError(null);

      const token = localStorage.getItem('token');
      const user = JSON.parse(localStorage.getItem('user'));

      if (!user?.id) {
        setError('User not found. Please log in again.');
        setLoading(false);
        return;
      }

      const [diagnosesRes, prescriptionsRes, labTestsRes, imagingRes] = await Promise.all([
        axios.get(`http://localhost:8000/api/diagnosis/patient/${user.id}`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`http://localhost:8000/api/prescriptions/patient/${user.id}`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`http://localhost:8000/api/lab-tests/patient/${user.id}`, {
          headers: { Authorization: `Bearer ${token}` }
        }),
        axios.get(`http://localhost:8000/api/imaging/patient/${user.id}`, {
          headers: { Authorization: `Bearer ${token}` }
        })
      ]);

      // Helper to safely extract array
      const extractArray = (response) => {
        const data = response.data;
        if (Array.isArray(data)) return data;
        if (data?.data && Array.isArray(data.data)) return data.data;
        if (data?.diagnoses && Array.isArray(data.diagnoses)) return data.diagnoses;
        if (data?.prescriptions && Array.isArray(data.prescriptions)) return data.prescriptions;
        if (data?.lab_tests && Array.isArray(data.lab_tests)) return data.lab_tests;
        if (data?.results && Array.isArray(data.results)) return data.results;
        console.warn('Unexpected data format:', data);
        return [];
      };

      setRecords({
        diagnoses: extractArray(diagnosesRes),
        prescriptions: extractArray(prescriptionsRes),
        labTests: extractArray(labTestsRes),
        imaging: extractArray(imagingRes)
      });
    } catch (err) {
      console.error('Error fetching medical records:', err);
      setError('Failed to load medical records. Please try again later.');
      setRecords({
        diagnoses: [],
        prescriptions: [],
        labTests: [],
        imaging: []
      });
    } finally {
      setLoading(false);
    }
  };

  const getTabLabel = (tab) => {
    return tab.charAt(0).toUpperCase() + tab.slice(1).replace(/([A-Z])/g, ' $1').trim();
  };

  if (loading) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-gray-600 text-lg">Loading medical records...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container mx-auto px-4 py-8 text-center">
        <p className="text-red-600 text-lg">{error}</p>
        <button
          onClick={fetchRecords}
          className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Retry
        </button>
      </div>
    );
  }

  const hasAnyRecords =
    records.diagnoses.length > 0 ||
    records.prescriptions.length > 0 ||
    records.labTests.length > 0 ||
    records.imaging.length > 0;

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6 text-gray-800">Medical Records</h1>

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow mb-6 overflow-hidden">
        <div className="flex border-b flex-wrap">
          {['all', 'diagnoses', 'prescriptions', 'labTests', 'imaging'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-4 font-medium transition-colors ${
                activeTab === tab
                  ? 'border-b-4 border-blue-600 text-blue-600 bg-blue-50'
                  : 'text-gray-600 hover:text-blue-600 hover:bg-gray-50'
              }`}
            >
              {getTabLabel(tab)}
            </button>
          ))}
        </div>
      </div>

      {/* Content */}
      <div className="space-y-6">
        {/* Diagnoses */}
        {(activeTab === 'all' || activeTab === 'diagnoses') && records.diagnoses.length > 0 && (
          <>
            {records.diagnoses.map((item) => (
              <div key={`d-${item.id}`} className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
                <div className="flex items-center mb-3">
                  <span className="bg-purple-100 text-purple-800 px-4 py-1 rounded-full text-sm font-medium mr-4">
                    Diagnosis
                  </span>
                  <span className="text-sm text-gray-600">
                    {item.created_at ? new Date(item.created_at).toLocaleDateString() : 'Date unknown'}
                  </span>
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-800">
                  {item.primary_diagnosis || 'No diagnosis recorded'}
                </h3>
                <p className="text-gray-700 leading-relaxed">
                  {item.diagnosis_notes || 'No additional notes.'}
                </p>
                {item.recommended_department && (
                  <p className="mt-3 text-sm font-medium text-blue-600">
                    Recommended Department: {item.recommended_department}
                  </p>
                )}
              </div>
            ))}
          </>
        )}

        {/* Prescriptions */}
        {(activeTab === 'all' || activeTab === 'prescriptions') && records.prescriptions.length > 0 && (
          <>
            {records.prescriptions.map((item) => (
              <div key={`p-${item.id}`} className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
                <div className="flex items-center mb-3">
                  <span className="bg-green-100 text-green-800 px-4 py-1 rounded-full text-sm font-medium mr-4">
                    Prescription
                  </span>
                  <span className="text-sm text-gray-600">
                    {item.created_at ? new Date(item.created_at).toLocaleDateString() : 'Date unknown'}
                  </span>
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-800">
                  {item.items?.length || 0} Medication(s) Prescribed
                </h3>
                <p className="text-gray-700">
                  Prescribed by: <span className="font-medium">Dr. {item.doctor?.full_name || 'Unknown'}</span>
                </p>
              </div>
            ))}
          </>
        )}

        {/* Lab Tests */}
        {(activeTab === 'all' || activeTab === 'labTests') && records.labTests.length > 0 && (
          <>
            {records.labTests.map((item) => (
              <div key={`l-${item.id}`} className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center">
                    <span className="bg-blue-100 text-blue-800 px-4 py-1 rounded-full text-sm font-medium mr-4">
                      Lab Test
                    </span>
                    <span className="text-sm text-gray-600">
                      {item.test_date ? new Date(item.test_date).toLocaleDateString() : 'Date unknown'}
                    </span>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                    item.status === 'completed' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-yellow-100 text-yellow-800'
                  }`}>
                    {item.status || 'pending'}
                  </span>
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-800">
                  {item.test_name || 'Unknown Test'}
                </h3>
              </div>
            ))}
          </>
        )}

        {/* Imaging */}
        {(activeTab === 'all' || activeTab === 'imaging') && records.imaging.length > 0 && (
          <>
            {records.imaging.map((item) => (
              <div key={`i-${item.id}`} className="bg-white rounded-lg shadow-lg p-6 hover:shadow-xl transition">
                <div className="flex items-center mb-3">
                  <span className="bg-indigo-100 text-indigo-800 px-4 py-1 rounded-full text-sm font-medium mr-4">
                    Imaging
                  </span>
                  <span className="text-sm text-gray-600">
                    {item.imaging_date ? new Date(item.imaging_date).toLocaleDateString() : 'Date unknown'}
                  </span>
                </div>
                <h3 className="text-xl font-semibold mb-2 text-gray-800">
                  {item.imaging_type || 'Unknown Imaging'}
                </h3>
                <p className="text-gray-700">
                  Body Part: <span className="font-medium">{item.body_part || 'Not specified'}</span>
                </p>
              </div>
            ))}
          </>
        )}

        {/* No Records Message */}
        {!hasAnyRecords && (
          <div className="bg-white rounded-lg shadow-lg p-12 text-center">
            <p className="text-gray-500 text-lg">No medical records found.</p>
            <p className="text-gray-400 mt-2">Your records will appear here once added by your doctor.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default MedicalRecords;