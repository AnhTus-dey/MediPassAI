// src/pages/PatientDetails.tsx
import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  User,
  Calendar,
  MapPin,
  Phone,
  Mail,
  Activity,
  FileText,
  TestTube,
  Pill,
  ArrowLeft,
  AlertCircle,
  CheckCircle,
  Clock
} from 'lucide-react';

export default function PatientDetails() {
  const { patientId } = useParams();
  const navigate = useNavigate();
  const [patient, setPatient] = useState<any>(null);
  const [diagnoses, setDiagnoses] = useState<any[]>([]);
  const [appointments, setAppointments] = useState<any[]>([]);
  const [prescriptions, setPrescriptions] = useState<any[]>([]);
  const [labTests, setLabTests] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    fetchPatientData();
  }, [patientId]);

  const fetchPatientData = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');

      // Fetch patient info
      const patientRes = await fetch(`http://localhost:8000/api/patients/${patientId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const patientData = await patientRes.json();
      setPatient(patientData);

      // Fetch diagnoses
      const diagnosesRes = await fetch(`http://localhost:8000/api/diagnosis/patient/${patientId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const diagnosesData = await diagnosesRes.json();
      setDiagnoses(diagnosesData.diagnoses || []);

      // Fetch appointments
      const appointmentsRes = await fetch(`http://localhost:8000/api/appointments/patient/${patientId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const appointmentsData = await appointmentsRes.json();
      setAppointments(appointmentsData.appointments || []);

      // Fetch prescriptions
      const prescriptionsRes = await fetch(`http://localhost:8000/api/prescriptions/patient/${patientId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const prescriptionsData = await prescriptionsRes.json();
      setPrescriptions(prescriptionsData.prescriptions || []);

      // Fetch lab tests
      const labTestsRes = await fetch(`http://localhost:8000/api/lab-tests/patient/${patientId}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      const labTestsData = await labTestsRes.json();
      setLabTests(labTestsData.tests || []);

    } catch (err) {
      console.error('Error fetching patient data:', err);
    } finally {
      setLoading(false);
    }
  };

  const getRiskBadge = (riskCategory: string) => {
    const styles = {
      HIGH: 'bg-red-100 text-red-800 border-red-200',
      MODERATE: 'bg-yellow-100 text-yellow-800 border-yellow-200',
      LOW: 'bg-green-100 text-green-800 border-green-200'
    };
    return styles[riskCategory as keyof typeof styles] || styles.LOW;
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (!patient) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-800">Không tìm thấy bệnh nhân</h2>
          <button
            onClick={() => navigate(-1)}
            className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Quay lại
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="container mx-auto px-4 max-w-7xl">
        {/* Header */}
        <div className="mb-6">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-800 mb-4"
          >
            <ArrowLeft className="w-5 h-5" />
            Quay lại
          </button>

          <div className="bg-white rounded-2xl shadow-lg p-6">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-4">
                <div className="w-20 h-20 bg-blue-100 rounded-full flex items-center justify-center">
                  <User className="w-10 h-10 text-blue-600" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-gray-800">{patient.full_name}</h1>
                  <p className="text-gray-600 mt-1">ID: {patient.id}</p>
                  
                  <div className="flex flex-wrap gap-4 mt-4 text-sm text-gray-600">
                    <div className="flex items-center gap-2">
                      <Calendar className="w-4 h-4" />
                      <span>{patient.date_of_birth || 'N/A'}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <User className="w-4 h-4" />
                      <span>{patient.gender === 'male' ? 'Nam' : 'Nữ'}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Phone className="w-4 h-4" />
                      <span>{patient.phone_number}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Mail className="w-4 h-4" />
                      <span>{patient.email}</span>
                    </div>
                  </div>

                  {patient.address && (
                    <div className="flex items-start gap-2 mt-2 text-sm text-gray-600">
                      <MapPin className="w-4 h-4 mt-0.5" />
                      <span>{patient.address}</span>
                    </div>
                  )}
                </div>
              </div>

              {patient.ekyc_verified && (
                <div className="flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-lg border border-green-200">
                  <CheckCircle className="w-5 h-5" />
                  <span className="font-medium">eKYC Verified</span>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-2xl shadow-lg overflow-hidden">
          <div className="flex border-b border-gray-200 overflow-x-auto">
            {[
              { id: 'overview', label: 'Tổng quan', icon: Activity },
              { id: 'diagnoses', label: 'Chẩn đoán', icon: FileText },
              { id: 'appointments', label: 'Lịch hẹn', icon: Calendar },
              { id: 'prescriptions', label: 'Đơn thuốc', icon: Pill },
              { id: 'lab-tests', label: 'Xét nghiệm', icon: TestTube }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-6 py-4 font-medium transition-colors whitespace-nowrap ${
                  activeTab === tab.id
                    ? 'text-blue-600 border-b-2 border-blue-600 bg-blue-50'
                    : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
                }`}
              >
                <tab.icon className="w-5 h-5" />
                {tab.label}
                {tab.id === 'diagnoses' && diagnoses.length > 0 && (
                  <span className="ml-2 px-2 py-0.5 bg-blue-100 text-blue-600 text-xs rounded-full">
                    {diagnoses.length}
                  </span>
                )}
              </button>
            ))}
          </div>

          <div className="p-6">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-blue-50 rounded-xl p-4 border border-blue-200">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-blue-600 font-medium">Tổng số chẩn đoán</p>
                        <p className="text-3xl font-bold text-blue-700 mt-1">{diagnoses.length}</p>
                      </div>
                      <FileText className="w-10 h-10 text-blue-400" />
                    </div>
                  </div>

                  <div className="bg-green-50 rounded-xl p-4 border border-green-200">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-green-600 font-medium">Lịch hẹn</p>
                        <p className="text-3xl font-bold text-green-700 mt-1">{appointments.length}</p>
                      </div>
                      <Calendar className="w-10 h-10 text-green-400" />
                    </div>
                  </div>

                  <div className="bg-purple-50 rounded-xl p-4 border border-purple-200">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-purple-600 font-medium">Đơn thuốc</p>
                        <p className="text-3xl font-bold text-purple-700 mt-1">{prescriptions.length}</p>
                      </div>
                      <Pill className="w-10 h-10 text-purple-400" />
                    </div>
                  </div>
                </div>

                {patient.ekyc_checks && (
                  <div className="bg-gray-50 rounded-xl p-4">
                    <h3 className="font-semibold text-gray-800 mb-3">Kết quả eKYC</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                      {Object.entries(patient.ekyc_checks).map(([key, value]) => (
                        <div key={key} className="flex items-center gap-2 text-sm">
                          {value ? (
                            <CheckCircle className="w-4 h-4 text-green-600" />
                          ) : (
                            <AlertCircle className="w-4 h-4 text-red-600" />
                          )}
                          <span className="text-gray-700">
                            {key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Diagnoses Tab */}
            {activeTab === 'diagnoses' && (
              <div className="space-y-4">
                {diagnoses.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">
                    <FileText className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                    <p>Chưa có chẩn đoán nào</p>
                  </div>
                ) : (
                  diagnoses.map(diagnosis => (
                    <div key={diagnosis.id} className="bg-gray-50 rounded-xl p-6 border border-gray-200">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className={`px-3 py-1 rounded-full text-sm font-medium border ${getRiskBadge(diagnosis.risk_category)}`}>
                            {diagnosis.risk_category}
                          </div>
                          <span className="text-sm text-gray-500">
                            {new Date(diagnosis.created_at).toLocaleDateString('vi-VN')}
                          </span>
                        </div>
                        <span className="text-sm font-medium text-blue-600">
                          {diagnosis.suggested_department}
                        </span>
                      </div>

                      <div className="space-y-3">
                        <div>
                          <p className="text-sm text-gray-600 font-medium">Triệu chứng chính</p>
                          <p className="text-gray-800 mt-1">{diagnosis.chief_complaint}</p>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                          <div>
                            <p className="text-gray-600">Nhiệt độ</p>
                            <p className="font-medium text-gray-800">{diagnosis.temperature}°C</p>
                          </div>
                          <div>
                            <p className="text-gray-600">Huyết áp</p>
                            <p className="font-medium text-gray-800">{diagnosis.blood_pressure}</p>
                          </div>
                          <div>
                            <p className="text-gray-600">Nhịp tim</p>
                            <p className="font-medium text-gray-800">{diagnosis.heart_rate} bpm</p>
                          </div>
                          <div>
                            <p className="text-gray-600">SpO2</p>
                            <p className="font-medium text-gray-800">{diagnosis.oxygen_saturation}%</p>
                          </div>
                        </div>

                        {diagnosis.risk_factors && diagnosis.risk_factors.length > 0 && (
                          <div>
                            <p className="text-sm text-gray-600 font-medium mb-2">Yếu tố nguy cơ</p>
                            <div className="flex flex-wrap gap-2">
                              {diagnosis.risk_factors.map((factor: string, idx: number) => (
                                <span key={idx} className="px-3 py-1 bg-red-50 text-red-700 text-sm rounded-full border border-red-200">
                                  {factor}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Appointments Tab */}
            {activeTab === 'appointments' && (
              <div className="space-y-3">
                {appointments.length === 0 ? (
                  <div className="text-center py-12 text-gray-500">
                    <Calendar className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                    <p>Chưa có lịch hẹn nào</p>
                  </div>
                ) : (
                  appointments.map(apt => (
                    <div key={apt.id} className="bg-gray-50 rounded-lg p-4 flex items-center justify-between">
                      <div>
                        <p className="font-medium text-gray-800">{apt.department}</p>
                        <p className="text-sm text-gray-600 mt-1">
                          {new Date(apt.appointment_date).toLocaleDateString('vi-VN')} - {apt.appointment_time}
                        </p>
                        {apt.reason && <p className="text-sm text-gray-500 mt-1">{apt.reason}</p>}
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                        apt.status === 'completed' ? 'bg-green-100 text-green-700' :
                        apt.status === 'cancelled' ? 'bg-red-100 text-red-700' :
                        'bg-blue-100 text-blue-700'
                      }`}>
                        {apt.status}
                      </span>
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Prescriptions & Lab Tests tabs similar structure */}
          </div>
        </div>
      </div>
    </div>
  );
}