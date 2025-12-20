import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Payments = () => {
  const [payments, setPayments] = useState([]);
  const [stats, setStats] = useState({ total: 0, paid: 0, pending: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchPayments();
  }, []);

  const fetchPayments = async () => {
    try {
      setLoading(true);
      setError(null);

      const token = localStorage.getItem('token');
      const user = JSON.parse(localStorage.getItem('user'));

      if (!user?.id) {
        setPayments([]);
        setStats({ total: 0, paid: 0, pending: 0 });
        setLoading(false);
        return;
      }

      const res = await axios.get(`http://localhost:8000/api/payments/patient/${user.id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });

      // EXTRACT THE ARRAY SAFELY
      let dataArray = [];

      if (Array.isArray(res.data)) {
        dataArray = res.data;
      } else if (res.data?.payments && Array.isArray(res.data.payments)) {
        dataArray = res.data.payments;
      } else if (res.data?.data && Array.isArray(res.data.data)) {
        dataArray = res.data.data;
      } else if (res.data?.results && Array.isArray(res.data.results)) {
        dataArray = res.data.results;
      } else {
        console.warn('Unexpected response format:', res.data);
        dataArray = [];
      }

      setPayments(dataArray);
      calculateStats(dataArray);
    } catch (err) {
      console.error('Error fetching payments:', err);
      setError('Failed to load payments. Please try again later.');
      setPayments([]);
      setStats({ total: 0, paid: 0, pending: 0 });
    } finally {
      setLoading(false);
    }
  };

  const calculateStats = (data) => {
    // Guard against non-array
    if (!Array.isArray(data)) {
      setStats({ total: 0, paid: 0, pending: 0 });
      return;
    }

    const total = data.reduce((sum, p) => sum + (Number(p.amount) || 0), 0);
    const paid = data
      .filter(p => p.payment_status === 'paid')
      .reduce((sum, p) => sum + (Number(p.amount) || 0), 0);
    const pending = data
      .filter(p => p.payment_status === 'pending')
      .reduce((sum, p) => sum + (Number(p.amount) || 0), 0);

    setStats({ total, paid, pending });
  };

  const handlePayment = async (id) => {
    try {
      const token = localStorage.getItem('token');
      await axios.put(
        `http://localhost:8000/api/payments/${id}`,
        { payment_status: 'paid', payment_method: 'online' },
        { headers: { Authorization: `Bearer ${token}` } }
      );
      alert('Payment successful!');
      fetchPayments(); // Refresh list
    } catch (err) {
      console.error('Payment error:', err);
      alert('Payment failed. Please try again.');
    }
  };

  if (loading) {
    return <div className="text-center py-10">Loading payments...</div>;
  }

  if (error) {
    return <div className="text-center py-10 text-red-600">{error}</div>;
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Payments & Billing</h1>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <p className="text-gray-600 mb-2">Total Amount</p>
          <p className="text-3xl font-bold text-gray-800">${stats.total.toFixed(2)}</p>
        </div>
        <div className="bg-white rounded-lg shadow-lg p-6">
          <p className="text-gray-600 mb-2">Paid</p>
          <p className="text-3xl font-bold text-green-600">${stats.paid.toFixed(2)}</p>
        </div>
        <div className="bg-white rounded-lg shadow-lg p-6">
          <p className="text-gray-600 mb-2">Pending</p>
          <p className="text-3xl font-bold text-orange-600">${stats.pending.toFixed(2)}</p>
        </div>
      </div>

      {/* Payments List */}
      <div className="space-y-4">
        {payments.map(payment => (
          <div key={payment.id} className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <div className="flex items-center gap-3 mb-2">
                  <h3 className="text-lg font-semibold">Invoice #{payment.id}</h3>
                  <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                    payment.payment_status === 'paid' 
                      ? 'bg-green-100 text-green-800' 
                      : payment.payment_status === 'pending'
                      ? 'bg-orange-100 text-orange-800'
                      : 'bg-red-100 text-red-800'
                  }`}>
                    {payment.payment_status || 'unknown'}
                  </span>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                  <div>
                    <p className="text-sm text-gray-600">Amount</p>
                    <p className="font-medium text-lg">${Number(payment.amount || 0).toFixed(2)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Date</p>
                    <p className="font-medium">
                      {payment.payment_date 
                        ? new Date(payment.payment_date).toLocaleDateString()
                        : 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Method</p>
                    <p className="font-medium">{payment.payment_method || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Description</p>
                    <p className="font-medium">{payment.description || 'Medical service'}</p>
                  </div>
                </div>
              </div>

              {payment.payment_status === 'pending' && (
                <button
                  onClick={() => handlePayment(payment.id)}
                  className="ml-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition"
                >
                  Pay Now
                </button>
              )}
            </div>
          </div>
        ))}

        {payments.length === 0 && (
          <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
            No payment records found
          </div>
        )}
      </div>
    </div>
  );
};

export default Payments;