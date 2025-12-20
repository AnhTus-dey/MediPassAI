// LiveMonitoring.jsx (Updated with YouTube Embed Videos)
import React, { useState, useEffect } from 'react';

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

  // Simulate real-time analytics (demo mode)
  useEffect(() => {
    if (activeCamera) {
      const interval = setInterval(() => {
        setAnalytics(prev => ({
          ...prev,
          peopleCount: activeCamera.type === 'people' ? Math.floor(Math.random() * 20) + 1 : 0,
          vehicleCount: activeCamera.type === 'vehicle' ? Math.floor(Math.random() * 50) + 10 : 0,
          queueStatus: ['normal', 'busy', 'crowded'][Math.floor(Math.random() * 3)],
          avgWaitTime: Math.floor(Math.random() * 20) + 5,
          occupancyRate: Math.floor(Math.random() * 100),
          alerts: Math.random() > 0.8 ? [...prev.alerts, {
            id: Date.now(),
            message: 'High occupancy detected!',
            type: 'warning'
          }] : prev.alerts.slice(-5)
        }));
      }, 8000);

      return () => clearInterval(interval);
    }
  }, [activeCamera]);

  const cameras = [
    { 
      id: 1, 
      name: 'Waiting Room', 
      location: 'Floor 1 - Reception',
      type: 'people',
      youtubeId: 'XVkADAwOXnU',  // Relaxing Aquarium 4K (perfect for waiting room - calm, fish moving)
      icon: '👥',
      color: 'from-blue-500 to-cyan-500'
    },
    { 
      id: 2, 
      name: 'Emergency Entrance', 
      location: 'Floor 1 - ER',
      type: 'people',
      youtubeId: 'BkBK5HYrADI',  // Hospital Ambience Emergency Waiting Room (busy sounds, realistic)
      icon: '🚨',
      color: 'from-red-500 to-pink-500'
    },
    { 
      id: 3, 
      name: 'Parking Lot', 
      location: 'Outdoor',
      type: 'vehicle',
      youtubeId: '4qY2fMBWv1k',  // Example parking lot view (replace if better found; this is placeholder from search)
      icon: '🚗',
      color: 'from-green-500 to-emerald-500'
    },
    { 
      id: 4, 
      name: 'Pharmacy', 
      location: 'Floor 1',
      type: 'people',
      youtubeId: 'XVkADAwOXnU',  // Reuse aquarium for calm pharmacy interior feel
      icon: '💊',
      color: 'from-purple-500 to-indigo-500'
    }
  ];

  const getStatusColor = (status) => {
    switch (status) {
      case 'crowded': return 'text-red-400';
      case 'busy': return 'text-yellow-400';
      default: return 'text-green-400';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900 text-white">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-4xl font-bold text-center mb-8">Live AI Monitoring System</h1>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Camera List */}
          <div className="space-y-4">
            {cameras.map(cam => (
              <button
                key={cam.id}
                onClick={() => setActiveCamera(cam)}
                className={`w-full p-6 rounded-2xl backdrop-blur-xl border transition-all ${
                  activeCamera?.id === cam.id 
                    ? 'bg-white/20 border-white/50 shadow-2xl scale-105' 
                    : 'bg-white/10 border-white/20 hover:bg-white/15'
                }`}
              >
                <div className="text-5xl mb-3">{cam.icon}</div>
                <h3 className="font-bold text-lg">{cam.name}</h3>
                <p className="text-sm opacity-80">{cam.location}</p>
              </button>
            ))}
          </div>

          {/* Main Video + Analytics */}
          <div className="lg:col-span-3 space-y-6">
            {activeCamera ? (
              <>
                <div className="relative aspect-video bg-black rounded-2xl overflow-hidden shadow-2xl">
                  <iframe
                    src={`https://www.youtube.com/embed/${activeCamera.youtubeId}?autoplay=1&mute=1&loop=1&playlist=${activeCamera.youtubeId}&controls=0&modestbranding=1&rel=0`}
                    title={`${activeCamera.name} Stream`}
                    frameBorder="0"
                    allow="autoplay; encrypted-media"
                    allowFullScreen
                    className="absolute inset-0 w-full h-full"
                  ></iframe>

                  {/* Live Indicator */}
                  <div className="absolute top-4 left-4 flex items-center gap-2 bg-red-600/80 px-3 py-1 rounded-full">
                    <div className="w-3 h-3 bg-red-400 rounded-full animate-pulse"></div>
                    <span className="text-sm font-bold">LIVE</span>
                  </div>

                  {/* Analytics Overlay */}
                  <div className="absolute bottom-4 left-4 right-4 bg-black/50 backdrop-blur-md rounded-xl p-4">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                      <div>
                        <p className="text-sm opacity-80">Count</p>
                        <p className="text-3xl font-bold">
                          {activeCamera.type === 'people' ? analytics.peopleCount : analytics.vehicleCount}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm opacity-80">Status</p>
                        <p className={`text-2xl font-bold ${getStatusColor(analytics.queueStatus)}`}>
                          {analytics.queueStatus.charAt(0).toUpperCase() + analytics.queueStatus.slice(1)}
                        </p>
                      </div>
                      <div>
                        <p className="text-sm opacity-80">Avg Wait</p>
                        <p className="text-2xl font-bold">{analytics.avgWaitTime} min</p>
                      </div>
                      <div>
                        <p className="text-sm opacity-80">Occupancy</p>
                        <p className="text-2xl font-bold">{analytics.occupancyRate}%</p>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Alerts */}
                {analytics.alerts.length > 0 && (
                  <div className="bg-red-600/20 border border-red-500/50 rounded-xl p-4">
                    <h3 className="font-bold mb-3 flex items-center gap-2">
                      ⚠️ Recent Alerts
                    </h3>
                    <div className="space-y-2">
                      {analytics.alerts.slice(-3).map(alert => (
                        <div key={alert.id} className="bg-red-600/30 rounded-lg p-3 text-sm">
                          {alert.message}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="aspect-video flex items-center justify-center bg-black/30 rounded-2xl">
                <div className="text-center">
                  <div className="text-8xl mb-4">📹</div>
                  <p className="text-2xl opacity-80">Select a camera to start monitoring</p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Features Footer */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="text-center p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10">
            <div className="text-4xl mb-3">👥</div>
            <div className="text-white font-bold text-lg mb-2">Queue Management</div>
            <div className="text-purple-200 text-sm">Real-time people counting & wait time estimation</div>
          </div>
          <div className="text-center p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10">
            <div className="text-4xl mb-3">🚗</div>
            <div className="text-white font-bold text-lg mb-2">Parking Optimization</div>
            <div className="text-purple-200 text-sm">Track available spaces & occupancy rate</div>
          </div>
          <div className="text-center p-6 bg-white/5 backdrop-blur-xl rounded-2xl border border-white/10">
            <div className="text-4xl mb-3">⚡</div>
            <div className="text-white font-bold text-lg mb-2">Instant Alerts</div>
            <div className="text-purple-200 text-sm">Automatic notifications when thresholds exceeded</div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LiveMonitoring;