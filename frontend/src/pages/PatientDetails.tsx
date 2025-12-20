import React, { useState, useEffect } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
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
  Clock,
  Heart,
  Thermometer,
  Wind,
  Droplet,
  TrendingUp,
  Plus,
  Eye,
  Edit,
  Download,
  Printer,
  Share2,
  QrCode,
  FileDown
} from 'lucide-react';

interface Patient {
  id: string;
  full_name: string;
  email: string;
  phone_number: string;
  date_of_birth: string;
  gender: string;
  address: string;
  id_number?: string;
  ekyc_verified?: boolean;
  ekyc_score?: number;
  ekyc_checks?: any;
  status: string;
  created_at: string;
}

interface Diagnosis {
  id: string;
  patient_id: string;
  symptoms: string;
  chief_complaint: string;
  symptom_duration: string;
  symptom_severity: string;
  temperature: number;
  blood_pressure: string;
  heart_rate: number;
  oxygen_saturation: number;
  respiratory_rate: number;
  weight?: number;
  height?: number;
  bmi?: number;
  bmi_category?: string;
  risk_score: number;
  risk_category: string;
  risk_factors: string[];
  suggested_department: string;
  recommended_actions: string[];
  created_at: string;
}

interface Appointment {
  id: string;
  patient_id: string;
  doctor_id: string;
  department: string;
  appointment_date: string;
  appointment_time: string;
  reason: string;
  status: string;
  priority: string;
  created_at: string;
}

interface Prescription {
  id: string;
  patient_id: string;
  doctor_id: string;
  prescription_number: string;
  diagnosis_text: string;
  medications: any[];
  status: string;
  prescription_date: string;
  created_at: string;
}

interface LabTest {
  id: string;
  patient_id: string;
  test_number: string;
  test_name: string;
  test_type: string;
  status: string;
  order_date: string;
  result?: any;
  created_at: string;
}

