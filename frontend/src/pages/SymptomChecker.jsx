import React, { useState } from 'react';
import { Activity, AlertCircle, CheckCircle, TrendingUp, ArrowLeft, QrCode, FileDown } from 'lucide-react';

export default function SymptomChecker() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [showQR, setShowQR] = useState(false);
  const [qrDataURL, setQrDataURL] = useState('');
  
  // Get patientId from URL or use demo
  const urlParams = new URLSearchParams(window.location.search);
  const patientId = urlParams.get('patientId') || 'P0001';
  
  const [formData, setFormData] = useState({
    chief_complaint: '',
    symptoms: [],
    symptom_duration: '',
    symptom_severity: 'Mild',
    temperature: '37.0',
    blood_pressure_systolic: '120',
    blood_pressure_diastolic: '80',
    heart_rate: '80',
    oxygen_saturation: '98',
    respiratory_rate: '16',
    weight: '',
    height: ''
  });

  const commonSymptoms = [
    'Sốt', 'Ho', 'Đau đầu', 'Đau họng', 'Chảy nước mũi',
    'Đau ngực', 'Khó thở', 'Đau bụng', 'Nôn mửa', 'Tiêu chảy',
    'Đau cơ', 'Mệt mỏi', 'Chóng mặt', 'Mất ngủ'
  ];

  const toggleSymptom = (symptom) => {
    setFormData(prev => ({
      ...prev,
      symptoms: prev.symptoms.includes(symptom)
        ? prev.symptoms.filter(s => s !== symptom)
        : [...prev.symptoms, symptom]
    }));
  };

  const handleAnalyze = async () => {
    setLoading(true);
    setError('');
    
    try {
      const payload = {
        patient_id: patientId,
        symptoms: formData.symptoms.join(', '),
        chief_complaint: formData.chief_complaint,
        symptom_duration: formData.symptom_duration || 'Days',
        symptom_severity: formData.symptom_severity,
        temperature: parseFloat(formData.temperature) || 37.0,
        blood_pressure_systolic: parseInt(formData.blood_pressure_systolic) || 120,
        blood_pressure_diastolic: parseInt(formData.blood_pressure_diastolic) || 80,
        heart_rate: parseInt(formData.heart_rate) || 80,
        oxygen_saturation: parseFloat(formData.oxygen_saturation) || 98.0,
        respiratory_rate: parseInt(formData.respiratory_rate) || 16,
        weight: formData.weight ? parseFloat(formData.weight) : null,
        height: formData.height ? parseFloat(formData.height) : null
      };

      console.log('Sending payload:', payload);

      const res = await fetch('http://localhost:8000/api/diagnosis', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      if (!res.ok) {
        const errorData = await res.json();
        console.error('API Error:', errorData);
        throw new Error(errorData.detail || 'Failed to analyze symptoms');
      }

      const data = await res.json();
      setResult(data.diagnosis);
      setStep(3);
    } catch (err) {
      console.error('Error:', err);
      setError(err.message || 'Có lỗi xảy ra. Vui lòng thử lại!');
    } finally {
      setLoading(false);
    }
  };

  const generateQRCode = () => {
    if (!result) return;
    
    const diagnosisData = {
      patient_id: patientId,
      date: new Date().toISOString(),
      symptoms: formData.symptoms,
      chief_complaint: formData.chief_complaint,
      risk_score: result.risk_score,
      risk_category: result.risk_category,
      suggested_department: result.suggested_department,
      bmi: result.bmi,
      bmi_category: result.bmi_category,
      vital_signs: {
        temperature: formData.temperature,
        heart_rate: formData.heart_rate,
        blood_pressure: `${formData.blood_pressure_systolic}/${formData.blood_pressure_diastolic}`,
        oxygen_saturation: formData.oxygen_saturation,
        respiratory_rate: formData.respiratory_rate
      },
      recommended_actions: result.recommended_actions
    };
    
    const qrText = JSON.stringify(diagnosisData);
    const qrSize = 300;
    const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=${qrSize}x${qrSize}&data=${encodeURIComponent(qrText)}`;
    
    setQrDataURL(qrUrl);
    setShowQR(true);
  };

  const exportToPDF = () => {
    if (!result) return;
    
    // Tạo nội dung HTML cho PDF
    const pdfContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <meta charset="UTF-8">
        <title>Kết quả chẩn đoán - ${patientId}</title>
        <style>
          body { font-family: Arial, sans-serif; padding: 40px; line-height: 1.6; }
          .header { text-align: center; margin-bottom: 30px; border-bottom: 3px solid #2563eb; padding-bottom: 20px; }
          .header h1 { color: #1e40af; margin: 0; font-size: 28px; }
          .header p { color: #6b7280; margin: 5px 0; }
          .section { margin: 25px 0; padding: 20px; background: #f9fafb; border-radius: 8px; }
          .section h2 { color: #1e40af; border-bottom: 2px solid #3b82f6; padding-bottom: 10px; margin-top: 0; }
          .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin: 15px 0; }
          .info-item { padding: 10px; background: white; border-radius: 6px; }
          .info-item label { font-weight: bold; color: #374151; display: block; margin-bottom: 5px; }
          .info-item value { color: #1f2937; font-size: 16px; }
          .risk-high { color: #dc2626; font-weight: bold; }
          .risk-moderate { color: #d97706; font-weight: bold; }
          .risk-low { color: #059669; font-weight: bold; }
          .symptoms-list { display: flex; flex-wrap: wrap; gap: 10px; margin: 10px 0; }
          .symptom-tag { background: #dbeafe; color: #1e40af; padding: 8px 15px; border-radius: 20px; font-size: 14px; }
          .actions-list { list-style: none; padding: 0; }
          .actions-list li { padding: 10px; margin: 8px 0; background: white; border-left: 4px solid #10b981; border-radius: 4px; }
          .footer { margin-top: 40px; text-align: center; color: #6b7280; font-size: 12px; border-top: 2px solid #e5e7eb; padding-top: 20px; }
          @media print { body { padding: 20px; } }
        </style>
      </head>
      <body>
        <div class="header">
          <h1>🏥 KẾT QUẢ CHẨN ĐOÁN SƠ BỘ</h1>
          <p><strong>Mã bệnh nhân:</strong> ${patientId}</p>
          <p><strong>Ngày khám:</strong> ${new Date().toLocaleDateString('vi-VN', { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
          })}</p>
        </div>

        <div class="section">
          <h2>📋 Thông tin triệu chứng</h2>
          <div class="info-item">
            <label>Triệu chứng chính:</label>
            <value>${formData.chief_complaint}</value>
          </div>
          <div style="margin-top: 15px;">
            <label style="font-weight: bold; color: #374151;">Các triệu chứng khác:</label>
            <div class="symptoms-list">
              ${formData.symptoms.map(s => `<span class="symptom-tag">${s}</span>`).join('')}
            </div>
          </div>
          <div class="info-grid" style="margin-top: 15px;">
            <div class="info-item">
              <label>Thời gian:</label>
              <value>${formData.symptom_duration === 'Hours' ? 'Vài giờ' : 
                       formData.symptom_duration === 'Days' ? 'Vài ngày' :
                       formData.symptom_duration === 'Weeks' ? 'Vài tuần' : 'Vài tháng'}</value>
            </div>
            <div class="info-item">
              <label>Mức độ nghiêm trọng:</label>
              <value>${formData.symptom_severity === 'Mild' ? 'Nhẹ' :
                       formData.symptom_severity === 'Moderate' ? 'Trung bình' : 'Nặng'}</value>
            </div>
          </div>
        </div>

        <div class="section">
          <h2>🩺 Các chỉ số sinh hiệu</h2>
          <div class="info-grid">
            <div class="info-item">
              <label>Nhiệt độ:</label>
              <value>${formData.temperature}°C</value>
            </div>
            <div class="info-item">
              <label>Nhịp tim:</label>
              <value>${formData.heart_rate} bpm</value>
            </div>
            <div class="info-item">
              <label>Huyết áp:</label>
              <value>${formData.blood_pressure_systolic}/${formData.blood_pressure_diastolic} mmHg</value>
            </div>
            <div class="info-item">
              <label>SpO2:</label>
              <value>${formData.oxygen_saturation}%</value>
            </div>
            <div class="info-item">
              <label>Nhịp thở:</label>
              <value>${formData.respiratory_rate} lần/phút</value>
            </div>
            ${formData.weight ? `
            <div class="info-item">
              <label>Cân nặng:</label>
              <value>${formData.weight} kg</value>
            </div>` : ''}
            ${formData.height ? `
            <div class="info-item">
              <label>Chiều cao:</label>
              <value>${formData.height} cm</value>
            </div>` : ''}
            ${result.bmi ? `
            <div class="info-item">
              <label>BMI:</label>
              <value>${result.bmi} (${result.bmi_category})</value>
            </div>` : ''}
          </div>
        </div>

        <div class="section">
          <h2>⚠️ Đánh giá rủi ro</h2>
          <div class="info-grid">
            <div class="info-item">
              <label>Điểm rủi ro:</label>
              <value style="font-size: 24px; font-weight: bold;">${result.risk_score}/100</value>
            </div>
            <div class="info-item">
              <label>Mức độ rủi ro:</label>
              <value class="${result.risk_category === 'HIGH' ? 'risk-high' : 
                             result.risk_category === 'MODERATE' ? 'risk-moderate' : 'risk-low'}" 
                     style="font-size: 24px;">
                ${result.risk_category === 'HIGH' ? '⚠️ CAO' :
                  result.risk_category === 'MODERATE' ? '⚡ TRUNG BÌNH' : '✅ THẤP'}
              </value>
            </div>
          </div>
          ${result.risk_factors && result.risk_factors.length > 0 ? `
          <div style="margin-top: 15px;">
            <label style="font-weight: bold; color: #374151;">Các yếu tố rủi ro:</label>
            <div class="symptoms-list">
              ${result.risk_factors.map(f => `<span class="symptom-tag" style="background: #fee2e2; color: #991b1b;">${f}</span>`).join('')}
            </div>
          </div>` : ''}
        </div>

        <div class="section">
          <h2>🏥 Khoa khám đề xuất</h2>
          <div class="info-item">
            <value style="font-size: 20px; font-weight: bold; color: #2563eb;">${result.suggested_department}</value>
          </div>
        </div>

        <div class="section">
          <h2>💊 Khuyến nghị điều trị</h2>
          <ul class="actions-list">
            ${result.recommended_actions.map(action => `<li>✓ ${action}</li>`).join('')}
          </ul>
        </div>

        <div class="footer">
          <p><strong>Lưu ý:</strong> Đây là kết quả chẩn đoán sơ bộ bằng hệ thống AI. 
          Vui lòng đến gặp bác sĩ để được khám và tư vấn chính xác.</p>
          <p>Tài liệu được tạo tự động bởi Hệ thống Chẩn đoán Thông minh</p>
          <p>© ${new Date().getFullYear()} - Bản quyền thuộc về Bệnh viện</p>
        </div>
      </body>
      </html>
    `;

    // Tạo Blob và tải xuống
    const blob = new Blob([pdfContent], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Ket-qua-chan-doan-${patientId}-${new Date().getTime()}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    // Mở trong tab mới để người dùng có thể in thành PDF
    const printWindow = window.open('', '_blank');
    printWindow.document.write(pdfContent);
    printWindow.document.close();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-50">
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-2xl mx-auto">
          {/* Header */}
          <div className="text-center mb-12">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              Chẩn đoán sơ bộ
            </h1>
            <p className="text-gray-600">
              Hãy cho chúng tôi biết triệu chứng của bạn để được tư vấn tốt hơn
            </p>
            <p className="text-sm text-gray-500 mt-2">
              Patient ID: {patientId}
            </p>
          </div>

          {/* Progress */}
          <div className="flex justify-between mb-12">
            {[1, 2, 3].map(s => (
              <div key={s} className="flex-1 flex flex-col items-center">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold ${
                  step >= s ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-600'
                }`}>
                  {s}
                </div>
                <p className="text-sm mt-2 font-medium">
                  {['Triệu chứng', 'Sinh hiệu', 'Kết quả'][s-1]}
                </p>
              </div>
            ))}
          </div>

          {/* Error Alert */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
              <p className="text-red-800 font-medium">Lỗi</p>
              <p className="text-red-600 text-sm mt-1">{error}</p>
            </div>
          )}

          <div className="bg-white rounded-xl shadow-lg p-8">
            {step === 1 && (
              <>
                <h2 className="text-2xl font-bold mb-6">Mô tả triệu chứng của bạn</h2>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Triệu chứng chính <span className="text-red-500">*</span>
                    </label>
                    <input
                      type="text"
                      value={formData.chief_complaint}
                      onChange={e => setFormData({...formData, chief_complaint: e.target.value})}
                      placeholder="VD: Đau ngực và khó thở"
                      className="w-full p-3 border rounded-lg focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Các triệu chứng khác <span className="text-red-500">*</span>
                    </label>
                    <div className="grid grid-cols-2 gap-2">
                      {commonSymptoms.map(sym => (
                        <button
                          key={sym}
                          onClick={() => toggleSymptom(sym)}
                          className={`p-3 rounded-lg border transition-colors ${
                            formData.symptoms.includes(sym)
                              ? 'bg-blue-600 text-white border-blue-600'
                              : 'bg-white hover:bg-gray-50 border-gray-300'
                          }`}
                        >
                          {sym}
                        </button>
                      ))}
                    </div>
                    <p className="text-xs text-gray-500 mt-2">
                      Đã chọn: {formData.symptoms.length} triệu chứng
                    </p>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium mb-2">
                        Thời gian
                      </label>
                      <select
                        value={formData.symptom_duration}
                        onChange={e => setFormData({...formData, symptom_duration: e.target.value})}
                        className="w-full p-3 border rounded-lg"
                      >
                        <option value="">Chọn</option>
                        <option value="Hours">Vài giờ</option>
                        <option value="Days">Vài ngày</option>
                        <option value="Weeks">Vài tuần</option>
                        <option value="Months">Vài tháng</option>
                      </select>
                    </div>
                    <div>
                      <label className="block text-sm font-medium mb-2">
                        Mức độ
                      </label>
                      <select
                        value={formData.symptom_severity}
                        onChange={e => setFormData({...formData, symptom_severity: e.target.value})}
                        className="w-full p-3 border rounded-lg"
                      >
                        <option value="Mild">Nhẹ</option>
                        <option value="Moderate">Trung bình</option>
                        <option value="Severe">Nặng</option>
                      </select>
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => setStep(2)}
                  disabled={!formData.chief_complaint || formData.symptoms.length === 0}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg mt-8 disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors font-medium"
                >
                  Tiếp theo: Sinh hiệu
                </button>
              </>
            )}

            {step === 2 && (
              <>
                <div className="flex items-center gap-3 mb-6">
                  <button
                    onClick={() => setStep(1)}
                    className="p-2 hover:bg-gray-100 rounded-lg"
                  >
                    <ArrowLeft className="w-5 h-5" />
                  </button>
                  <h2 className="text-2xl font-bold">Các chỉ số sinh hiệu</h2>
                </div>
                
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Nhiệt độ (°C)
                    </label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.temperature}
                      onChange={e => setFormData({...formData, temperature: e.target.value})}
                      placeholder="37.0"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Nhịp tim (bpm)
                    </label>
                    <input
                      type="number"
                      value={formData.heart_rate}
                      onChange={e => setFormData({...formData, heart_rate: e.target.value})}
                      placeholder="80"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Huyết áp tâm thu (mmHg)
                    </label>
                    <input
                      type="number"
                      value={formData.blood_pressure_systolic}
                      onChange={e => setFormData({...formData, blood_pressure_systolic: e.target.value})}
                      placeholder="120"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>
                  
                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Huyết áp tâm trương (mmHg)
                    </label>
                    <input
                      type="number"
                      value={formData.blood_pressure_diastolic}
                      onChange={e => setFormData({...formData, blood_pressure_diastolic: e.target.value})}
                      placeholder="80"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      SpO2 (%)
                    </label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.oxygen_saturation}
                      onChange={e => setFormData({...formData, oxygen_saturation: e.target.value})}
                      placeholder="98"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Nhịp thở (lần/phút)
                    </label>
                    <input
                      type="number"
                      value={formData.respiratory_rate}
                      onChange={e => setFormData({...formData, respiratory_rate: e.target.value})}
                      placeholder="16"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Cân nặng (kg) - Tùy chọn
                    </label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.weight}
                      onChange={e => setFormData({...formData, weight: e.target.value})}
                      placeholder="70"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium mb-2">
                      Chiều cao (cm) - Tùy chọn
                    </label>
                    <input
                      type="number"
                      step="0.1"
                      value={formData.height}
                      onChange={e => setFormData({...formData, height: e.target.value})}
                      placeholder="170"
                      className="w-full p-3 border rounded-lg"
                    />
                  </div>
                </div>

                <button
                  onClick={handleAnalyze}
                  disabled={loading}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg mt-8 disabled:bg-gray-400 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors font-medium"
                >
                  {loading ? (
                    <span className="flex items-center justify-center gap-2">
                      <span className="animate-spin">⚙️</span>
                      Đang phân tích...
                    </span>
                  ) : 'Phân tích triệu chứng'}
                </button>
              </>
            )}

            {step === 3 && result && (
              <>
                <h2 className="text-2xl font-bold mb-6">Kết quả phân tích</h2>
                
                <div className="space-y-6">
                  {/* Risk Assessment */}
                  <div className="p-6 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <TrendingUp className="w-6 h-6 text-blue-600" />
                      Đánh giá rủi ro
                    </h3>
                    <div className="grid grid-cols-2 gap-4">
                      <div>
                        <p className="text-sm text-gray-600">Điểm rủi ro</p>
                        <p className="text-3xl font-bold text-gray-900">{result.risk_score}/100</p>
                      </div>
                      <div>
                        <p className="text-sm text-gray-600">Mức độ</p>
                        <p className={`text-3xl font-bold ${
                          result.risk_category === 'HIGH' ? 'text-red-600' :
                          result.risk_category === 'MODERATE' ? 'text-yellow-600' :
                          'text-green-600'
                        }`}>
                          {result.risk_category === 'HIGH' ? 'CAO' :
                           result.risk_category === 'MODERATE' ? 'TRUNG BÌNH' : 'THẤP'}
                        </p>
                      </div>
                    </div>
                    {result.risk_factors && result.risk_factors.length > 0 && (
                      <div className="mt-4">
                        <p className="text-sm font-medium text-gray-700 mb-2">Yếu tố rủi ro:</p>
                        <div className="flex flex-wrap gap-2">
                          {result.risk_factors.map((factor, idx) => (
                            <span key={idx} className="px-3 py-1 bg-white rounded-full text-sm border border-gray-200">
                              {factor}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* BMI if available */}
                  {result.bmi && (
                    <div className="p-6 bg-gray-50 rounded-lg">
                      <h3 className="text-xl font-bold mb-2">Chỉ số BMI</h3>
                      <p className="text-2xl font-bold text-gray-900">
                        {result.bmi} <span className="text-sm font-normal text-gray-600">({result.bmi_category})</span>
                      </p>
                    </div>
                  )}

                  {/* Suggested Department */}
                  <div className="p-6 bg-gray-50 rounded-lg">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <Activity className="w-6 h-6 text-blue-600" />
                      Khoa khám đề xuất
                    </h3>
                    <p className="text-2xl font-bold text-blue-600">{result.suggested_department}</p>
                  </div>

                  {/* Recommended Actions */}
                  <div className="p-6 bg-gray-50 rounded-lg">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <AlertCircle className="w-6 h-6 text-blue-600" />
                      Khuyến nghị
                    </h3>
                    <ul className="space-y-2">
                      {result.recommended_actions.map((action, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <CheckCircle className="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" />
                          <span className="text-gray-700">{action}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="flex gap-4 mt-8">
                  <button
                    onClick={() => window.location.href = '/dashboard'}
                    className="flex-1 bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
                  >
                    Xem bảng điều khiển
                  </button>
                  <button
                    onClick={generateQRCode}
                    className="flex-1 bg-purple-600 text-white py-3 rounded-lg hover:bg-purple-700 transition-colors font-medium flex items-center justify-center gap-2"
                  >
                    <QrCode className="w-5 h-5" />
                    Tạo mã QR
                  </button>
                  <button
                    onClick={exportToPDF}
                    className="flex-1 bg-green-600 text-white py-3 rounded-lg hover:bg-green-700 transition-colors font-medium flex items-center justify-center gap-2"
                  >
                    <FileDown className="w-5 h-5" />
                    Xuất PDF
                  </button>
                </div>
              </>
            )}
          </div>

          {/* QR Code Modal */}
          {showQR && (
            <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50" onClick={() => setShowQR(false)}>
              <div className="bg-white rounded-xl shadow-2xl p-8 max-w-md w-full" onClick={(e) => e.stopPropagation()}>
                <div className="text-center">
                  <h3 className="text-2xl font-bold mb-4">Mã QR Kết quả chẩn đoán</h3>
                  <p className="text-gray-600 mb-6">Quét mã QR để xem thông tin chi tiết</p>
                  
                  <div className="bg-white p-4 rounded-lg inline-block border-4 border-gray-100">
                    <img 
                      src={qrDataURL} 
                      alt="QR Code" 
                      className="w-64 h-64"
                    />
                  </div>
                  
                  <div className="mt-6 space-y-2">
                    <p className="text-sm text-gray-600">Mã bệnh nhân: <span className="font-semibold">{patientId}</span></p>
                    <p className="text-sm text-gray-600">Ngày: <span className="font-semibold">{new Date().toLocaleDateString('vi-VN')}</span></p>
                    <p className="text-sm text-gray-600">Khoa: <span className="font-semibold">{result.suggested_department}</span></p>
                    <p className="text-sm text-gray-600">Rủi ro: <span className={`font-semibold ${
                      result.risk_category === 'HIGH' ? 'text-red-600' :
                      result.risk_category === 'MODERATE' ? 'text-yellow-600' :
                      'text-green-600'
                    }`}>
                      {result.risk_category === 'HIGH' ? 'CAO' :
                       result.risk_category === 'MODERATE' ? 'TRUNG BÌNH' : 'THẤP'}
                    </span></p>
                  </div>
                  
                  <div className="flex gap-3 mt-6">
                    <a
                      href={qrDataURL}
                      download={`diagnosis-qr-${patientId}-${new Date().getTime()}.png`}
                      className="flex-1 bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
                    >
                      Tải xuống
                    </a>
                    <button
                      onClick={() => setShowQR(false)}
                      className="flex-1 bg-gray-200 text-gray-800 py-3 rounded-lg hover:bg-gray-300 transition-colors font-medium"
                    >
                      Đóng
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>


    </div>
  );
}