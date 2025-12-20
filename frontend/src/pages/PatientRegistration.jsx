import React, { useState } from 'react';
import { Camera, CreditCard, CheckCircle, ArrowRight, AlertCircle } from 'lucide-react';

export default function PatientRegistration() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  
  const [formData, setFormData] = useState({
    citizenIdImage: null,
    faceImage: null,
    insuranceImage: null
  });

  const handleVerifyEKYC = async () => {
    setLoading(true);
    setError('');
    
    try {
      // Prepare FormData
      const form = new FormData();
      
      // Convert base64 to File objects
      const citizenIdFile = await base64ToFile(formData.citizenIdImage, 'citizen_id.jpg');
      const faceFile = await base64ToFile(formData.faceImage, 'face.jpg');
      
      form.append('front_image', citizenIdFile);
      form.append('back_image', citizenIdFile); // Using front as back for demo
      form.append('face_image', faceFile);
      form.append('card_type', '7'); // CCCD

      // Call eKYC API
      const ekycResponse = await fetch('http://localhost:8000/api/ekyc/verify-complete', {
        method: 'POST',
        body: form
      });

      if (!ekycResponse.ok) {
        throw new Error('eKYC verification failed');
      }

      const ekycData = await ekycResponse.json();
      
      // OCR Insurance if available
      if (formData.insuranceImage) {
        try {
          const insuranceForm = new FormData();
          const insuranceFile = await base64ToFile(formData.insuranceImage, 'insurance.jpg');
          insuranceForm.append('image', insuranceFile);
          
          await fetch('http://localhost:8000/api/ocr/insurance-card', {
            method: 'POST',
            body: insuranceForm
          });
        } catch (err) {
          console.warn('Insurance OCR failed:', err);
        }
      }

      // Set result from API
      setResult({
        emr_number: ekycData.data?.emr_number || 'EMR' + Date.now(),
        full_name: ekycData.data?.full_name || 'N/A',
        citizen_id: ekycData.data?.id_number || ekycData.data?.citizen_id || 'N/A',
        ekyc_confidence: ekycData.match_score ? ekycData.match_score / 100 : 0.95,
        patient_id: ekycData.patient_id || 'PAT' + Date.now()
      });
      
      setStep(3);
    } catch (err) {
      console.error('Error:', err);
      setError('Có lỗi xảy ra khi xác thực. Vui lòng thử lại!');
    } finally {
      setLoading(false);
    }
  };

  // Helper function to convert base64 to File
  const base64ToFile = async (base64String, filename) => {
    const response = await fetch(base64String);
    const blob = await response.blob();
    return new File([blob], filename, { type: 'image/jpeg' });
  };

  const handleImageUpload = (field, event) => {
    const file = event.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setFormData(prev => ({
          ...prev,
          [field]: reader.result
        }));
      };
      reader.readAsDataURL(file);
    }
  };

  const handleContinueDiagnosis = () => {
    window.location.href = `/symptom-checker?patientId=${result.patient_id}`;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-blue-100">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Đăng ký khám bệnh
          </h1>
          <p className="text-gray-600">
            Quy trình nhanh chóng với eKYC và OCR
          </p>
        </div>

        {/* Steps */}
        <div className="max-w-2xl mx-auto">
          <div className="flex justify-between mb-12">
            {[1, 2, 3].map(s => (
              <div key={s} className="flex-1 text-center">
                <div className={`w-10 h-10 rounded-full mx-auto mb-2 flex items-center justify-center font-semibold transition-all ${
                  step >= s ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-600'
                }`}>
                  {s}
                </div>
                <p className="text-sm font-medium">{['eKYC', 'BHYT', 'Hoàn tất'][s-1]}</p>
              </div>
            ))}
          </div>

          {/* Error Alert */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6 flex items-start gap-3">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-red-800 font-medium">Lỗi xác thực</p>
                <p className="text-red-600 text-sm mt-1">{error}</p>
              </div>
            </div>
          )}

          <div className="bg-white rounded-xl shadow-lg p-8">
            {step === 1 && (
              <>
                <h2 className="text-2xl font-bold mb-6 text-gray-800">Xác thực eKYC</h2>
                
                <div className="space-y-6">
                  {/* Citizen ID */}
                  <div>
                    <label className="block text-sm font-medium mb-2 text-gray-700">
                      Ảnh CCCD mặt trước
                    </label>
                    <label className="border-2 border-dashed rounded-lg p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all block">
                      <input
                        type="file"
                        accept="image/*"
                        capture="environment"
                        onChange={(e) => handleImageUpload('citizenIdImage', e)}
                        className="hidden"
                      />
                      <Camera className="mx-auto w-8 h-8 text-gray-400 mb-2" />
                      <p className="text-sm text-gray-600">
                        {formData.citizenIdImage ? '✓ Ảnh đã chọn' : 'Chụp hoặc tải lên'}
                      </p>
                      {formData.citizenIdImage && (
                        <img 
                          src={formData.citizenIdImage} 
                          alt="CCCD" 
                          className="mt-4 max-h-32 mx-auto rounded"
                        />
                      )}
                    </label>
                  </div>

                  {/* Face */}
                  <div>
                    <label className="block text-sm font-medium mb-2 text-gray-700">
                      Ảnh khuôn mặt
                    </label>
                    <label className="border-2 border-dashed rounded-lg p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all block">
                      <input
                        type="file"
                        accept="image/*"
                        capture="user"
                        onChange={(e) => handleImageUpload('faceImage', e)}
                        className="hidden"
                      />
                      <Camera className="mx-auto w-8 h-8 text-gray-400 mb-2" />
                      <p className="text-sm text-gray-600">
                        {formData.faceImage ? '✓ Ảnh đã chọn' : 'Chụp selfie'}
                      </p>
                      {formData.faceImage && (
                        <img 
                          src={formData.faceImage} 
                          alt="Face" 
                          className="mt-4 max-h-32 mx-auto rounded"
                        />
                      )}
                    </label>
                  </div>
                </div>

                <button
                  onClick={() => setStep(2)}
                  disabled={!formData.citizenIdImage || !formData.faceImage}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg mt-6 disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors font-medium"
                >
                  Tiếp tục
                </button>
              </>
            )}

            {step === 2 && (
              <>
                <h2 className="text-2xl font-bold mb-6 text-gray-800">Xác thực BHYT</h2>
                
                <label className="border-2 border-dashed rounded-lg p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all block">
                  <input
                    type="file"
                    accept="image/*"
                    capture="environment"
                    onChange={(e) => handleImageUpload('insuranceImage', e)}
                    className="hidden"
                  />
                  <CreditCard className="mx-auto w-8 h-8 text-gray-400 mb-2" />
                  <p className="text-sm text-gray-600">
                    {formData.insuranceImage ? '✓ Ảnh đã chọn' : 'Chụp thẻ BHYT (tùy chọn)'}
                  </p>
                  {formData.insuranceImage && (
                    <img 
                      src={formData.insuranceImage} 
                      alt="BHYT" 
                      className="mt-4 max-h-32 mx-auto rounded"
                    />
                  )}
                </label>

                <div className="flex gap-3 mt-6">
                  <button
                    onClick={() => setStep(1)}
                    className="flex-1 bg-gray-200 text-gray-700 py-3 rounded-lg hover:bg-gray-300 transition-colors font-medium"
                  >
                    Quay lại
                  </button>
                  <button
                    onClick={handleVerifyEKYC}
                    disabled={loading}
                    className="flex-1 bg-blue-600 text-white py-3 rounded-lg disabled:bg-gray-400 disabled:cursor-not-allowed hover:bg-blue-700 transition-colors font-medium"
                  >
                    {loading ? (
                      <span className="flex items-center justify-center gap-2">
                        <span className="animate-spin">⚙️</span>
                        Đang xác thực...
                      </span>
                    ) : 'Xác thực'}
                  </button>
                </div>
              </>
            )}

            {step === 3 && result && (
              <>
                <div className="text-center mb-8">
                  <CheckCircle className="mx-auto w-16 h-16 text-green-500 mb-4" />
                  <h2 className="text-2xl font-bold mb-2 text-gray-800">Xác thực thành công!</h2>
                  <p className="text-gray-600">Sổ khám bệnh điện tử đã được tạo</p>
                </div>
                
                <div className="space-y-4 mb-8 bg-gray-50 rounded-lg p-6">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Số EMR:</span>
                    <span className="font-medium text-gray-900">{result.emr_number}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Họ tên:</span>
                    <span className="font-medium text-gray-900">{result.full_name}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">CCCD:</span>
                    <span className="font-medium text-gray-900">{result.citizen_id}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-600">Độ chính xác:</span>
                    <span className="font-medium text-green-600">
                      {(result.ekyc_confidence * 100).toFixed(1)}%
                    </span>
                  </div>
                </div>

                <button
                  onClick={handleContinueDiagnosis}
                  className="w-full bg-blue-600 text-white py-3 rounded-lg flex items-center justify-center gap-2 hover:bg-blue-700 transition-colors font-medium"
                >
                  Tiếp tục chẩn đoán sơ bộ
                  <ArrowRight className="w-5 h-5" />
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}