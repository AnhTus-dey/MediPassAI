import React, { useState, useEffect } from 'react';
import { Activity, Clock, Users, Brain, ChevronLeft, ChevronRight } from 'lucide-react';

export default function HomePage() {
  const [currentBanner, setCurrentBanner] = useState(0);
  const [isVisible, setIsVisible] = useState({});

  const banners = [
    {
      title: "MediPass AI",
      subtitle: "Sổ Khám Bệnh Điện Tử Thông Minh",
      highlight: "Từ 4 giờ chờ đợi xuống còn 30 phút",
      image: "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=1200&h=600&fit=crop"
    },
    {
      title: "Công nghệ AI tiên tiến",
      subtitle: "Chẩn đoán sơ bộ thông minh",
      highlight: "Độ chính xác 85% - Nhanh chóng & Chính xác",
      image: "https://images.unsplash.com/photo-1559757175-5700dde675bc?w=1200&h=600&fit=crop"
    },
    {
      title: "eKYC tức thì",
      subtitle: "Xác thực danh tính trong 10 giây",
      highlight: "An toàn - Bảo mật - Hiện đại",
      image: "https://images.unsplash.com/photo-1584982751601-97dcc096659c?w=1200&h=600&fit=crop"
    }
  ];

  const features = [
    {
      icon: <Clock className="w-8 h-8" />,
      title: "Giảm 70% thời gian chờ",
      description: "Từ 3-4 giờ xuống còn dưới 1 giờ với tự động hóa hoàn toàn"
    },
    {
      icon: <Brain className="w-8 h-8" />,
      title: "AI Pre-Diagnosis",
      description: "Chẩn đoán sơ bộ thông minh, tính Risk Score tự động"
    },
    {
      icon: <Users className="w-8 h-8" />,
      title: "eKYC & EMR",
      description: "Xác thực danh tính nhanh, tạo sổ khám bệnh điện tử"
    },
    {
      icon: <Activity className="w-8 h-8" />,
      title: "Giám sát realtime",
      description: "Dashboard quản lý hàng chờ, thống kê chi tiết"
    }
  ];

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentBanner((prev) => (prev + 1) % banners.length);
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            setIsVisible((prev) => ({ ...prev, [entry.target.id]: true }));
          }
        });
      },
      { threshold: 0.1 }
    );

    document.querySelectorAll('[data-animate]').forEach((el) => {
      observer.observe(el);
    });

    return () => observer.disconnect();
  }, []);

  const nextBanner = () => {
    setCurrentBanner((prev) => (prev + 1) % banners.length);
  };

  const prevBanner = () => {
    setCurrentBanner((prev) => (prev - 1 + banners.length) % banners.length);
  };

  return (
    <div className="min-h-screen">
      {/* Hero Banner Section with Slider */}
      <div className="relative overflow-hidden h-[600px]">
        {/* Background Image with Overlay */}
        <div className="absolute inset-0 transition-opacity duration-700">
          <img 
            src={banners[currentBanner].image} 
            alt={banners[currentBanner].title}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-r from-blue-900/90 to-blue-600/70"></div>
        </div>

        {/* Animated background patterns */}
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 left-20 w-64 h-64 bg-white rounded-full blur-3xl animate-pulse"></div>
          <div className="absolute bottom-20 right-20 w-96 h-96 bg-white rounded-full blur-3xl animate-pulse" style={{ animationDelay: '1s' }}></div>
        </div>

        <div className="container mx-auto px-4 py-20 relative z-10 h-full flex items-center">
          <div className="max-w-3xl mx-auto text-center text-white">
            <div className="animate-fade-in">
              <h1 className="text-5xl font-bold mb-6 transform transition-all duration-500 drop-shadow-lg">
                {banners[currentBanner].title}
              </h1>
              <p className="text-2xl mb-4 font-semibold text-blue-100 transform transition-all duration-500 drop-shadow-lg">
                {banners[currentBanner].subtitle}
              </p>
              <p className="text-xl mb-8 text-blue-100 transform transition-all duration-500 drop-shadow-lg">
                "{banners[currentBanner].highlight}"
              </p>
            </div>
            
            <div className="flex gap-4 justify-center animate-slide-up">
              <button className="bg-blue-700 text-white px-8 py-4 rounded-lg font-bold text-lg hover:bg-blue-800 transition-all border-2 border-white hover:scale-105 hover:shadow-2xl">
               <a href='/login'>Đăng nhập</a> 
              </button>
              <button className="bg-white text-blue-600 px-8 py-4 rounded-lg font-bold text-lg hover:bg-blue-50 transition-all hover:scale-105 hover:shadow-2xl">
                <a href='/login'>Đăng ký khám bệnh</a>
              </button>
              <button className="bg-blue-700 text-white px-8 py-4 rounded-lg font-bold text-lg hover:bg-blue-800 transition-all border-2 border-white hover:scale-105 hover:shadow-2xl">
                <a href='/login'>Vào Dashboard</a>
              </button>
            </div>
          </div>
        </div>

        {/* Banner Navigation */}
        <div className="absolute bottom-8 left-0 right-0 flex justify-center items-center gap-4 z-20">
          <button 
            onClick={prevBanner}
            className="bg-white bg-opacity-30 hover:bg-opacity-50 p-2 rounded-full transition-all"
          >
            <ChevronLeft className="w-6 h-6 text-white" />
          </button>
          
          <div className="flex gap-2">
            {banners.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentBanner(index)}
                className={`h-2 rounded-full transition-all duration-300 ${
                  index === currentBanner ? 'w-8 bg-white' : 'w-2 bg-white bg-opacity-50'
                }`}
              />
            ))}
          </div>

          <button 
            onClick={nextBanner}
            className="bg-white bg-opacity-30 hover:bg-opacity-50 p-2 rounded-full transition-all"
          >
            <ChevronRight className="w-6 h-6 text-white" />
          </button>
        </div>
      </div>

      {/* Features Section */}
      <div className="container mx-auto px-4 py-16" id="features" data-animate>
        <h2 className={`text-4xl font-bold text-center mb-12 transition-all duration-700 ${isVisible.features ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'}`}>
          Tính năng nổi bật
        </h2>
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8">
          {features.map((feature, index) => (
            <div 
              key={index} 
              className={`bg-white p-6 rounded-xl shadow-lg text-center transition-all duration-700 hover:shadow-2xl hover:scale-105 ${
                isVisible.features 
                  ? 'opacity-100 translate-y-0' 
                  : 'opacity-0 translate-y-10'
              }`}
              style={{ transitionDelay: `${index * 100}ms` }}
            >
              <div className="flex justify-center text-blue-600 mb-4 transform transition-transform hover:scale-110 hover:rotate-6">
                {feature.icon}
              </div>
              <h3 className="text-xl font-bold mb-2">{feature.title}</h3>
              <p className="text-gray-600">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Stats Section */}
      <div className="bg-gray-100 py-16" id="stats" data-animate>
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-3 gap-8 text-center">
            {[
              { value: "70%", label: "Giảm thời gian chờ" },
              { value: "85%", label: "Độ chính xác AI" },
              { value: "100%", label: "Tự động hóa" }
            ].map((stat, index) => (
              <div 
                key={index}
                className={`transition-all duration-700 ${
                  isVisible.stats 
                    ? 'opacity-100 scale-100' 
                    : 'opacity-0 scale-75'
                }`}
                style={{ transitionDelay: `${index * 200}ms` }}
              >
                <div className="text-5xl font-bold text-blue-600 mb-2 hover:scale-110 transition-transform">
                  {stat.value}
                </div>
                <div className="text-gray-600">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* How it works */}
      <div className="container mx-auto px-4 py-16" id="process" data-animate>
        <h2 className={`text-4xl font-bold text-center mb-12 transition-all duration-700 ${isVisible.process ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-10'}`}>
          Quy trình khám bệnh
        </h2>
        <div className="max-w-4xl mx-auto">
          <div className="space-y-8">
            {[
              { title: "Đăng ký eKYC", desc: "Quét CCCD + chụp ảnh mặt → Tạo EMR tức thì (10-15 giây)" },
              { title: "Chẩn đoán sơ bộ AI", desc: "Nhập triệu chứng → AI tính Risk Score → Gợi ý khoa khám" },
              { title: "Phân luồng thông minh", desc: "Ưu tiên dựa trên Risk Score → Giảm thời gian chờ" },
              { title: "Khám bệnh & EMR", desc: "Bác sĩ có đầy đủ thông tin → Khám nhanh chính xác hơn" }
            ].map((step, index) => (
              <div 
                key={index}
                className={`flex gap-6 items-start transition-all duration-700 hover:translate-x-2 ${
                  isVisible.process 
                    ? 'opacity-100 translate-x-0' 
                    : 'opacity-0 -translate-x-10'
                }`}
                style={{ transitionDelay: `${index * 150}ms` }}
              >
                <div className="flex-shrink-0 w-12 h-12 bg-blue-600 text-white rounded-full flex items-center justify-center font-bold text-xl hover:scale-110 transition-transform">
                  {index + 1}
                </div>
                <div>
                  <h3 className="text-2xl font-bold mb-2">{step.title}</h3>
                  <p className="text-gray-600">{step.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-8">
        <div className="container mx-auto px-4 text-center">
          <p className="text-lg mb-2">MediPass AI - VNPT Hackathon 2025</p>
          <p className="text-gray-400">Team Bee | nat722003@gmail.com</p>
        </div>
      </footer>
    </div>
  );
}