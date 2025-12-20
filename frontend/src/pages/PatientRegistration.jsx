import React, { useState } from 'react';
import { Camera, CreditCard, CheckCircle, ArrowRight, AlertCircle } from 'lucide-react';

export default function PatientRegistration() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  
  const [formData, setFormData] = useState({
    frontImage: null,
    backImage: null,
    faceImage: null,
    insuranceImage: null
  });

  const handleVerifyEKYC = async () => {
  setLoading(true);
  setError('');

  try {
    const form = new FormData();
    
    const frontFile = await base64ToFile(formData.frontImage, 'front.jpg');
    const backFile  = await base64ToFile(formData.backImage,  'back.jpg');
    const faceFile  = await base64ToFile(formData.faceImage,  'face.jpg');

    form.append('front_image', frontFile);
    form.append('back_image',  backFile);
    form.append('face_image',  faceFile);
    // ✅ XÓA DÒNG NÀY: form.append('card_type', '7');
    // Để backend tự động nhận diện loại giấy tờ

    console.log('📤 Sending eKYC request...');
    const ekycResponse = await fetch('http://localhost:8000/api/ekyc/verify-complete', {
      method: 'POST',
      body: form
    });

    if (!ekycResponse.ok) {
      const errorText = await ekycResponse.text();
      console.error('❌ eKYC API error:', errorText);
      throw new Error(`Xác thực thất bại (${ekycResponse.status})`);
    }

    const ekycData = await ekycResponse.json();
    console.log('📥 eKYC response:', ekycData);

    

      // ✅ Kiểm tra kết quả chi tiết
      if (!ekycData.success) {
        throw new Error(ekycData.error || 'eKYC verification failed');
      }

      // ✅ Kiểm tra có dữ liệu OCR không
      if (!ekycData.data || !ekycData.data.full_name || !ekycData.data.id_number) {
        console.error('❌ Missing OCR data:', ekycData);
        throw new Error('Không đọc được thông tin từ CCCD. Vui lòng chụp lại ảnh rõ hơn.');
      }

      // ✅ Kiểm tra độ khớp khuôn mặt
      if (ekycData.match_result !== 'MATCH') {
        throw new Error(`Khuôn mặt không khớp với CCCD (${ekycData.match_score?.toFixed(1)}%). Vui lòng thử lại.`);
      }

      // ✅ Kiểm tra các checks
      const checks = ekycData.checks || {};
      if (!checks.card_front_liveness || !checks.card_back_liveness) {
        throw new Error('CCCD không hợp lệ hoặc là ảnh chụp màn hình. Vui lòng sử dụng CCCD thật.');
      }

      if (checks.has_mask) {
        throw new Error('Vui lòng tháo khẩu trang khi chụp ảnh khuôn mặt.');
      }

      // ✅ OCR Insurance (optional)
      if (formData.insuranceImage) {
        try {
          const insuranceForm = new FormData();
          const insuranceFile = await base64ToFile(formData.insuranceImage, 'insurance.jpg');
          insuranceForm.append('image', insuranceFile);
          
          const insuranceResponse = await fetch('http://localhost:8000/api/ocr/insurance-card', {
            method: 'POST',
            body: insuranceForm
          });
          
          if (insuranceResponse.ok) {
            const insuranceData = await insuranceResponse.json();
            console.log('✅ Insurance OCR:', insuranceData);
          }
        } catch (err) {
          console.warn('⚠️ Insurance OCR failed:', err);
          // Don't throw - insurance is optional
        }
      }

      // ✅ Hiển thị kết quả
      setResult({
        emr_number: ekycData.data.emr_number || 'EMR' + Date.now(),
        full_name: ekycData.data.full_name,
        citizen_id: ekycData.data.id_number || ekycData.data.citizen_id,
        date_of_birth: ekycData.data.date_of_birth || '',
        gender: ekycData.data.gender || '',
        address: ekycData.data.place_of_residence || '',
        ekyc_confidence: ekycData.match_score || 95,
        patient_id: ekycData.patient_id || 'PAT' + Date.now(),
        checks: checks
      });
      
      console.log('✅ eKYC completed successfully');
      setStep(3);
      
    } catch (err) {
      console.error('💥 eKYC Error:', err);
      setError(err.message || 'Có lỗi xảy ra khi xác thực. Vui lòng thử lại!');
    } finally {
      setLoading(false);
    }
  };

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
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-blue-100 relative overflow-hidden">
      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        
        @keyframes shake {
          0%, 100% { transform: translateX(0); }
          25% { transform: translateX(-5px); }
          75% { transform: translateX(5px); }
        }
        
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out;
        }
        
        .animate-shake {
          animation: shake 0.5s ease-in-out;
        }
        
        .hover-scale-102:hover {
          transform: scale(1.02);
        }
      `}</style>

      {/* Decorative Background Elements */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-blue-200 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse"></div>
      <div className="absolute bottom-0 right-0 w-96 h-96 bg-indigo-200 rounded-full mix-blend-multiply filter blur-3xl opacity-30 animate-pulse" style={{animationDelay: '1s'}}></div>
      <div className="absolute top-1/2 left-1/2 w-96 h-96 bg-purple-200 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-pulse" style={{animationDelay: '2s'}}></div>
      
      <div className="container mx-auto px-4 py-8 max-w-4xl relative z-10">
        {/* Header */}
        <div className="text-center mb-8 transform transition-all duration-500 hover:scale-105">
          <div className="inline-block p-3 bg-blue-600 rounded-2xl mb-4 shadow-xl animate-bounce">
            <CreditCard className="w-12 h-12 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2 bg-clip-text">
            Đăng ký khám bệnh
          </h1>
          <p className="text-gray-600">
            Quy trình nhanh chóng với eKYC và OCR
          </p>
        </div>

        {/* Steps */}
        <div className="max-w-2xl mx-auto">
          <div className="flex justify-between mb-12 relative">
            {/* Progress Line */}
            <div className="absolute top-5 left-0 right-0 h-1 bg-gray-200 -z-10">
              <div 
                className="h-full bg-blue-600 transition-all duration-500 ease-out"
                style={{ width: step === 1 ? '0%' : step === 2 ? '50%' : '100%' }}
              ></div>
            </div>
            
            {[1, 2, 3].map(s => (
              <div key={s} className="flex-1 text-center relative">
                <div className={`w-10 h-10 rounded-full mx-auto mb-2 flex items-center justify-center font-semibold transition-all duration-300 transform ${
                  step >= s 
                    ? 'bg-blue-600 text-white shadow-lg scale-110' 
                    : 'bg-gray-200 text-gray-600'
                } ${step === s ? 'ring-4 ring-blue-200 animate-pulse' : ''}`}>
                  {s}
                </div>
                <p className="text-sm font-medium">{['eKYC', 'BHYT', 'Hoàn tất'][s-1]}</p>
              </div>
            ))}
          </div>

          {/* Error Alert */}
          {error && (
            <div className="bg-red-50 border-l-4 border-red-500 rounded-lg p-4 mb-6 flex items-start gap-3 shadow-md animate-shake">
              <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
              <div>
                <p className="text-red-800 font-medium">Lỗi xác thực</p>
                <p className="text-red-600 text-sm mt-1">{error}</p>
              </div>
            </div>
          )}

          <div className="bg-white rounded-2xl shadow-2xl p-8 backdrop-blur-sm bg-opacity-95 transform transition-all duration-300 hover:shadow-3xl">
            {step === 1 && (
              <div className="animate-fadeIn">
                <h2 className="text-2xl font-bold mb-6 text-gray-800 flex items-center gap-2">
                  <div className="w-2 h-8 bg-blue-600 rounded-full"></div>
                  Xác thực eKYC
                </h2>
                
                <div className="space-y-6">
                  {/* Mặt trước CCCD */}
                  <div className="transform transition-all duration-300 hover-scale-102">
                    <label className="block text-sm font-medium mb-2 text-gray-700">
                      Ảnh CCCD mặt trước
                    </label>
                    <label className="border-2 border-dashed rounded-xl p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all duration-300 block group relative overflow-hidden">
                      <div className="absolute inset-0 bg-gradient-to-r from-blue-400 to-blue-600 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
                      <input
                        type="file"
                        accept="image/*"
                        capture="environment"
                        onChange={(e) => handleImageUpload('frontImage', e)}
                        className="hidden"
                      />
                      <Camera className="mx-auto w-8 h-8 text-gray-400 mb-2 group-hover:text-blue-500 transition-colors duration-300 group-hover:scale-110 transform" />
                      <p className="text-sm text-gray-600">
                        {formData.frontImage ? '✓ Ảnh đã chọn' : 'Chụp hoặc tải lên mặt trước'}
                      </p>
                      {formData.frontImage && (
                        <img src={formData.frontImage} alt="Front" className="mt-4 max-h-32 mx-auto rounded-lg shadow-lg transform transition-transform hover:scale-105" />
                      )}
                    </label>
                  </div>

                  {/* Mặt sau CCCD */}
                  <div className="transform transition-all duration-300 hover-scale-102">
                    <label className="block text-sm font-medium mb-2 text-gray-700">
                      Ảnh CCCD mặt sau
                    </label>
                    <label className="border-2 border-dashed rounded-xl p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all duration-300 block group relative overflow-hidden">
                      <div className="absolute inset-0 bg-gradient-to-r from-blue-400 to-blue-600 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
                      <input
                        type="file"
                        accept="image/*"
                        capture="environment"
                        onChange={(e) => handleImageUpload('backImage', e)}
                        className="hidden"
                      />
                      <Camera className="mx-auto w-8 h-8 text-gray-400 mb-2 group-hover:text-blue-500 transition-colors duration-300 group-hover:scale-110 transform" />
                      <p className="text-sm text-gray-600">
                        {formData.backImage ? '✓ Ảnh đã chọn' : 'Chụp hoặc tải lên mặt sau'}
                      </p>
                      {formData.backImage && (
                        <img src={formData.backImage} alt="Back" className="mt-4 max-h-32 mx-auto rounded-lg shadow-lg transform transition-transform hover:scale-105" />
                      )}
                    </label>
                  </div>

                  {/* Ảnh khuôn mặt */}
                  <div className="transform transition-all duration-300 hover-scale-102">
                    <label className="block text-sm font-medium mb-2 text-gray-700">
                      Ảnh khuôn mặt
                    </label>
                    <label className="border-2 border-dashed rounded-xl p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all duration-300 block group relative overflow-hidden">
                      <div className="absolute inset-0 bg-gradient-to-r from-blue-400 to-blue-600 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
                      <input
                        type="file"
                        accept="image/*"
                        capture="user"
                        onChange={(e) => handleImageUpload('faceImage', e)}
                        className="hidden"
                      />
                      <Camera className="mx-auto w-8 h-8 text-gray-400 mb-2 group-hover:text-blue-500 transition-colors duration-300 group-hover:scale-110 transform" />
                      <p className="text-sm text-gray-600">
                        {formData.faceImage ? '✓ Ảnh đã chọn' : 'Chụp ảnh khuôn mặt'}
                      </p>
                      {formData.faceImage && (
                        <img src={formData.faceImage} alt="Face" className="mt-4 max-h-32 mx-auto rounded-lg shadow-lg transform transition-transform hover:scale-105" />
                      )}
                    </label>
                  </div>
                </div>

                <button
                  onClick={() => setStep(2)}
                  disabled={!formData.frontImage || !formData.backImage || !formData.faceImage}
                  className="w-full bg-blue-600 text-white py-3 rounded-xl mt-6 disabled:bg-gray-300 disabled:cursor-not-allowed hover:bg-blue-700 transition-all duration-300 font-medium shadow-lg hover:shadow-xl transform hover:-translate-y-1 disabled:transform-none"
                >
                  Tiếp tục
                </button>
              </div>
            )}

            {step === 2 && (
              <div className="animate-fadeIn">
                <h2 className="text-2xl font-bold mb-6 text-gray-800 flex items-center gap-2">
                  <div className="w-2 h-8 bg-blue-600 rounded-full"></div>
                  Xác thực BHYT
                </h2>
                
                <div className="transform transition-all duration-300 hover-scale-102">
                  <label className="border-2 border-dashed rounded-xl p-6 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-all duration-300 block group relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-r from-blue-400 to-blue-600 opacity-0 group-hover:opacity-10 transition-opacity duration-300"></div>
                    <input
                      type="file"
                      accept="image/*"
                      capture="environment"
                      onChange={(e) => handleImageUpload('insuranceImage', e)}
                      className="hidden"
                    />
                    <CreditCard className="mx-auto w-8 h-8 text-gray-400 mb-2 group-hover:text-blue-500 transition-colors duration-300 group-hover:scale-110 transform" />
                    <p className="text-sm text-gray-600">
                      {formData.insuranceImage ? '✓ Ảnh đã chọn' : 'Chụp thẻ BHYT (tùy chọn)'}
                    </p>
                    {formData.insuranceImage && (
                      <img 
                        src={formData.insuranceImage} 
                        alt="BHYT" 
                        className="mt-4 max-h-32 mx-auto rounded-lg shadow-lg transform transition-transform hover:scale-105"
                      />
                    )}
                  </label>
                </div>

                <div className="flex gap-3 mt-6">
                  <button
                    onClick={() => setStep(1)}
                    className="flex-1 bg-gray-200 text-gray-700 py-3 rounded-xl hover:bg-gray-300 transition-all duration-300 font-medium shadow-md hover:shadow-lg transform hover:-translate-y-1"
                  >
                    Quay lại
                  </button>
                  <button
                    onClick={handleVerifyEKYC}
                    disabled={loading}
                    className="flex-1 bg-blue-600 text-white py-3 rounded-xl disabled:bg-gray-400 disabled:cursor-not-allowed hover:bg-blue-700 transition-all duration-300 font-medium shadow-lg hover:shadow-xl transform hover:-translate-y-1 disabled:transform-none"
                  >
                    {loading ? (
                      <span className="flex items-center justify-center gap-2">
                        <span className="animate-spin">⚙️</span>
                        Đang xác thực...
                      </span>
                    ) : 'Xác thực'}
                  </button>
                </div>
              </div>
            )}

            {step === 3 && result && (
              <div className="animate-fadeIn">
                <div className="text-center mb-8">
                  <div className="inline-block animate-bounce">
                    <CheckCircle className="mx-auto w-16 h-16 text-green-500 mb-4 drop-shadow-lg" />
                  </div>
                  <h2 className="text-2xl font-bold mb-2 text-gray-800">Xác thực thành công!</h2>
                  <p className="text-gray-600">Sổ khám bệnh điện tử đã được tạo</p>
                </div>
                
                <div className="space-y-4 mb-8 bg-gradient-to-br from-gray-50 to-blue-50 rounded-xl p-6 shadow-inner border border-gray-100">
                  <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                    <span className="text-gray-600">Số EMR:</span>
                    <span className="font-medium text-gray-900">{result.emr_number}</span>
                  </div>
                  <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                    <span className="text-gray-600">Họ tên:</span>
                    <span className="font-medium text-gray-900">{result.full_name}</span>
                  </div>
                  <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                    <span className="text-gray-600">CCCD:</span>
                    <span className="font-medium text-gray-900">{result.citizen_id}</span>
                  </div>
                  {result.date_of_birth && (
                    <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                      <span className="text-gray-600">Ngày sinh:</span>
                      <span className="font-medium text-gray-900">{result.date_of_birth}</span>
                    </div>
                  )}
                  {result.gender && (
                    <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                      <span className="text-gray-600">Giới tính:</span>
                      <span className="font-medium text-gray-900">{result.gender === 'male' ? 'Nam' : 'Nữ'}</span>
                    </div>
                  )}
                  <div className="flex justify-between text-sm p-3 bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow duration-300">
                    <span className="text-gray-600">Độ khớp khuôn mặt:</span>
                    <span className="font-medium text-green-600">
                      {result.ekyc_confidence?.toFixed(1)}%
                    </span>
                  </div>
                  
                  {/* ✅ Hiển thị trạng thái các checks */}
                  {result.checks && (
                    <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                      <p className="text-xs font-semibold text-blue-800 mb-2">Kết quả xác thực:</p>
                      <div className="space-y-1 text-xs">
                        <div className="flex items-center gap-2">
                          <span>{result.checks.card_front_liveness ? '✅' : '❌'}</span>
                          <span className="text-gray-700">CCCD mặt trước hợp lệ</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span>{result.checks.card_back_liveness ? '✅' : '❌'}</span>
                          <span className="text-gray-700">CCCD mặt sau hợp lệ</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span>{!result.checks.has_mask ? '✅' : '❌'}</span>
                          <span className="text-gray-700">Không đeo khẩu trang</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span>{result.checks.face_match ? '✅' : '❌'}</span>
                          <span className="text-gray-700">Khuôn mặt khớp với CCCD</span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>

                <button
                  onClick={handleContinueDiagnosis}
                  className="w-full bg-blue-600 text-white py-3 rounded-xl flex items-center justify-center gap-2 hover:bg-blue-700 transition-all duration-300 font-medium shadow-lg hover:shadow-xl transform hover:-translate-y-1 group"
                >
                  Tiếp tục chẩn đoán sơ bộ
                  <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform duration-300" />
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}