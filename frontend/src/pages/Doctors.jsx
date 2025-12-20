import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Doctors = () => {
  const [doctors, setDoctors] = useState([]);
  const [specializations, setSpecializations] = useState([]);
  const [selectedSpec, setSelectedSpec] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true); // Optional: to show loading state
  const [error, setError] = useState(null);     // Optional: to handle errors gracefully

  // Fetch doctors from backend
  const fetchDoctors = async () => {
    try {
      setLoading(true);
      setError(null);

      const token = localStorage.getItem('token');

      // Adjust this URL to match your actual API endpoint
      const res = await axios.get('http://localhost:8000/api/doctors', {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
      });

      // Ensure we always have an array
      const data = Array.isArray(res.data)
        ? res.data
        : res.data?.doctors || res.data?.data || [];

      setDoctors(data);
    } catch (err) {
      console.error('Error fetching doctors:', err);
      setError('Failed to load doctors. Please try again later.');
      setDoctors([]);
    } finally {
      setLoading(false);
    }
  };

  // Extract unique specializations from doctors list
  const extractSpecializations = () => {
    if (doctors.length === 0) {
      setSpecializations([]);
      return;
    }
    const specs = [...new Set(doctors.map(d => d.specialization).filter(Boolean))];
    setSpecializations(specs);
  };

  // Run on mount
  useEffect(() => {
    fetchDoctors();
  }, []);

  // Update specializations whenever doctors change
  useEffect(() => {
    extractSpecializations();
  }, [doctors]);

  const filteredDoctors = doctors.filter(doc => {
    const matchesSpec = !selectedSpec || doc.specialization === selectedSpec;
    const matchesSearch = !searchTerm || 
      doc.full_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      doc.specialization?.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesSpec && matchesSearch;
  });

  // Loading state
  if (loading) {
    return <div className="text-center py-10">Loading doctors...</div>;
  }

  // Error state
  if (error) {
    return <div className="text-center py-10 text-red-600">{error}</div>;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold text-gray-800 mb-6">Our Doctors</h1>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Search
            </label>
            <input
              type="text"
              placeholder="Search by name or specialization..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Specialization
            </label>
            <select
              value={selectedSpec}
              onChange={(e) => setSelectedSpec(e.target.value)}
              className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              <option value="">All Specializations</option>
              {specializations.map(spec => (
                <option key={spec} value={spec}>{spec}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Doctors Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredDoctors.map(doctor => (
          <div key={doctor.id} className="bg-white rounded-lg shadow-lg overflow-hidden hover:shadow-xl transition">
            <div className="bg-gradient-to-r from-blue-500 to-blue-600 h-32"></div>
            <div className="p-6 -mt-16">
              <div className="w-24 h-24 bg-white rounded-full mx-auto mb-4 flex items-center justify-center shadow-lg">
                <span className="text-4xl">👨‍⚕️</span>
              </div>
              
              <h3 className="text-xl font-bold text-center text-gray-800 mb-1">
                Dr. {doctor.full_name}
              </h3>
              <p className="text-center text-blue-600 font-medium mb-4">
                {doctor.specialization}
              </p>
              
              <div className="space-y-2 text-sm text-gray-600">
                <div className="flex items-center">
                  <span className="mr-2">📧</span>
                  <span>{doctor.email}</span>
                </div>
                <div className="flex items-center">
                  <span className="mr-2">📞</span>
                  <span>{doctor.phone_number}</span>
                </div>
                <div className="flex items-center">
                  <span className="mr-2">💼</span>
                  <span>{doctor.years_of_experience} years experience</span>
                </div>
              </div>

              <button className="w-full mt-4 bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700">
                <a href='/appointments'>Book Appointment</a>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* No results */}
      {filteredDoctors.length === 0 && !loading && (
        <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
          No doctors found matching your criteria
        </div>
      )}
    </div>
  );
};

export default Doctors;