export default function PatientDetails() {
  const { patientId } = useParams<{ patientId: string }>();
  const navigate = useNavigate();
  
  const [patient, setPatient] = useState<Patient | null>(null);
  const [diagnoses, setDiagnoses] = useState<Diagnosis[]>([]);
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [prescriptions, setPrescriptions] = useState<Prescription[]>([]);
  const [labTests, setLabTests] = useState<LabTest[]>([]);
  const [symptomAnalyses, setSymptomAnalyses] = useState<any[]>([]);
  
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');
  const [error, setError] = useState('');
 const [showQR, setShowQR] = useState(false);
  const [qrDataURL, setQrDataURL] = useState('');

  useEffect(() => {
    if (patientId) {
      fetchPatientData();
    }
  }, [patientId]);

  const fetchPatientData = async () => {
    try {
      setLoading(true);
      setError('');
      const token = localStorage.getItem('token');
      const headers = { Authorization: `Bearer ${token}` };

      // Fetch patient info
      const patientRes = await fetch(`http://localhost:8000/api/patients/${patientId}`, { headers });
      if (!patientRes.ok) throw new Error('Failed to fetch patient');
      const patientData = await patientRes.json();
      setPatient(patientData);

      // Fetch diagnoses
      const diagnosesRes = await fetch(`http://localhost:8000/api/diagnosis/patient/${patientId}`, { headers });
      if (diagnosesRes.ok) {
        const diagnosesData = await diagnosesRes.json();
        setDiagnoses(diagnosesData.diagnoses || []);
      }

      // Fetch symptom analyses
      try {
        const symptomRes = await fetch(`http://localhost:8000/api/symptom-checker/history/${patientId}`, { headers });
        if (symptomRes.ok) {
          const symptomData = await symptomRes.json();
          setSymptomAnalyses(symptomData.analyses || []);
        }
      } catch (err) {
        console.log('No symptom analyses');
      }

      // Fetch appointments
      const appointmentsRes = await fetch(`http://localhost:8000/api/appointments/patient/${patientId}`, { headers });
      if (appointmentsRes.ok) {
        const appointmentsData = await appointmentsRes.json();
        setAppointments(appointmentsData.appointments || []);
      }

      // Fetch prescriptions
      const prescriptionsRes = await fetch(`http://localhost:8000/api/prescriptions/patient/${patientId}`, { headers });
      if (prescriptionsRes.ok) {
        const prescriptionsData = await prescriptionsRes.json();
        setPrescriptions(prescriptionsData.prescriptions || []);
      }

      // Fetch lab tests
      const labTestsRes = await fetch(`http://localhost:8000/api/lab-tests/patient/${patientId}`, { headers });
      if (labTestsRes.ok) {
        const labTestsData = await labTestsRes.json();
        setLabTests(labTestsData.tests || []);
      }

    } catch (err: any) {
      console.error('Error fetching patient data:', err);
      setError(err.message || 'Failed to load patient data');
    } finally {
      setLoading(false);
    }
  };

  const generateQRCode = () => {
    if (!patient) return;
    
    const patientData = {
      patient_id: patient.id,
      name: patient.full_name,
      dob: patient.date_of_birth,
      phone: patient.phone_number,
      email: patient.email,
      total_diagnoses: diagnoses.length,
      total_appointments: appointments.length,
      total_prescriptions: prescriptions.length,
      total_tests: labTests.length,
      export_date: new Date().toISOString()
    };
    
    const qrText = JSON.stringify(patientData);
    const qrSize = 300;
    const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=${qrSize}x${qrSize}&data=${encodeURIComponent(qrText)}`;
    
    setQrDataURL(qrUrl);
    setShowQR(true);
  };

  const exportPatientRecord = () => {
    if (!patient) return;

    // Generate QR code for PDF
    const patientDataForQR = {
      patient_id: patient.id,
      name: patient.full_name,
      dob: patient.date_of_birth,
      phone: patient.phone_number,
      export_date: new Date().toISOString()
    };
    const qrText = encodeURIComponent(JSON.stringify(patientDataForQR));
    const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${qrText}`;

    const pdfContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="UTF-8">
        <title>Hồ sơ bệnh án - ${patient.full_name}</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 40px; line-height: 1.6; color: #1f2937; }
          .header { text-align: center; margin-bottom: 40px; border-bottom: 4px solid #2563eb; padding-bottom: 20px; position: relative; }
          .header h1 { color: #1e40af; margin: 0 0 10px 0; font-size: 32px; }
          .qr-code { position: absolute; top: 0; right: 0; text-align: center; }
          .qr-code img { width: 120px; height: 120px; border: 3px solid #3b82f6; border-radius: 8px; }
          .qr-code p { font-size: 10px; color: #6b7280; margin-top: 5px; }
          .section { margin: 30px 0; padding: 25px; background: #f9fafb; border-radius: 12px; page-break-inside: avoid; }
          .section h2 { color: #1e40af; border-bottom: 3px solid #3b82f6; padding-bottom: 12px; margin-top: 0; font-size: 22px; }
          .info-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin-top: 20px; }
          .info-item { background: white; padding: 15px; border-radius: 8px; border-left: 4px solid #3b82f6; }
          .info-item label { font-weight: bold; color: #374151; display: block; margin-bottom: 5px; font-size: 12px; text-transform: uppercase; }
          .info-item value { color: #1f2937; font-size: 16px; }
          .diagnosis-card { background: white; padding: 20px; margin: 15px 0; border-radius: 10px; border-left: 5px solid #3b82f6; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
          .vital-signs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }
          .vital-card { background: white; padding: 15px; border-radius: 8px; text-align: center; border: 2px solid #e5e7eb; }
          .vital-card .label { font-size: 11px; color: #6b7280; text-transform: uppercase; font-weight: 600; margin-bottom: 8px; }
          .vital-card .value { font-size: 24px; font-weight: bold; color: #1f2937; }
          .tag { display: inline-block; padding: 5px 12px; background: #dbeafe; color: #1e40af; border-radius: 15px; font-size: 13px; margin: 3px; border: 1px solid #93c5fd; }
          .risk-high { background: #fee2e2; color: #991b1b; border-color: #fca5a5; }
          .risk-moderate { background: #fef3c7; color: #92400e; border-color: #fcd34d; }
          .risk-low { background: #d1fae5; color: #065f46; border-color: #6ee7b7; }
          table { width: 100%; border-collapse: collapse; margin: 15px 0; }
          th { background: #f3f4f6; padding: 12px; text-align: left; font-weight: 600; border-bottom: 2px solid #e5e7eb; }
          td { padding: 12px; border-bottom: 1px solid #e5e7eb; }
          .medication-list { list-style: none; padding: 0; margin: 15px 0; }
          .medication-list li { background: white; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #10b981; }
          .footer { margin-top: 50px; text-align: center; color: #6b7280; font-size: 11px; border-top: 2px solid #e5e7eb; padding-top: 20px; }
          @media print { body { padding: 20px; } .section { page-break-inside: avoid; } }
        </style>
      </head>
      <body>
        <div class="header">
          <div class="qr-code">
            <img src="${qrUrl}" alt="QR Code">
            <p>Quét để xem thông tin</p>
          </div>
          <h1>🏥 HỒ SƠ BỆNH ÁN ĐIỆN TỬ</h1>
          <p><strong>Ngày xuất:</strong> ${new Date().toLocaleDateString('vi-VN', { 
            weekday: 'long', year: 'numeric', month: 'long', day: 'numeric', hour: '2-digit', minute: '2-digit'
          })}</p>
        </div>

        <div class="section">
          <h2>👤 Thông tin bệnh nhân</h2>
          <div class="info-grid">
            <div class="info-item"><label>Họ và tên</label><value>${patient.full_name}</value></div>
            <div class="info-item"><label>Mã bệnh nhân</label><value>${patient.id}</value></div>
            <div class="info-item"><label>Ngày sinh</label><value>${patient.date_of_birth ? new Date(patient.date_of_birth).toLocaleDateString('vi-VN') : 'N/A'}</value></div>
            <div class="info-item"><label>Tuổi</label><value>${calculateAge(patient.date_of_birth)}</value></div>
            <div class="info-item"><label>Giới tính</label><value>${patient.gender === 'male' ? 'Nam' : 'Nữ'}</value></div>
            <div class="info-item"><label>Số điện thoại</label><value>${patient.phone_number}</value></div>
            <div class="info-item"><label>Email</label><value>${patient.email}</value></div>
            ${patient.id_number ? `<div class="info-item"><label>CCCD/CMND</label><value>${patient.id_number}</value></div>` : ''}
          </div>
          ${patient.address ? `<div class="info-item" style="margin-top: 20px;"><label>Địa chỉ</label><value>${patient.address}</value></div>` : ''}
          ${patient.ekyc_verified ? `
          <div style="margin-top: 20px; padding: 15px; background: #d1fae5; border-radius: 8px; border: 2px solid #10b981;">
            <strong style="color: #065f46;">✓ Đã xác thực eKYC</strong>
            ${patient.ekyc_score ? `<span style="color: #059669; margin-left: 10px;">Độ khớp: ${patient.ekyc_score.toFixed(1)}%</span>` : ''}
          </div>` : ''}
        </div>

        <div class="section">
          <h2>📊 Tổng quan hồ sơ</h2>
          <div class="info-grid">
            <div class="info-item"><label>Chẩn đoán</label><value style="font-size: 32px; color: #3b82f6;">${diagnoses.length}</value></div>
            <div class="info-item"><label>Lịch hẹn</label><value style="font-size: 32px; color: #10b981;">${appointments.length}</value></div>
            <div class="info-item"><label>Đơn thuốc</label><value style="font-size: 32px; color: #8b5cf6;">${prescriptions.length}</value></div>
            <div class="info-item"><label>Xét nghiệm</label><value style="font-size: 32px; color: #f59e0b;">${labTests.length}</value></div>
          </div>
        </div>

        ${diagnoses.length > 0 ? `
        <div class="section">
          <h2>🩺 Lịch sử chẩn đoán (${diagnoses.length})</h2>
          ${diagnoses.map((diagnosis, idx) => `
            <div class="diagnosis-card">
              <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 15px;">
                <div>
                  <h3 style="margin: 0; color: #1f2937;">Chẩn đoán #${idx + 1}</h3>
                  <span class="tag risk-${diagnosis.risk_category.toLowerCase()}">${diagnosis.risk_category} (${diagnosis.risk_score}/100)</span>
                  <span style="color: #6b7280; font-size: 14px; margin-left: 10px;">
                    ${new Date(diagnosis.created_at).toLocaleDateString('vi-VN', { year: 'numeric', month: 'long', day: 'numeric' })}
                  </span>
                </div>
                <div class="tag">${diagnosis.suggested_department}</div>
              </div>

              <div style="margin: 15px 0;">
                <label style="font-weight: bold; color: #374151; font-size: 12px; display: block; margin-bottom: 5px;">TRIỆU CHỨNG CHÍNH</label>
                <p style="margin: 0; padding: 12px; background: #f9fafb; border-radius: 6px;">${diagnosis.chief_complaint}</p>
              </div>

              <div class="vital-signs">
                <div class="vital-card">
                  <div class="label">🌡️ Nhiệt độ</div>
                  <div class="value" style="color: #ef4444;">${diagnosis.temperature}°C</div>
                </div>
                <div class="vital-card">
                  <div class="label">❤️ Huyết áp</div>
                  <div class="value" style="color: #3b82f6;">${diagnosis.blood_pressure}</div>
                </div>
                <div class="vital-card">
                  <div class="label">💓 Nhịp tim</div>
                  <div class="value" style="color: #8b5cf6;">${diagnosis.heart_rate} bpm</div>
                </div>
                <div class="vital-card">
                  <div class="label">🫁 SpO2</div>
                  <div class="value" style="color: #10b981;">${diagnosis.oxygen_saturation}%</div>
                </div>
              </div>

              ${diagnosis.symptoms ? `
              <div style="margin: 15px 0;">
                <label style="font-weight: bold; color: #374151; font-size: 12px; display: block; margin-bottom: 8px;">TRIỆU CHỨNG</label>
                ${diagnosis.symptoms.split(',').map(s => `<span class="tag">${s.trim()}</span>`).join('')}
              </div>` : ''}

              ${diagnosis.risk_factors && diagnosis.risk_factors.length > 0 ? `
              <div style="margin: 15px 0;">
                <label style="font-weight: bold; color: #374151; font-size: 12px; display: block; margin-bottom: 8px;">⚠️ YẾU TỐ RỦI RO</label>
                ${diagnosis.risk_factors.map(f => `<span class="tag" style="background: #fee2e2; color: #991b1b; border-color: #fca5a5;">${f}</span>`).join('')}
              </div>` : ''}

              ${diagnosis.recommended_actions && diagnosis.recommended_actions.length > 0 ? `
              <div style="margin: 15px 0;">
                <label style="font-weight: bold; color: #374151; font-size: 12px; display: block; margin-bottom: 8px;">💊 KHUYẾN NGHỊ ĐIỀU TRỊ</label>
                <ul style="margin: 5px 0; padding-left: 20px;">
                  ${diagnosis.recommended_actions.map(action => `<li style="margin: 5px 0;">${action}</li>`).join('')}
                </ul>
              </div>` : ''}
            </div>
          `).join('')}
        </div>` : ''}

        ${appointments.length > 0 ? `
        <div class="section">
          <h2>📅 Lịch hẹn khám (${appointments.length})</h2>
          <table>
            <thead>
              <tr><th>Ngày</th><th>Giờ</th><th>Khoa</th><th>Lý do</th><th>Ưu tiên</th><th>Trạng thái</th></tr>
            </thead>
            <tbody>
              ${appointments.map(apt => `
                <tr>
                  <td><strong>${new Date(apt.appointment_date).toLocaleDateString('vi-VN')}</strong></td>
                  <td>${apt.appointment_time}</td>
                  <td><strong>${apt.department}</strong></td>
                  <td style="max-width: 250px;">${apt.reason || '-'}</td>
                  <td><span class="tag">${apt.priority === 'emergency' ? 'Khẩn cấp' : apt.priority === 'high' ? 'Ưu tiên' : 'Bình thường'}</span></td>
                  <td><span class="tag">${apt.status === 'completed' ? 'Hoàn thành' : apt.status === 'cancelled' ? 'Đã hủy' : apt.status === 'scheduled' ? 'Đã đặt' : 'Chờ'}</span></td>
                </tr>
              `).join('')}
            </tbody>
          </table>
        </div>` : ''}

        ${prescriptions.length > 0 ? `
        <div class="section">
          <h2>💊 Đơn thuốc (${prescriptions.length})</h2>
          ${prescriptions.map(prescription => `
            <div class="diagnosis-card">
              <div style="display: flex; justify-content: space-between; margin-bottom: 15px;">
                <div>
                  <h3 style="margin: 0;">Đơn thuốc #${prescription.prescription_number}</h3>
                  <p style="color: #6b7280; font-size: 14px; margin: 5px 0;">
                    ${new Date(prescription.prescription_date || prescription.created_at).toLocaleDateString('vi-VN')}
                  </p>
                </div>
                <span class="tag">${prescription.status === 'active' ? 'Đang sử dụng' : 'Đã kết thúc'}</span>
              </div>

              ${prescription.diagnosis_text ? `
              <div style="margin: 15px 0; padding: 12px; background: #f9fafb; border-radius: 6px;">
                <label style="font-weight: bold; color: #374151; font-size: 12px;">CHẨN ĐOÁN</label>
                <p style="margin: 5px 0 0 0; color: #1f2937;">${prescription.diagnosis_text}</p>
              </div>` : ''}

              ${prescription.medications && prescription.medications.length > 0 ? `
              <div style="margin-top: 15px;">
                <label style="font-weight: bold; color: #374151; font-size: 12px; display: block; margin-bottom: 10px;">THUỐC KÊ ĐƠN</label>
                <ul class="medication-list">
                  ${prescription.medications.map((med: any) => `
                    <li>
                      <div style="font-weight: bold; color: #1f2937; font-size: 16px; margin-bottom: 5px;">💊 ${med.name || med.medication_name}</div>
                      <div style="color: #6b7280; font-size: 14px;">
                        <strong>Liều dùng:</strong> ${med.dosage} • 
                        <strong>Tần suất:</strong> ${med.frequency} • 
                        <strong>Thời gian:</strong> ${med.duration}
                      </div>
                      ${med.instructions ? `<div style="color: #6b7280; font-size: 13px; margin-top: 5px; font-style: italic;">${med.instructions}</div>` : ''}
                    </li>
                  `).join('')}
                </ul>
              </div>` : ''}
            </div>
          `).join('')}
        </div>` : ''}

        ${labTests.length > 0 ? `
        <div class="section">
          <h2>🔬 Xét nghiệm (${labTests.length})</h2>
          <table>
            <thead>
              <tr><th>Mã XN</th><th>Tên xét nghiệm</th><th>Loại</th><th>Ngày yêu cầu</th><th>Trạng thái</th></tr>
            </thead>
            <tbody>
              ${labTests.map(test => `
                <tr>
                  <td><strong>${test.test_number}</strong></td>
                  <td>${test.test_name}</td>
                  <td>${test.test_type}</td>
                  <td>${new Date(test.order_date).toLocaleDateString('vi-VN')}</td>
                  <td><span class="tag">${test.status === 'completed' ? 'Hoàn thành' : test.status === 'pending' ? 'Chờ kết quả' : test.status === 'in_progress' ? 'Đang xử lý' : 'Chờ xác nhận'}</span></td>
                </tr>
                ${test.result ? `
                <tr>
                  <td colspan="5" style="background: #f0f9ff; padding: 15px;">
                    <strong style="color: #1e40af;">Kết quả:</strong>
                    <div style="margin-top: 8px; color: #374151; font-family: monospace; font-size: 13px;">${JSON.stringify(test.result, null, 2)}</div>
                  </td>
                </tr>` : ''}
              `).join('')}
            </tbody>
          </table>
        </div>` : ''}

        <div class="footer">
          <p><strong>Lưu ý:</strong> Đây là bản sao hồ sơ bệnh án điện tử. Vui lòng bảo mật thông tin này.</p>
          <p>Tài liệu được xuất tự động từ Hệ thống Quản lý Bệnh viện</p>
          <p>© ${new Date().getFullYear()} - Bản quyền thuộc về Bệnh viện</p>
        </div>
      </body>
      </html>
    `;

    const blob = new Blob([pdfContent], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Ho-so-benh-an-${patient.id}-${new Date().getTime()}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    const printWindow = window.open('', '_blank');
    if (printWindow) {
      printWindow.document.write(pdfContent);
      printWindow.document.close();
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

  const getStatusBadge = (status: string) => {
    const styles: any = {
      completed: 'bg-green-100 text-green-700 border-green-200',
      scheduled: 'bg-blue-100 text-blue-700 border-blue-200',
      cancelled: 'bg-red-100 text-red-700 border-red-200',
      pending: 'bg-yellow-100 text-yellow-700 border-yellow-200',
      active: 'bg-green-100 text-green-700 border-green-200'
    };
    return styles[status] || 'bg-gray-100 text-gray-700 border-gray-200';
  };

  const getPriorityBadge = (priority: string) => {
    const styles: any = {
      emergency: 'bg-red-100 text-red-800 border-red-300',
      high: 'bg-orange-100 text-orange-800 border-orange-300',
      normal: 'bg-blue-100 text-blue-800 border-blue-300'
    };
    return styles[priority] || styles.normal;
  };

  const calculateAge = (dob: string) => {
    if (!dob) return 'N/A';
    const today = new Date();
    const birthDate = new Date(dob);
    let age = today.getFullYear() - birthDate.getFullYear();
    const monthDiff = today.getMonth() - birthDate.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
      age--;
    }
    return `${age} tuổi`;
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600 font-medium">Đang tải thông tin bệnh nhân...</p>
        </div>
      </div>
    );
  }

  if (error || !patient) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="text-center max-w-md">
          <AlertCircle className="w-20 h-20 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-800 mb-2">Không tìm thấy bệnh nhân</h2>
          <p className="text-gray-600 mb-6">{error || 'Thông tin bệnh nhân không tồn tại hoặc đã bị xóa.'}</p>
          <button
            onClick={() => navigate(-1)}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-md hover:shadow-lg"
          >
            Quay lại
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50 py-8">
      <div className="container mx-auto px-4 max-w-7xl">
        {/* Header */}
        <div className="mb-6">
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-gray-600 hover:text-gray-800 mb-4 transition-colors group"
          >
            <ArrowLeft className="w-5 h-5 group-hover:-translate-x-1 transition-transform" />
            <span className="font-medium">Quay lại</span>
          </button>

          <div className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
            <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-6">
              <div className="flex items-start gap-4">
                <div className="w-24 h-24 bg-gradient-to-br from-blue-400 to-blue-600 rounded-2xl flex items-center justify-center shadow-lg">
                  <User className="w-12 h-12 text-white" />
                </div>
                <div>
                  <h1 className="text-3xl font-bold text-gray-800 mb-1">{patient.full_name}</h1>
                  <p className="text-gray-500 mb-3">Mã BN: <span className="font-mono font-semibold text-gray-700">{patient.id}</span></p>
                  
                  <div className="flex flex-wrap gap-3 text-sm text-gray-600">
                    <div className="flex items-center gap-2 bg-gray-50 px-3 py-1.5 rounded-lg">
                      <Calendar className="w-4 h-4 text-blue-600" />
                      <span>{patient.date_of_birth ? new Date(patient.date_of_birth).toLocaleDateString('vi-VN') : 'N/A'}</span>
                      <span className="text-gray-400">•</span>
                      <span className="font-medium">{calculateAge(patient.date_of_birth)}</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-50 px-3 py-1.5 rounded-lg">
                      <User className="w-4 h-4 text-purple-600" />
                      <span>{patient.gender === 'male' ? 'Nam' : 'Nữ'}</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-50 px-3 py-1.5 rounded-lg">
                      <Phone className="w-4 h-4 text-green-600" />
                      <span>{patient.phone_number}</span>
                    </div>
                    <div className="flex items-center gap-2 bg-gray-50 px-3 py-1.5 rounded-lg">
                      <Mail className="w-4 h-4 text-red-600" />
                      <span>{patient.email}</span>
                    </div>
                  </div>

                  {patient.address && (
                    <div className="flex items-start gap-2 mt-3 text-sm text-gray-600 bg-gray-50 px-3 py-2 rounded-lg">
                      <MapPin className="w-4 h-4 mt-0.5 text-orange-600" />
                      <span>{patient.address}</span>
                    </div>
                  )}

                  {patient.id_number && (
                    <div className="flex items-center gap-2 mt-2 text-sm text-gray-600">
                      <span className="font-medium">CCCD/CMND:</span>
                      <span className="font-mono">{patient.id_number}</span>
                    </div>
                  )}
                </div>
              </div>

              <div className="flex flex-col gap-2">
                {patient.ekyc_verified && (
                  <div className="flex items-center gap-2 px-4 py-2 bg-green-50 text-green-700 rounded-lg border border-green-200 shadow-sm">
                    <CheckCircle className="w-5 h-5" />
                    <div>
                      <span className="font-medium block">eKYC Verified</span>
                      {patient.ekyc_score && (
                        <span className="text-xs text-green-600">Độ khớp: {patient.ekyc_score.toFixed(1)}%</span>
                      )}
                    </div>
                  </div>
                )}
                
                <div className={`px-4 py-2 rounded-lg border text-center ${getStatusBadge(patient.status)}`}>
                  <span className="font-medium">{patient.status === 'active' ? 'Đang hoạt động' : 'Không hoạt động'}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
          <div className="flex border-b border-gray-200 overflow-x-auto scrollbar-hide">
            {[
              { id: 'overview', label: 'Tổng quan', icon: Activity, count: null },
              { id: 'diagnoses', label: 'Chẩn đoán', icon: FileText, count: diagnoses.length },
              { id: 'symptom-checks', label: 'Triệu chứng', icon: Activity, count: symptomAnalyses.length },
              { id: 'appointments', label: 'Lịch hẹn', icon: Calendar, count: appointments.length },
              { id: 'prescriptions', label: 'Đơn thuốc', icon: Pill, count: prescriptions.length },
              { id: 'lab-tests', label: 'Xét nghiệm', icon: TestTube, count: labTests.length }
            ].map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-6 py-4 font-medium transition-all whitespace-nowrap relative ${
                  activeTab === tab.id
                    ? 'text-blue-600 bg-blue-50 border-b-2 border-blue-600'
                    : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
                }`}
              >
                <tab.icon className="w-5 h-5" />
                <span>{tab.label}</span>
                {tab.count !== null && tab.count > 0 && (
                  <span className="ml-1 px-2 py-0.5 bg-blue-100 text-blue-600 text-xs font-bold rounded-full">
                    {tab.count}
                  </span>
                )}
              </button>
            ))}
          </div>

          <div className="p-6">
            {/* Overview Tab */}
            {activeTab === 'overview' && (
              <div className="space-y-6 animate-in fade-in duration-300">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                  <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-6 border border-blue-200 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-blue-700 font-medium mb-1">Chẩn đoán</p>
                        <p className="text-3xl font-bold text-blue-900">{diagnoses.length}</p>
                        <p className="text-xs text-blue-600 mt-1">Tổng số lần khám</p>
                      </div>
                      <FileText className="w-12 h-12 text-blue-400 opacity-50" />
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl p-6 border border-green-200 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-green-700 font-medium mb-1">Lịch hẹn</p>
                        <p className="text-3xl font-bold text-green-900">{appointments.length}</p>
                        <p className="text-xs text-green-600 mt-1">Tổng cuộc hẹn</p>
                      </div>
                      <Calendar className="w-12 h-12 text-green-400 opacity-50" />
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-6 border border-purple-200 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-purple-700 font-medium mb-1">Đơn thuốc</p>
                        <p className="text-3xl font-bold text-purple-900">{prescriptions.length}</p>
                        <p className="text-xs text-purple-600 mt-1">Đã kê đơn</p>
                      </div>
                      <Pill className="w-12 h-12 text-purple-400 opacity-50" />
                    </div>
                  </div>

                  <div className="bg-gradient-to-br from-orange-50 to-orange-100 rounded-xl p-6 border border-orange-200 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-orange-700 font-medium mb-1">Xét nghiệm</p>
                        <p className="text-3xl font-bold text-orange-900">{labTests.length}</p>
                        <p className="text-xs text-orange-600 mt-1">Tổng số test</p>
                      </div>
                      <TestTube className="w-12 h-12 text-orange-400 opacity-50" />
                    </div>
                  </div>
                </div>

                {/* eKYC Checks */}
                {patient.ekyc_checks && (
                  <div className="bg-gradient-to-br from-gray-50 to-gray-100 rounded-xl p-6 border border-gray-200">
                    <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
                      <CheckCircle className="w-5 h-5 text-green-600" />
                      Kết quả xác thực eKYC
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                      {Object.entries(patient.ekyc_checks).map(([key, value]) => (
                        <div key={key} className="flex items-center gap-3 bg-white p-3 rounded-lg border border-gray-200">
                          {value ? (
                            <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0" />
                          ) : (
                            <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0" />
                          )}
                          <span className="text-sm text-gray-700 font-medium">
                            {key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Recent Activity */}
                <div className="bg-gradient-to-br from-indigo-50 to-indigo-100 rounded-xl p-6 border border-indigo-200">
                  <h3 className="font-semibold text-gray-800 mb-4 flex items-center gap-2">
                    <Clock className="w-5 h-5 text-indigo-600" />
                    Hoạt động gần đây
                  </h3>
                  <div className="space-y-3">
                    {[...diagnoses, ...appointments, ...prescriptions]
                      .sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
                      .slice(0, 5)
                      .map((item, idx) => (
                        <div key={idx} className="flex items-center gap-3 bg-white p-3 rounded-lg border border-gray-200">
                          <div className="w-10 h-10 bg-indigo-100 rounded-full flex items-center justify-center">
                            {'chief_complaint' in item ? <FileText className="w-5 h-5 text-indigo-600" /> :
                             'appointment_date' in item ? <Calendar className="w-5 h-5 text-indigo-600" /> :
                             <Pill className="w-5 h-5 text-indigo-600" />}
                          </div>
                          <div className="flex-1">
                            <p className="text-sm font-medium text-gray-800">
                              {'chief_complaint' in item ? 'Chẩn đoán' :
                               'appointment_date' in item ? 'Lịch hẹn' : 'Đơn thuốc'}
                            </p>
                            <p className="text-xs text-gray-600">
                              {new Date(item.created_at).toLocaleDateString('vi-VN', { 
                                year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
                              })}
                            </p>
                          </div>
                        </div>
                      ))}
                  </div>
                </div>
              </div>
            )}

            {/* Diagnoses Tab */}
            {activeTab === 'diagnoses' && (
              <div className="space-y-4 animate-in fade-in duration-300">
                {diagnoses.length === 0 ? (
                  <div className="text-center py-16">
                    <FileText className="w-20 h-20 mx-auto mb-4 text-gray-300" />
                    <p className="text-gray-500 text-lg">Chưa có chẩn đoán nào</p>
                    <p className="text-gray-400 text-sm mt-2">Các chẩn đoán sẽ hiển thị tại đây</p>
                  </div>
                ) : (
                  diagnoses.map((diagnosis, idx) => (
                    <div key={diagnosis.id} className="bg-gradient-to-br from-white to-gray-50 rounded-xl p-6 border border-gray-200 shadow-sm hover:shadow-md transition-all">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className={`px-3 py-1 rounded-full text-sm font-bold border ${getRiskBadge(diagnosis.risk_category)}`}>
                            {diagnosis.risk_category}
                          </div>
                          <span className="text-sm text-gray-500 flex items-center gap-1">
                            <Calendar className="w-4 h-4" />
                            {new Date(diagnosis.created_at).toLocaleDateString('vi-VN', { 
                              year: 'numeric', month: 'long', day: 'numeric'
                            })}
                          </span>
                        </div>
                        <span className="text-sm font-semibold text-blue-600 bg-blue-50 px-3 py-1 rounded-lg">
                          {diagnosis.suggested_department}
                        </span>
                      </div>

                      <div className="space-y-4">
                        <div>
                          <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Triệu chứng chính</p>
                          <p className="text-gray-800 font-medium">{diagnosis.chief_complaint}</p>
                        </div>

                        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                          <div className="bg-red-50 p-3 rounded-lg border border-red-100">
                            <div className="flex items-center gap-2 mb-1">
                              <Thermometer className="w-4 h-4 text-red-600" />
                              <p className="text-xs text-red-600 font-medium">Nhiệt độ</p>
                            </div>
                            <p className="text-lg font-bold text-red-700">{diagnosis.temperature}°C</p>
                          </div>

                          <div className="bg-blue-50 p-3 rounded-lg border border-blue-100">
                            <div className="flex items-center gap-2 mb-1">
                              <Heart className="w-4 h-4 text-blue-600" />
                              <p className="text-xs text-blue-600 font-medium">Huyết áp</p>
                            </div>
                            <p className="text-lg font-bold text-blue-700">{diagnosis.blood_pressure}</p>
                          </div>

                          <div className="bg-purple-50 p-3 rounded-lg border border-purple-100">
                            <div className="flex items-center gap-2 mb-1">
                              <Activity className="w-4 h-4 text-purple-600" />
                              <p className="text-xs text-purple-600 font-medium">Nhịp tim</p>
                            </div>
                            <p className="text-lg font-bold text-purple-700">{diagnosis.heart_rate} bpm</p>
                          </div>

                          <div className="bg-green-50 p-3 rounded-lg border border-green-100">
                            <div className="flex items-center gap-2 mb-1">
                              <Wind className="w-4 h-4 text-green-600" />
                              <p className="text-xs text-green-600 font-medium">SpO2</p>
                            </div>
                            <p className="text-lg font-bold text-green-700">{diagnosis.oxygen_saturation}%</p>
                          </div>
                        </div>

                        {diagnosis.risk_factors && diagnosis.risk_factors.length > 0 && (
                          <div>
                            <p className="text-xs text-gray-500 font-semibold uppercase mb-2">Yếu tố nguy cơ</p>
                            <div className="flex flex-wrap gap-2">
                              {diagnosis.risk_factors.map((factor, idx) => (
                                <span key={idx} className="px-3 py-1 bg-red-50 text-red-700 text-sm font-medium rounded-full border border-red-200">
                                  {factor}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {diagnosis.recommended_actions && diagnosis.recommended_actions.length > 0 && (
                          <div>
                            <p className="text-xs text-gray-500 font-semibold uppercase mb-2">Khuyến nghị</p>
                            <ul className="space-y-1">
                              {diagnosis.recommended_actions.map((action, idx) => (
                                <li key={idx} className="text-sm text-gray-700 flex items-start gap-2">
                                  <CheckCircle className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                                  <span>{action}</span>
                                </li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Symptom Checks Tab */}
            {activeTab === 'symptom-checks' && (
              <div className="space-y-4 animate-in fade-in duration-300">
                {symptomAnalyses.length === 0 ? (
                  <div className="text-center py-16">
                    <Activity className="w-20 h-20 mx-auto mb-4 text-gray-300" />
                    <p className="text-gray-500 text-lg">Chưa có lịch sử kiểm tra triệu chứng</p>
                    <p className="text-gray-400 text-sm mt-2">Bệnh nhân chưa sử dụng Symptom Checker</p>
                  </div>
                ) : (
                  symptomAnalyses.map((analysis, idx) => (
                    <div key={analysis.id} className="bg-gradient-to-br from-white to-purple-50 rounded-xl p-6 border border-purple-200 shadow-sm hover:shadow-md transition-all">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-center gap-3">
                          <div className={`px-3 py-1 rounded-full text-sm font-bold border ${getPriorityBadge(analysis.priority)}`}>
                            {analysis.priority.toUpperCase()}
                          </div>
                          <span className="text-sm text-gray-500 flex items-center gap-1">
                            <Clock className="w-4 h-4" />
                            {new Date(analysis.created_at).toLocaleDateString('vi-VN')}
                          </span>
                        </div>
                        <span className="text-sm font-semibold text-purple-600 bg-purple-50 px-3 py-1 rounded-lg">
                          {analysis.suggested_specialty}
                        </span>
                      </div>

                      <div className="space-y-3">
                        <div>
                          <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Triệu chứng</p>
                          <div className="flex flex-wrap gap-2">
                            {analysis.symptoms.map((symptom: string, idx: number) => (
                              <span key={idx} className="px-3 py-1 bg-purple-100 text-purple-700 text-sm rounded-full border border-purple-200">
                                {symptom}
                              </span>
                            ))}
                          </div>
                        </div>

                        {analysis.additional_info && (
                          <div>
                            <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Thông tin thêm</p>
                            <p className="text-sm text-gray-700">{analysis.additional_info}</p>
                          </div>
                        )}

                        {analysis.ai_suggestion && (
                          <div className="bg-blue-50 p-3 rounded-lg border border-blue-200">
                            <p className="text-xs text-blue-600 font-semibold uppercase mb-1">Gợi ý từ AI</p>
                            <p className="text-sm text-blue-800">{analysis.ai_suggestion}</p>
                          </div>
                        )}

                        <div className="flex items-center justify-between pt-2 border-t border-gray-200">
                          <span className="text-xs text-gray-500">
                            Độ tin cậy: <span className="font-bold text-gray-700">{(analysis.confidence * 100).toFixed(0)}%</span>
                          </span>
                          <span className={`text-xs px-2 py-1 rounded ${analysis.status === 'completed' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                            {analysis.status === 'completed' ? 'Đã khám' : 'Chờ đặt lịch'}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Appointments Tab */}
            {activeTab === 'appointments' && (
              <div className="space-y-3 animate-in fade-in duration-300">
                {appointments.length === 0 ? (
                  <div className="text-center py-16">
                    <Calendar className="w-20 h-20 mx-auto mb-4 text-gray-300" />
                    <p className="text-gray-500 text-lg">Chưa có lịch hẹn nào</p>
                    <p className="text-gray-400 text-sm mt-2">Lịch hẹn của bệnh nhân sẽ hiển thị tại đây</p>
                  </div>
                ) : (
                  appointments.map(apt => (
                    <div key={apt.id} className="bg-gradient-to-br from-white to-blue-50 rounded-xl p-5 border border-blue-200 shadow-sm hover:shadow-md transition-all flex items-center justify-between">
                      <div className="flex items-start gap-4">
                        <div className="w-12 h-12 bg-blue-100 rounded-xl flex items-center justify-center">
                          <Calendar className="w-6 h-6 text-blue-600" />
                        </div>
                        <div>
                          <p className="font-semibold text-gray-800 mb-1">{apt.department}</p>
                          <p className="text-sm text-gray-600 flex items-center gap-2">
                            <Clock className="w-4 h-4" />
                            {new Date(apt.appointment_date).toLocaleDateString('vi-VN', { 
                              weekday: 'long', year: 'numeric', month: 'long', day: 'numeric'
                            })} - {apt.appointment_time}
                          </p>
                          {apt.reason && (
                            <p className="text-sm text-gray-500 mt-2 flex items-start gap-1">
                              <FileText className="w-4 h-4 mt-0.5" />
                              <span>{apt.reason}</span>
                            </p>
                          )}
                          <div className="flex items-center gap-2 mt-2">
                            <span className={`px-2 py-1 rounded text-xs font-medium border ${getPriorityBadge(apt.priority)}`}>
                              {apt.priority === 'emergency' ? 'Khẩn cấp' : apt.priority === 'high' ? 'Ưu tiên' : 'Bình thường'}
                            </span>
                          </div>
                        </div>
                      </div>
                      <div>
                        <span className={`px-4 py-2 rounded-lg text-sm font-semibold border ${getStatusBadge(apt.status)}`}>
                          {apt.status === 'completed' ? 'Hoàn thành' :
                           apt.status === 'cancelled' ? 'Đã hủy' :
                           apt.status === 'scheduled' ? 'Đã đặt' : 'Chờ xác nhận'}
                        </span>
                      </div>
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Prescriptions Tab */}
            {activeTab === 'prescriptions' && (
              <div className="space-y-4 animate-in fade-in duration-300">
                {prescriptions.length === 0 ? (
                  <div className="text-center py-16">
                    <Pill className="w-20 h-20 mx-auto mb-4 text-gray-300" />
                    <p className="text-gray-500 text-lg">Chưa có đơn thuốc nào</p>
                    <p className="text-gray-400 text-sm mt-2">Đơn thuốc được kê sẽ hiển thị tại đây</p>
                  </div>
                ) : (
                  prescriptions.map(prescription => (
                    <div key={prescription.id} className="bg-gradient-to-br from-white to-green-50 rounded-xl p-6 border border-green-200 shadow-sm hover:shadow-md transition-all">
                      <div className="flex items-start justify-between mb-4">
                        <div>
                          <p className="font-semibold text-gray-800 mb-1">
                            Đơn thuốc #{prescription.prescription_number}
                          </p>
                          <p className="text-sm text-gray-500">
                            {new Date(prescription.prescription_date || prescription.created_at).toLocaleDateString('vi-VN')}
                          </p>
                        </div>
                        <span className={`px-3 py-1 rounded-lg text-sm font-semibold border ${getStatusBadge(prescription.status)}`}>
                          {prescription.status === 'active' ? 'Đang sử dụng' : 'Đã kết thúc'}
                        </span>
                      </div>

                      {prescription.diagnosis_text && (
                        <div className="mb-4">
                          <p className="text-xs text-gray-500 font-semibold uppercase mb-1">Chẩn đoán</p>
                          <p className="text-sm text-gray-700">{prescription.diagnosis_text}</p>
                        </div>
                      )}

                      {prescription.medications && prescription.medications.length > 0 && (
                        <div>
                          <p className="text-xs text-gray-500 font-semibold uppercase mb-2">Thuốc kê đơn</p>
                          <div className="space-y-2">
                            {prescription.medications.map((med: any, idx: number) => (
                              <div key={idx} className="bg-white p-3 rounded-lg border border-gray-200 flex items-start gap-3">
                                <div className="w-8 h-8 bg-green-100 rounded-lg flex items-center justify-center flex-shrink-0">
                                  <Pill className="w-4 h-4 text-green-600" />
                                </div>
                                <div className="flex-1">
                                  <p className="font-medium text-gray-800">{med.name || med.medication_name}</p>
                                  <p className="text-sm text-gray-600 mt-1">
                                    {med.dosage} - {med.frequency} - {med.duration}
                                  </p>
                                  {med.instructions && (
                                    <p className="text-xs text-gray-500 mt-1">{med.instructions}</p>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  ))
                )}
              </div>
            )}

            {/* Lab Tests Tab */}
            {activeTab === 'lab-tests' && (
              <div className="space-y-4 animate-in fade-in duration-300">
                {labTests.length === 0 ? (
                  <div className="text-center py-16">
                    <TestTube className="w-20 h-20 mx-auto mb-4 text-gray-300" />
                    <p className="text-gray-500 text-lg">Chưa có xét nghiệm nào</p>
                    <p className="text-gray-400 text-sm mt-2">Kết quả xét nghiệm sẽ hiển thị tại đây</p>
                  </div>
                ) : (
                  labTests.map(test => (
                    <div key={test.id} className="bg-gradient-to-br from-white to-orange-50 rounded-xl p-6 border border-orange-200 shadow-sm hover:shadow-md transition-all">
                      <div className="flex items-start justify-between mb-4">
                        <div className="flex items-start gap-3">
                          <div className="w-12 h-12 bg-orange-100 rounded-xl flex items-center justify-center">
                            <TestTube className="w-6 h-6 text-orange-600" />
                          </div>
                          <div>
                            <p className="font-semibold text-gray-800 mb-1">{test.test_name}</p>
                            <p className="text-sm text-gray-600">{test.test_type}</p>
                            <p className="text-xs text-gray-500 mt-1">
                              Mã: {test.test_number}
                            </p>
                          </div>
                        </div>
                        <span className={`px-3 py-1 rounded-lg text-sm font-semibold border ${getStatusBadge(test.status)}`}>
                          {test.status === 'completed' ? 'Hoàn thành' :
                           test.status === 'pending' ? 'Chờ kết quả' :
                           test.status === 'in_progress' ? 'Đang xử lý' : 'Chờ xác nhận'}
                        </span>
                      </div>

                      <div className="text-sm text-gray-600">
                        <p>Ngày yêu cầu: {new Date(test.order_date).toLocaleDateString('vi-VN')}</p>
                        {test.result && (
                          <div className="mt-3 p-3 bg-blue-50 rounded-lg border border-blue-200">
                            <p className="text-xs text-blue-600 font-semibold uppercase mb-1">Kết quả</p>
                            <p className="text-sm text-blue-800">{JSON.stringify(test.result)}</p>
                          </div>
                        )}
                      </div>

                      {test.status === 'completed' && (
                        <div className="mt-4 flex gap-2">
                          <button className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm">
                            <Eye className="w-4 h-4" />
                            Xem chi tiết
                          </button>
                          <button className="flex items-center gap-2 px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors text-sm">
                            <Download className="w-4 h-4" />
                            Tải về
                          </button>
                        </div>
                      )}
                    </div>
                  ))
                )}
              </div>
            )}
          </div>
        </div>

        {/* Quick Actions */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            onClick={() => navigate(`/appointments/create?patient_id=${patientId}`)}
            className="flex items-center justify-center gap-2 bg-blue-600 text-white px-6 py-4 rounded-xl hover:bg-blue-700 transition-all shadow-lg hover:shadow-xl font-medium"
          >
            <Plus className="w-5 h-5" />
            Đặt lịch hẹn mới
          </button>
          
          <button
            onClick={() => navigate(`/prescriptions/create?patient_id=${patientId}`)}
            className="flex items-center justify-center gap-2 bg-green-600 text-white px-6 py-4 rounded-xl hover:bg-green-700 transition-all shadow-lg hover:shadow-xl font-medium"
          >
            <Plus className="w-5 h-5" />
            Kê đơn thuốc
          </button>
          
            {/* <button
                      onClick={generateQRCode}
                      className="flex items-center justify-center gap-2 bg-purple-600 text-white px-6 py-4 rounded-xl hover:bg-purple-700 transition-all shadow-lg hover:shadow-xl font-medium"
                    >
                      <QrCode className="w-5 h-5" />
                      Tạo mã QR
                    </button> */}
                    
                    <button
                      onClick={exportPatientRecord}
                      className="flex items-center justify-center gap-2 bg-gray-600 text-white px-6 py-4 rounded-xl hover:bg-gray-700 transition-all shadow-lg hover:shadow-xl font-medium"
                    >
                      <FileDown className="w-5 h-5" />
                      Xuất PDF
                    </button>
        </div>
      </div>
    </div>
  );
}