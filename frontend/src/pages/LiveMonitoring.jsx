// LiveMonitoring.jsx (Full Version: YouTube Embed + Keep API Analytics Simulation)
import React, { useState, useEffect } from 'react';
import axios from 'axios';

const LiveMonitoring = () => {
  const [activeCamera, setActiveCamera] = useState(null);
  const [analytics, setAnalytics] = useState({
    peopleCount: 0,
    vehicleCount: 0,
    queueStatus: 'normal',
    alerts: [],
    avgWaitTime: 0,
    occupancyRate: 0
  });

  const [detectionEnabled, setDetectionEnabled] = useState(true);

  // Simulate real-time analytics update (giữ chức năng gọi API nếu có real camera sau này)
  useEffect(() => {
    if (activeCamera && detectionEnabled) {
      const interval = setInterval(() => {
        // Giả lập dữ liệu ngẫu nhiên để demo analytics (có thể thay bằng gọi API thật nếu cần)
        setAnalytics({
          peopleCount: activeCamera.type === 'people' ? Math.floor(Math.random() * 25) + 5 : 0,
          vehicleCount: activeCamera.type === 'vehicle' ? Math.floor(Math.random() * 60) + 20 : 0,
          queueStatus: ['normal', 'busy', 'crowded'][Math.floor(Math.random() * 3)],
          avgWaitTime: Math.floor(Math.random() * 20) + 5,
          occupancyRate: Math.floor(Math.random() * 100),
          alerts: Math.random() > 0.7 ? [{
            id: Date.now(),
            message: activeCamera.type === 'people' 
              ? 'Phòng chờ đang đông - cần thêm nhân viên hỗ trợ!' 
              : 'Bãi đỗ xe gần đầy!',
            type: 'warning'
          }] : []
        });
      }, 6000); // Cập nhật mỗi 6 giây để thấy thay đổi

      return () => clearInterval(interval);
    }
  }, [activeCamera, detectionEnabled]);

  const cameras = [
    { 
      id: 1, 
      name: 'Waiting Room', 
      location: 'Floor 1 - Reception',
      type: 'people',
      youtubeId: 'XVkADAwOXnU',  // 4K Relaxing Aquarium - perfect loop, calm, fish moving
      icon: '👥',
      color: 'from-blue-500 to-cyan-500'
    },
    { 
      id: 2, 
      name: 'Emergency Entrance', 
      location: 'Floor 1 - ER',
      type: 'people',
      youtubeId: 'BkBK5HYrADI',  // Hospital Ambience Emergency Waiting Room - realistic busy sounds
      icon: '🚨',
      color: 'from-red-500 to-pink-500'
    },
    { 
      id: 3, 
      name: 'Parking Lot', 
      location: 'Outdoor',
      type: 'vehicle',
      youtubeId: 'PRRtaI2oJ7A',   // Top Down Parking Lot Time Lapse - day to night, realistic movement
      icon: '🚗',
      color: 'from-green-500 to-emerald-500'
    },
    { 
      id: 4, 
      name: 'Pharmacy', 
      location: 'Floor 1',
      type: 'people',
      youtubeId: 'XVkADAwOXnU',  // Reuse aquarium for calm feel
      icon: '💊',
      color: 'from-purple-500 to-indigo-500'
    }
  ];

  const getStatusColor = (status) => {
    if (status === 'crowded') return 'text-red-400';
    if (status === 'busy') return 'text-yellow-400';
    return 'text-green-400';
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 text-white">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold">Live AI Monitoring System</h1>
          <p className="mt-2 opacity-80">Real-time vision analytics with VNPT SmartVision</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Camera Selection Panel */}
          <div className="space-y-4">
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-4">
              <h2 className="font-bold mb-4">Cameras</h2>
              {cameras.map(cam => (
                <button
                  key={cam.id}
                  onClick={() => setActiveCamera(cam)}
                  className={`w-full p-4 rounded-lg text-left transition-all mb-3 ${
                    activeCamera?.id === cam.id 
                      ? 'bg-white/30 border-2 border-white' 
                      : 'bg-white/10 hover:bg-white/20'
                  }`}
                >
                  <div className="text-3xl mb-2">{cam.icon}</div>
                  <h3 className="font-semibold">{cam.name}</h3>
                  <p className="text-sm opacity-80">{cam.location}</p>
                </button>
              ))}

              <label className="flex items-center gap-3 mt-6 cursor-pointer">
                <input
                  type="checkbox"
                  checked={detectionEnabled}
                  onChange={(e) => setDetectionEnabled(e.target.checked)}
                  className="w-5 h-5 rounded text-blue-500"
                />
                <span>Enable AI Detection</span>
              </label>
            </div>
          </div>

          {/* Main View */}
          <div className="lg:col-span-3 space-y-6">
            {activeCamera ? (
              <>
                {/* Video Stream */}
                <div className="relative aspect-video bg-black rounded-2xl overflow-hidden shadow-2xl">
                  <iframe
                    src={`https://www.youtube.com/embed/${activeCamera.youtubeId}?autoplay=1&mute=1&loop=1&playlist=${activeCamera.youtubeId}&controls=0&modestbranding=1&rel=0&playsinline=1`}
                    title={activeCamera.name}
                    frameBorder="0"
                    allow="autoplay; encrypted-media"
                    allowFullScreen
                    className="absolute inset-0 w-full h-full"
                  ></iframe>

                  {/* Live Badge */}
                  <div className="absolute top-4 left-4 bg-red-600/90 px-4 py-2 rounded-full flex items-center gap-2 animate-pulse">
                    <div className="w-3 h-3 bg-white rounded-full"></div>
                    <span className="font-bold">LIVE</span>
                  </div>

                  {/* Analytics Overlay */}
                  <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 to-transparent p-6">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                      <div className="text-center">
                        <p className="text-sm opacity-80">Count</p>
                        <p className="text-4xl font-bold">
                          {activeCamera.type === 'people' ? analytics.peopleCount : analytics.vehicleCount}
                        </p>
                      </div>
                      <div className="text-center">
                        <p className="text-sm opacity-80">Status</p>
                        <p className={`text-3xl font-bold ${getStatusColor(analytics.queueStatus)}`}>
                          {analytics.queueStatus.toUpperCase()}
                        </p>
                      </div>
                      <div className="text-center">
                        <p className="text-sm opacity-80">Avg Wait</p>
                        <p className="text-3xl font-bold">{analytics.avgWaitTime} min</p>
                      </div>
                      <div className="text-center">
                        <p className="text-sm opacity-80">Occupancy</p>
                        <p className="text-3xl font-bold">{analytics.occupancyRate}%</p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Alerts */}
                {analytics.alerts.length > 0 && (
                  <div className="bg-red-600/30 border border-red-500/50 rounded-xl p-6">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      ⚠️ Recent Alerts
                    </h3>
                    <div className="space-y-3">
                      {analytics.alerts.map(alert => (
                        <div key={alert.id} className="bg-red-600/50 rounded-lg p-4">
                          {alert.message}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="aspect-video bg-black/30 rounded-2xl flex items-center justify-center">
                <div className="text-center">
                  <div className="text-8xl mb-4">📹</div>
                  <p className="text-2xl">Select a camera to view live stream & analytics</p>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default LiveMonitoring;