import React, { useState, useEffect, useRef } from 'react';
import { AlertCircle, Camera, Users, Car, RefreshCw, Eye, Upload, Clock, BarChart2 } from 'lucide-react';

const CameraMonitoring = () => {
  const [cameras, setCameras] = useState([
    { 
      id: 1, 
      name: 'Waiting Room - Main', 
      location: 'Floor 1', 
      status: 'active',
      type: 'people',
      source: 'url',
      videoUrl: 'https://www.shutterstock.com/shutterstock/videos/3801346313/preview/stock-footage-london-gb-mar-a-bustling-scene-at-london-heathrow-terminal-packed-with-travelers.mp4'
    },
    { 
      id: 2, 
      name: 'Parking Lot - Entrance', 
      location: 'Outdoor', 
      status: 'active',
      type: 'vehicle',
      source: 'url',
      videoUrl: 'https://www.shutterstock.com/shutterstock/videos/1083317275/preview/stock-footage-cctv-feed-of-cars-parking-and-leaving.mp4'
    }
  ]);

  const [selectedCamera, setSelectedCamera] = useState(null);
  const [analytics, setAnalytics] = useState({
    peopleCount: 0,
    vehicleCount: 0,
    vehicleTypes: {},
    queueStatus: 'normal',
    provider: 'Loading...',
    lastUpdate: null
  });
  
  const [history, setHistory] = useState([]); // Lịch sử dữ liệu cho phân tích
  const [detectionEnabled, setDetectionEnabled] = useState(true);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [detectionInterval, setDetectionInterval] = useState(8000);
  const [error, setError] = useState(null);
  const [showAnnotatedImage, setShowAnnotatedImage] = useState(true);
  const [showAddCamera, setShowAddCamera] = useState(false);
  const [showAnalyticsChart, setShowAnalyticsChart] = useState(true);
  const [newCamera, setNewCamera] = useState({
    name: '',
    location: '',
    type: 'people',
    source: 'url',
    videoUrl: '',
    file: null
  });
  
  // Detection results for canvas overlay
  const [detectionResults, setDetectionResults] = useState({ 
    detections: [], 
    timestamp: null 
  });
  
  const intervalRef = useRef(null);
  const analysisCountRef = useRef(0);
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const overlayCanvasRef = useRef(null);
  const chartCanvasRef = useRef(null);
  const fileInputRef = useRef(null);
  const animationFrameRef = useRef(null);

  useEffect(() => {
    if (cameras.length > 0 && !selectedCamera) {
      setSelectedCamera(cameras[0]);
      setHistory([]); // Reset lịch sử khi thay đổi camera
    }
  }, [cameras, selectedCamera]);

  useEffect(() => {
    if (selectedCamera && detectionEnabled) {
      startDetection();
    } else {
      stopDetection();
    }
    return () => stopDetection();
  }, [selectedCamera, detectionEnabled, detectionInterval]);

  useEffect(() => {
    // Load video when camera changes
    if (selectedCamera && videoRef.current) {
      const video = videoRef.current;
      
      // Enable CORS for cross-origin videos
      video.crossOrigin = 'anonymous';
      
      if (selectedCamera.source === 'file' && selectedCamera.fileBlob) {
        video.src = URL.createObjectURL(selectedCamera.fileBlob);
      } else if (selectedCamera.source === 'url' && selectedCamera.videoUrl) {
        video.src = selectedCamera.videoUrl;
      }
      
      video.load();
      video.play().catch(e => console.log('Autoplay prevented:', e));
    }
  }, [selectedCamera]);

  useEffect(() => {
    // Continuously draw boxes on canvas overlay
    if (showAnnotatedImage && detectionResults.detections.length > 0) {
      const drawLoop = () => {
        drawDetectionsOnCanvas();
        animationFrameRef.current = requestAnimationFrame(drawLoop);
      };
      drawLoop();
    } else {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
      // Clear canvas when disabled
      if (overlayCanvasRef.current) {
        const ctx = overlayCanvasRef.current.getContext('2d');
        ctx.clearRect(0, 0, overlayCanvasRef.current.width, overlayCanvasRef.current.height);
      }
    }
    
    return () => {
      if (animationFrameRef.current) {
        cancelAnimationFrame(animationFrameRef.current);
      }
    };
  }, [detectionResults, showAnnotatedImage]);

  useEffect(() => {
    if (showAnalyticsChart && history.length > 1 && chartCanvasRef.current) {
      drawChart();
    }
  }, [history, showAnalyticsChart]);

  const drawDetectionsOnCanvas = () => {
    const video = videoRef.current;
    const canvas = overlayCanvasRef.current;
    
    if (!video || !canvas || video.videoWidth === 0 || video.readyState < 2) return;
    
    // Match canvas size to video display size
    const rect = video.getBoundingClientRect();
    if (canvas.width !== rect.width || canvas.height !== rect.height) {
      canvas.width = rect.width;
      canvas.height = rect.height;
    }
    
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Calculate scaling factors
    const scaleX = rect.width / video.videoWidth;
    const scaleY = rect.height / video.videoHeight;
    
    // Draw each detection
    detectionResults.detections.forEach(detection => {
      const box = detection.box;
      const x = box.xmin * scaleX;
      const y = box.ymin * scaleY;
      const width = (box.xmax - box.xmin) * scaleX;
      const height = (box.ymax - box.ymin) * scaleY;
      
      // Choose color based on class
      let color = '#00FF00'; // Green for people
      if (detection.label === 'person') {
        color = '#00FF00'; // Green
      } else if (['car', 'truck', 'bus', 'motorcycle'].includes(detection.label)) {
        color = '#FF0000'; // Red for vehicles
      } else {
        color = '#FFFF00'; // Yellow for others
      }
      
      // Draw rectangle with shadow for better visibility
      ctx.shadowColor = 'rgba(0, 0, 0, 0.5)';
      ctx.shadowBlur = 4;
      ctx.strokeStyle = color;
      ctx.lineWidth = 3;
      ctx.strokeRect(x, y, width, height);
      ctx.shadowBlur = 0;
      
      // Draw label background
      const label = `${detection.label} ${(detection.score * 100).toFixed(0)}%`;
      ctx.font = 'bold 14px Arial';
      const textMetrics = ctx.measureText(label);
      const textWidth = textMetrics.width;
      const textHeight = 18;
      
      // Draw background with some padding
      ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
      ctx.fillRect(x, y - textHeight - 4, textWidth + 10, textHeight + 4);
      
      // Draw text
      ctx.fillStyle = color;
      ctx.fillText(label, x + 5, y - 8);
    });
  };

  const drawChart = () => {
    const canvas = chartCanvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const padding = 40;
    const width = canvas.width - padding * 2;
    const height = canvas.height - padding * 2;

    // Vẽ nền
    ctx.fillStyle = '#f8f9fa';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Tìm min và max count
    const counts = history.map(h => h.count);
    const minCount = Math.min(...counts);
    const maxCount = Math.max(...counts);
    const range = maxCount - minCount || 1;

    // Vẽ trục x và y
    ctx.strokeStyle = '#dee2e6';
    ctx.lineWidth = 1;

    // Trục y
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, canvas.height - padding);
    ctx.stroke();

    // Trục x
    ctx.beginPath();
    ctx.moveTo(padding, canvas.height - padding);
    ctx.lineTo(canvas.width - padding, canvas.height - padding);
    ctx.stroke();

    // Vẽ lưới ngang
    const horizontalLines = 5;
    for (let i = 0; i <= horizontalLines; i++) {
      const y = padding + (height * i) / horizontalLines;
      ctx.beginPath();
      ctx.moveTo(padding, y);
      ctx.lineTo(canvas.width - padding, y);
      ctx.stroke();
    }

    // Vẽ nhãn trục y
    ctx.fillStyle = '#495057';
    ctx.font = '12px Arial';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let i = 0; i <= horizontalLines; i++) {
      const value = maxCount - (range * i) / horizontalLines;
      const y = padding + (height * i) / horizontalLines;
      ctx.fillText(Math.round(value), padding - 5, y);
    }

    // Vẽ nhãn trục x
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    const step = Math.max(1, Math.floor(history.length / 10));
    for (let i = 0; i < history.length; i += step) {
      const x = padding + (width * i) / (history.length - 1);
      ctx.fillText(history[i].timestamp.slice(0, 5), x, canvas.height - padding + 5);
    }

    // Vẽ đường line
    ctx.beginPath();
    ctx.strokeStyle = '#4bc0c0';
    ctx.lineWidth = 2;
    history.forEach((h, i) => {
      const x = padding + (width * i) / (history.length - 1);
      const y = padding + height - (height * (h.count - minCount)) / range;
      if (i === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.stroke();

    // Vẽ điểm
    ctx.fillStyle = '#4bc0c0';
    history.forEach((h, i) => {
      const x = padding + (width * i) / (history.length - 1);
      const y = padding + height - (height * (h.count - minCount)) / range;
      ctx.beginPath();
      ctx.arc(x, y, 4, 0, 2 * Math.PI);
      ctx.fill();
    });
  };

  const startDetection = () => {
    stopDetection();
    setTimeout(() => analyzeCurrentFrame(), 2000); // Wait for video to load
    intervalRef.current = setInterval(analyzeCurrentFrame, detectionInterval);
  };

  const stopDetection = () => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  };

  const captureFrameFromVideo = async () => {
    try {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      
      if (!video || !canvas) {
        throw new Error('Video or canvas not ready');
      }

      if (video.readyState < 2) {
        throw new Error('Video not loaded yet');
      }

      // Set canvas size to match video
      canvas.width = video.videoWidth || 1280;
      canvas.height = video.videoHeight || 720;
      
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      
      try {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
      } catch (drawError) {
        console.error('Canvas draw error (CORS issue):', drawError);
        throw new Error('Cannot capture frame - CORS blocked. Use local video or CORS-enabled source.');
      }
      
      // Convert canvas to blob
      return new Promise((resolve, reject) => {
        canvas.toBlob(
          (blob) => {
            if (blob) {
              resolve(blob);
            } else {
              reject(new Error('Failed to create blob - canvas may be tainted by CORS'));
            }
          },
          'image/jpeg',
          0.95
        );
      });
    } catch (err) {
      console.error('Capture error:', err);
      throw err; // Re-throw to show proper error message
    }
  };

  const analyzeCurrentFrame = async () => {
    if (isAnalyzing || !selectedCamera) return;
    
    setIsAnalyzing(true);
    setError(null);
    analysisCountRef.current += 1;

    try {
      const imageBlob = await captureFrameFromVideo();
      
      if (!imageBlob) {
        throw new Error('Failed to capture frame from video');
      }
      
      const formData = new FormData();
      formData.append('image', imageBlob, 'frame.jpg');
      formData.append('analysis_type', selectedCamera.type);
      
      const result = await fetch('http://localhost:8000/api/vision/analyze-frame', {
        method: 'POST',
        body: formData
      });
      
      const data = await result.json();
      
      if (data.success) {
        const resultData = data.data;
        
        // Store raw detections for canvas drawing
        setDetectionResults({
          detections: resultData.detections || [],
          timestamp: new Date()
        });
        
        const newAnalytics = {
          peopleCount: resultData.people_count || analytics.peopleCount,
          vehicleCount: resultData.total_vehicles || analytics.vehicleCount,
          vehicleTypes: resultData.vehicle_types || analytics.vehicleTypes,
          queueStatus: resultData.status || analytics.queueStatus,
          provider: data.provider || 'Unknown',
          lastUpdate: new Date().toLocaleTimeString()
        };
        
        setAnalytics(newAnalytics);
        
        // Thêm vào lịch sử (giới hạn 20 điểm dữ liệu gần nhất)
        setHistory(prev => {
          const newHistory = [...prev, {
            timestamp: new Date().toLocaleTimeString(),
            count: selectedCamera.type === 'people' ? newAnalytics.peopleCount : newAnalytics.vehicleCount
          }];
          return newHistory.slice(-20); // Giữ 20 điểm dữ liệu gần nhất
        });
        
        setError(null);
      } else {
        setError(data.message || 'Analysis failed');
      }
    } catch (err) {
      const errorMsg = err.message || 'Unknown error';
      
      // Check if it's a CORS error
      if (errorMsg.includes('CORS') || errorMsg.includes('tainted')) {
        setError('⚠️ CORS Error: Cannot analyze video from external source. Please use local video file or upload your own.');
      } else {
        setError('Analysis failed: ' + errorMsg);
      }
      
      console.error('Analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file && file.type.startsWith('video/')) {
      setNewCamera(prev => ({
        ...prev,
        file: file,
        source: 'file'
      }));
    } else {
      alert('Please select a valid video file');
    }
  };

  const addNewCamera = () => {
    if (!newCamera.name || (!newCamera.videoUrl && !newCamera.file)) {
      alert('Please fill in camera name and video source');
      return;
    }

    const camera = {
      id: cameras.length + 1,
      name: newCamera.name,
      location: newCamera.location || 'Custom Location',
      status: 'active',
      type: newCamera.type,
      source: newCamera.source
    };

    if (newCamera.source === 'file' && newCamera.file) {
      camera.fileBlob = newCamera.file;
      camera.fileName = newCamera.file.name;
    } else {
      camera.videoUrl = newCamera.videoUrl;
    }

    setCameras([...cameras, camera]);
    setShowAddCamera(false);
    setNewCamera({
      name: '',
      location: '',
      type: 'people',
      source: 'url',
      videoUrl: '',
      file: null
    });
    setSelectedCamera(camera);
    setHistory([]); // Reset lịch sử cho camera mới
  };

  const getProviderBadgeColor = (provider) => {
    if (provider === 'VNPT') return 'bg-blue-600';
    if (provider === 'YOLOv8') return 'bg-green-600';
    if (provider === 'HuggingFace') return 'bg-purple-600';
    return 'bg-gray-600';
  };

  // Tính toán thống kê thêm
  const getStats = () => {
    if (history.length === 0) return { avg: 0, max: 0, min: 0 };
    
    const counts = history.map(h => h.count);
    const sum = counts.reduce((a, b) => a + b, 0);
    return {
      avg: (sum / counts.length).toFixed(1),
      max: Math.max(...counts),
      min: Math.min(...counts)
    };
  };

  const stats = getStats();

  return (
    <div className="min-h-screen bg-gray-100 p-6">
      <canvas ref={canvasRef} style={{ display: 'none' }} />
      
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-3">
            <Camera className="w-8 h-8 text-blue-600" />
            Camera Monitoring - Live Video Analysis
          </h1>
          <p className="text-sm text-gray-600 mt-2">
            Realtime detection overlay - Analyzing frames every {detectionInterval/1000} seconds
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-1">
            <div className="bg-white rounded-xl shadow-md p-4 space-y-4">
              <div className="flex justify-between items-center">
                <h2 className="font-semibold text-gray-900">Cameras</h2>
                <button
                  onClick={() => setShowAddCamera(!showAddCamera)}
                  className="text-blue-600 hover:text-blue-700 text-sm flex items-center gap-1 transition-colors"
                >
                  <Upload className="w-4 h-4" />
                  Add
                </button>
              </div>

              {showAddCamera && (
                <div className="border rounded-lg p-3 space-y-3 bg-gray-50">
                  <input
                    type="text"
                    placeholder="Camera name"
                    value={newCamera.name}
                    onChange={e => setNewCamera({...newCamera, name: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  
                  <input
                    type="text"
                    placeholder="Location"
                    value={newCamera.location}
                    onChange={e => setNewCamera({...newCamera, location: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />

                  <select
                    value={newCamera.type}
                    onChange={e => setNewCamera({...newCamera, type: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value="people">People Detection</option>
                    <option value="vehicle">Vehicle Detection</option>
                  </select>

                  <div className="space-y-2">
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="radio"
                        checked={newCamera.source === 'url'}
                        onChange={() => setNewCamera({...newCamera, source: 'url', file: null})}
                        className="rounded text-blue-600"
                      />
                      <span className="text-sm">Video URL</span>
                    </label>
                    
                    {newCamera.source === 'url' && (
                      <input
                        type="text"
                        placeholder="https://example.com/video.mp4"
                        value={newCamera.videoUrl}
                        onChange={e => setNewCamera({...newCamera, videoUrl: e.target.value})}
                        className="w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                      />
                    )}

                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="radio"
                        checked={newCamera.source === 'file'}
                        onChange={() => setNewCamera({...newCamera, source: 'file', videoUrl: ''})}
                        className="rounded text-blue-600"
                      />
                      <span className="text-sm">Upload File</span>
                    </label>
                    
                    {newCamera.source === 'file' && (
                      <div>
                        <input
                          ref={fileInputRef}
                          type="file"
                          accept="video/*"
                          onChange={handleFileUpload}
                          className="hidden"
                        />
                        <button
                          onClick={() => fileInputRef.current?.click()}
                          className="w-full px-3 py-2 border-2 border-dashed rounded-lg text-sm hover:border-blue-500 hover:bg-blue-50 transition-colors"
                        >
                          {newCamera.file ? newCamera.file.name : 'Choose video file'}
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="flex gap-2">
                    <button
                      onClick={addNewCamera}
                      className="flex-1 px-3 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700 transition-colors"
                    >
                      Add Camera
                    </button>
                    <button
                      onClick={() => setShowAddCamera(false)}
                      className="flex-1 px-3 py-2 bg-gray-200 text-gray-700 rounded-lg text-sm hover:bg-gray-300 transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              <div className="space-y-2">
                {cameras.map(cam => (
                  <button
                    key={cam.id}
                    onClick={() => {
                      setSelectedCamera(cam);
                      setHistory([]); // Reset lịch sử khi chuyển camera
                    }}
                    className={`w-full p-3 rounded-lg text-left transition-colors shadow-sm ${
                      selectedCamera?.id === cam.id 
                        ? 'bg-blue-600 text-white' 
                        : 'bg-white hover:bg-gray-50'
                    }`}
                  >
                    <div className="font-medium text-sm">{cam.name}</div>
                    <div className="text-xs mt-1 opacity-80">{cam.location}</div>
                    {cam.source === 'file' && cam.fileName && (
                      <div className="text-xs mt-1 opacity-70 truncate">{cam.fileName}</div>
                    )}
                  </button>
                ))}
              </div>

              <div className="border-t pt-4 space-y-3">
                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={detectionEnabled}
                    onChange={e => setDetectionEnabled(e.target.checked)}
                    className="rounded text-blue-600"
                  />
                  <span className="text-sm">AI Detection</span>
                </label>

                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={showAnnotatedImage}
                    onChange={e => setShowAnnotatedImage(e.target.checked)}
                    className="rounded text-blue-600"
                  />
                  <span className="text-sm">Show Bounding Boxes</span>
                </label>

                <label className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={showAnalyticsChart}
                    onChange={e => setShowAnalyticsChart(e.target.checked)}
                    className="rounded text-blue-600"
                  />
                  <span className="text-sm">Show Analytics Chart</span>
                </label>

                <div>
                  <label className="text-sm text-gray-600 block mb-1">Analysis Interval</label>
                  <select
                    value={detectionInterval}
                    onChange={e => setDetectionInterval(Number(e.target.value))}
                    className="w-full px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                  >
                    <option value={3000}>3 seconds</option>
                    <option value={5000}>5 seconds</option>
                    <option value={8000}>8 seconds</option>
                    <option value={10000}>10 seconds</option>
                    <option value={15000}>15 seconds</option>
                  </select>
                </div>

                <button
                  onClick={analyzeCurrentFrame}
                  disabled={isAnalyzing}
                  className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 transition-colors"
                >
                  <RefreshCw className={`w-4 h-4 ${isAnalyzing ? 'animate-spin' : ''}`} />
                  Analyze Now
                </button>
              </div>
            </div>
          </div>

          <div className="lg:col-span-3 space-y-6">
            {selectedCamera && (
              <>
                <div className="bg-white rounded-xl shadow-md overflow-hidden">
                  <div className="p-4 border-b flex justify-between items-center bg-gray-50">
                    <div>
                      <h2 className="font-semibold text-lg">{selectedCamera.name}</h2>
                      <p className="text-sm text-gray-500">{selectedCamera.location}</p>
                    </div>
                    <div className="flex gap-2">
                      <span className={`px-3 py-1 rounded-full text-xs font-medium ${getProviderBadgeColor(analytics.provider)} text-white`}>
                        {analytics.provider}
                      </span>
                      {isAnalyzing && (
                        <span className="px-3 py-1 rounded-full text-xs bg-yellow-100 text-yellow-800 flex items-center gap-1">
                          <RefreshCw className="w-3 h-3 animate-spin" />
                          Analyzing...
                        </span>
                      )}
                    </div>
                  </div>
                  
                  <div className="relative aspect-video bg-black">
                    {/* Video Layer - Always visible */}
                    <video
                      ref={videoRef}
                      className="w-full h-full object-contain"
                      autoPlay
                      muted
                      loop
                      playsInline
                      controls
                      onError={(e) => {
                        console.error('Video error:', e);
                        setError('Failed to load video');
                      }}
                      onLoadedData={() => {
                        console.log('Video loaded successfully');
                        setError(null);
                      }}
                    />
                    
                    {/* Canvas Overlay for Bounding Boxes */}
                    <canvas
                      ref={overlayCanvasRef}
                      className="absolute top-0 left-0 w-full h-full pointer-events-none"
                      style={{ objectFit: 'contain' }}
                    />
                    
                    {/* Detection Status Badge */}
                    {showAnnotatedImage && detectionResults.detections.length > 0 && (
                      <div className="absolute top-4 left-4 bg-green-600/90 backdrop-blur-sm text-white px-3 py-1 rounded-lg text-sm flex items-center gap-2 shadow-lg">
                        <Eye className="w-4 h-4" />
                        Live Detection ({detectionResults.detections.length} objects)
                      </div>
                    )}
                    
                    {/* Stats Overlay */}
                    <div className="absolute top-4 right-4">
                      {selectedCamera.type === 'people' && (
                        <div className="bg-black/60 backdrop-blur-sm text-white px-4 py-2 rounded-lg shadow-lg">
                          <div className="flex items-center gap-2">
                            <Users className="w-5 h-5" />
                            <span className="text-2xl font-bold">{analytics.peopleCount}</span>
                          </div>
                          <div className="text-xs opacity-80">People</div>
                        </div>
                      )}
                      
                      {selectedCamera.type === 'vehicle' && (
                        <div className="bg-black/60 backdrop-blur-sm text-white px-4 py-2 rounded-lg shadow-lg">
                          <div className="flex items-center gap-2">
                            <Car className="w-5 h-5" />
                            <span className="text-2xl font-bold">{analytics.vehicleCount}</span>
                          </div>
                          <div className="text-xs opacity-80">Vehicles</div>
                        </div>
                      )}
                    </div>

                    {analytics.lastUpdate && (
                      <div className="absolute bottom-4 left-4 bg-black/60 backdrop-blur-sm text-white px-3 py-1 rounded-lg text-xs shadow-lg flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        Last Analysis: {analytics.lastUpdate}
                      </div>
                    )}
                  </div>
                </div>

                {error && (
                  <div className="bg-red-50 border border-red-200 rounded-xl p-4 shadow-sm">
                    <div className="flex items-start gap-2">
                      <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                      <div>
                        <p className="text-sm text-red-800 font-medium">{error}</p>
                        {error.includes('CORS') && (
                          <div className="mt-2 text-xs text-red-700 space-y-1">
                            <p>💡 <strong>Solutions:</strong></p>
                            <ul className="list-disc ml-5 space-y-1">
                              <li>Upload a local video file using the "Add Camera" button</li>
                              <li>Use CORS-enabled video URLs</li>
                              <li>For Shutterstock/external videos, download first then upload</li>
                            </ul>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {selectedCamera.type === 'people' ? (
                    <>
                      <div className="bg-white rounded-xl shadow-md p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Users className="w-5 h-5 text-blue-600" />
                          <p className="text-sm text-gray-600">People Detected</p>
                        </div>
                        <p className="text-3xl font-bold">{analytics.peopleCount}</p>
                        <p className="text-xs text-gray-500 mt-1">
                          {detectionResults.detections.length} detections
                        </p>
                      </div>
                      <div className="bg-white rounded-xl shadow-md p-4">
                        <p className="text-sm text-gray-600 mb-2">Status</p>
                        <span className={`px-3 py-1 rounded-full text-sm ${
                          analytics.queueStatus === 'crowded' ? 'bg-red-100 text-red-800' :
                          analytics.queueStatus === 'moderate' ? 'bg-yellow-100 text-yellow-800' :
                          'bg-green-100 text-green-800'
                        }`}>
                          {analytics.queueStatus}
                        </span>
                      </div>
                      <div className="bg-white rounded-xl shadow-md p-4">
                        <p className="text-sm text-gray-600 mb-2">Analyses</p>
                        <p className="text-3xl font-bold">{analysisCountRef.current}</p>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="bg-white rounded-xl shadow-md p-4">
                        <div className="flex items-center gap-2 mb-2">
                          <Car className="w-5 h-5 text-blue-600" />
                          <p className="text-sm text-gray-600">Vehicles</p>
                        </div>
                        <p className="text-3xl font-bold">{analytics.vehicleCount}</p>
                        <p className="text-xs text-gray-500 mt-1">
                          {detectionResults.detections.length} detections
                        </p>
                      </div>
                      <div className="bg-white rounded-xl shadow-md p-4 md:col-span-2">
                        <p className="text-sm text-gray-600 mb-2">Vehicle Types</p>
                        <div className="space-y-1">
                          {Object.entries(analytics.vehicleTypes).length > 0 ? (
                            Object.entries(analytics.vehicleTypes).map(([type, count]) => (
                              <div key={type} className="flex justify-between text-sm">
                                <span className="capitalize">{type}</span>
                                <span className="font-semibold">{count}</span>
                              </div>
                            ))
                          ) : (
                            <p className="text-sm text-gray-400">No vehicles detected</p>
                          )}
                        </div>
                      </div>
                    </>
                  )}
                </div>

                {/* Detection Details */}
                {detectionResults.detections.length > 0 && (
                  <div className="bg-white rounded-xl shadow-md p-4">
                    <h3 className="font-semibold mb-3 flex items-center gap-2">
                      <Eye className="w-4 h-4 text-blue-600" />
                      Detection Details ({detectionResults.detections.length})
                    </h3>
                    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2 max-h-40 overflow-y-auto">
                      {detectionResults.detections.map((det, idx) => (
                        <div key={idx} className="text-xs bg-gray-50 px-2 py-1 rounded flex justify-between items-center">
                          <span className="capitalize font-medium">{det.label}</span>
                          <span className="text-gray-600">{(det.score * 100).toFixed(0)}%</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Phân tích số liệu thêm */}
                {showAnalyticsChart && history.length > 1 && (
                  <div className="bg-white rounded-xl shadow-md p-4">
                    <h3 className="font-semibold mb-3 flex items-center gap-2">
                      <BarChart2 className="w-4 h-4 text-blue-600" />
                      Advanced Analytics
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                      <div className="p-3 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600">Average Count</p>
                        <p className="text-xl font-bold">{stats.avg}</p>
                      </div>
                      <div className="p-3 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600">Max Count</p>
                        <p className="text-xl font-bold">{stats.max}</p>
                      </div>
                      <div className="p-3 bg-gray-50 rounded-lg">
                        <p className="text-sm text-gray-600">Min Count</p>
                        <p className="text-xl font-bold">{stats.min}</p>
                      </div>
                    </div>
                    <canvas 
                      ref={chartCanvasRef} 
                      width={800} 
                      height={300} 
                      className="w-full"
                    />
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default CameraMonitoring;