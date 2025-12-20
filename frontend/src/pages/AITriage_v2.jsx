import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';

const AITriage = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [agentSteps, setAgentSteps] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [triageResult, setTriageResult] = useState(null);
  const [startTime, setStartTime] = useState(null);
  const [elapsedTime, setElapsedTime] = useState(0);
  
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const symptoms = [
    { text: '🤒 Sốt cao', value: 'Sốt cao >39°C' },
    { text: '😷 Ho nhiều', value: 'Ho liên tục, đau họng' },
    { text: '🤕 Đau đầu', value: 'Đau đầu dữ dội' },
    { text: '😖 Đau bụng', value: 'Đau bụng, buồn nôn' },
    { text: '💔 Đau ngực', value: 'Đau ngực trái, khó thở' },
    { text: '😰 Chóng mặt', value: 'Chóng mặt, mệt mỏi' },
  ];

  const agentWorkflow = [
    { 
      id: 1, 
      name: 'Perceive',
      icon: '👂',
      description: 'Collecting symptoms from patient',
      color: 'from-blue-500 to-cyan-500'
    },
    { 
      id: 2, 
      name: 'Reason',
      icon: '🧠',
      description: 'Analyzing severity and medical risks',
      color: 'from-purple-500 to-pink-500'
    },
    { 
      id: 3, 
      name: 'Plan',
      icon: '📋',
      description: 'Creating triage action plan',
      color: 'from-green-500 to-emerald-500'
    },
    { 
      id: 4, 
      name: 'Act',
      icon: '⚡',
      description: 'Recommending department and tests',
      color: 'from-orange-500 to-red-500'
    },
    { 
      id: 5, 
      name: 'Memory',
      icon: '💾',
      description: 'Storing report for doctor review',
      color: 'from-indigo-500 to-purple-500'
    }
  ];

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    if (startTime && !triageResult) {
      const timer = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);
      return () => clearInterval(timer);
    }
  }, [startTime, triageResult]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const sendMessage = async (text) => {
    if (!text.trim()) return;
    
    if (!startTime) setStartTime(Date.now());
    
    const userMessage = { role: 'user', content: text, timestamp: new Date() };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    // Start AI Agent workflow
    setAgentSteps([]);
    setCurrentStep(0);

    // Simulate agent steps
    for (let i = 0; i < agentWorkflow.length; i++) {
      await new Promise(resolve => setTimeout(resolve, 600));
      setCurrentStep(i + 1);
      setAgentSteps(prev => [...prev, agentWorkflow[i].id]);
    }

    // Get AI response
    try {
      const token = localStorage.getItem('token');
      const response = await axios.post(
        'http://localhost:8000/api/vnpt/smartbot/chat',
        { message: text, context: 'medical_triage' },
        { headers: { Authorization: `Bearer ${token}` }}
      );

      const aiMessage = { role: 'assistant', content: response.data.response, timestamp: new Date() };
      setMessages(prev => [...prev, aiMessage]);

      // Check if we have enough info to generate triage
      if (messages.length >= 2) {
        generateTriageResult(text);
      }
    } catch (err) {
      console.error('AI error:', err);
      // Demo response
      const demoResponse = getDemoResponse(text);
      const aiMessage = { role: 'assistant', content: demoResponse, timestamp: new Date() };
      setMessages(prev => [...prev, aiMessage]);

      if (messages.length >= 2) {
        generateTriageResult(text);
      }
    }

    setLoading(false);
    inputRef.current?.focus();
  };

  const getDemoResponse = (text) => {
    if (text.includes('sốt') || text.includes('Sốt')) {
      return 'Tôi hiểu bạn đang bị sốt. Bạn có thêm triệu chứng nào khác như ho, đau họng, hoặc khó thở không?';
    } else if (text.includes('đau ngực') || text.includes('Đau ngực')) {
      return 'Đau ngực là triệu chứng nghiêm trọng. Bạn có cảm thấy khó thở, vã mồ hôi, hoặc đau lan ra cánh tay không?';
    } else if (text.includes('đau đầu') || text.includes('Đau đầu')) {
      return 'Đau đầu là triệu chứng phổ biến. Bạn bị đau đầu kéo dài bao lâu rồi? Có buồn nôn không?';
    }
    return 'Cảm ơn bạn đã chia sẻ. Hãy cho tôi biết thêm về triệu chứng của bạn để tôi có thể hỗ trợ tốt hơn.';
  };

  const generateTriageResult = (lastSymptom) => {
    setTimeout(() => {
      let result;
      
      if (lastSymptom.includes('đau ngực') || lastSymptom.includes('Đau ngực')) {
        result = {
          priority: 'URGENT',
          priorityColor: 'from-red-600 to-pink-600',
          department: 'Emergency Cardiology',
          queueNumber: 'E-001',
          waitTime: '<10 minutes',
          recommendedTests: ['ECG', 'Troponin Test', 'Chest X-Ray'],
          doctorNotes: 'Possible cardiac event. Immediate attention required.',
          confidence: 95
        };
      } else if (lastSymptom.includes('sốt') || lastSymptom.includes('Sốt')) {
        result = {
          priority: 'HIGH',
          priorityColor: 'from-orange-500 to-yellow-500',
          department: 'Internal Medicine',
          queueNumber: 'H-012',
          waitTime: '15-20 minutes',
          recommendedTests: ['Complete Blood Count', 'COVID-19 Test', 'Throat Swab'],
          doctorNotes: 'Monitor for respiratory symptoms. Check for infectious disease.',
          confidence: 92
        };
      } else {
        result = {
          priority: 'MEDIUM',
          priorityColor: 'from-blue-500 to-cyan-500',
          department: 'General Medicine',
          queueNumber: 'M-023',
          waitTime: '30-45 minutes',
          recommendedTests: ['Basic Health Check', 'Blood Pressure'],
          doctorNotes: 'Standard consultation recommended.',
          confidence: 88
        };
      }

      setTriageResult(result);
      
      const resultMessage = {
        role: 'system',
        content: 'Triage assessment complete! See results below.',
        timestamp: new Date(),
        isResult: true
      };
      setMessages(prev => [...prev, resultMessage]);
    }, 1000);
  };

  const resetChat = () => {
    setMessages([]);
    setInput('');
    setAgentSteps([]);
    setCurrentStep(0);
    setTriageResult(null);
    setStartTime(null);
    setElapsedTime(0);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-900 via-purple-900 to-pink-900">
      {/* Animated background */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div className="absolute w-96 h-96 bg-blue-500/10 rounded-full blur-3xl top-0 left-1/4 animate-pulse"></div>
        <div className="absolute w-96 h-96 bg-purple-500/10 rounded-full blur-3xl bottom-0 right-1/4 animate-pulse" style={{animationDelay: '1s'}}></div>
      </div>

      <div className="relative z-10 container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-5xl font-bold text-white mb-3 tracking-tight">
            AI Triage Assistant
          </h1>
          <p className="text-2xl text-purple-200 font-light">
            Powered by AI Agent Architecture
          </p>
          
          {startTime && !triageResult && (
            <div className="mt-4 inline-flex items-center gap-3 bg-white/10 backdrop-blur-xl px-6 py-3 rounded-full border border-white/20">
              <div className="w-2.5 h-2.5 bg-green-400 rounded-full animate-pulse"></div>
              <span className="text-white text-xl font-mono font-bold">
                {formatTime(elapsedTime)}
              </span>
            </div>
          )}
        </div>

        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left: AI Agent Workflow */}
          <div className="lg:col-span-1 space-y-4">
            <div className="bg-white/10 backdrop-blur-2xl rounded-2xl border border-white/20 p-6">
              <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <span className="text-2xl">🤖</span>
                AI Agent Workflow
              </h2>
              
              <div className="space-y-3">
                {agentWorkflow.map((step, index) => (
                  <div
                    key={step.id}
                    className={`relative p-4 rounded-xl transition-all duration-500 ${
                      agentSteps.includes(step.id)
                        ? `bg-gradient-to-r ${step.color} shadow-lg scale-105`
                        : 'bg-white/5 scale-100'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className={`text-3xl transition-transform duration-500 ${
                        agentSteps.includes(step.id) ? 'scale-110' : 'scale-100'
                      }`}>
                        {step.icon}
                      </div>
                      <div className="flex-1">
                        <div className="font-bold text-white text-lg">
                          {step.name}
                        </div>
                        <div className={`text-sm ${
                          agentSteps.includes(step.id) ? 'text-white' : 'text-purple-200'
                        }`}>
                          {step.description}
                        </div>
                      </div>
                      {agentSteps.includes(step.id) && (
                        <div className="text-white text-xl animate-bounce">
                          ✓
                        </div>
                      )}
                    </div>
                    
                    {currentStep === step.id && !agentSteps.includes(step.id) && (
                      <div className="absolute inset-0 rounded-xl border-2 border-white animate-pulse"></div>
                    )}
                  </div>
                ))}
              </div>

              {triageResult && (
                <div className="mt-6 p-4 bg-green-500/20 rounded-xl border border-green-400/30">
                  <div className="flex items-center gap-2 text-green-300">
                    <svg className="w-6 h-6" fill="currentColor" viewBox="0 0 24 24">
                      <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                    </svg>
                    <span className="font-bold">Workflow Complete!</span>
                  </div>
                </div>
              )}
            </div>

            {/* Quick Symptoms */}
            <div className="bg-white/10 backdrop-blur-2xl rounded-2xl border border-white/20 p-6">
              <h2 className="text-lg font-bold text-white mb-4">
                Quick Symptoms
              </h2>
              <div className="grid grid-cols-2 gap-2">
                {symptoms.map((symptom, index) => (
                  <button
                    key={index}
                    onClick={() => sendMessage(symptom.value)}
                    disabled={loading}
                    className="px-3 py-2 bg-white/5 hover:bg-white/10 border border-white/20 hover:border-white/40 rounded-lg text-white text-sm font-medium transition-all duration-200 hover:scale-105 disabled:opacity-50"
                  >
                    {symptom.text}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Middle: Chat */}
          <div className="lg:col-span-1">
            <div className="bg-white/10 backdrop-blur-2xl rounded-2xl border border-white/20 h-[calc(100vh-16rem)] flex flex-col">
              {/* Chat Header */}
              <div className="p-6 border-b border-white/20">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-purple-500 rounded-full flex items-center justify-center text-2xl">
                      🤖
                    </div>
                    <div>
                      <div className="font-bold text-white">AI Medical Assistant</div>
                      <div className="text-sm text-green-300 flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                        Online
                      </div>
                    </div>
                  </div>
                  {messages.length > 0 && (
                    <button
                      onClick={resetChat}
                      className="px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg text-white text-sm font-medium transition-all"
                    >
                      Reset
                    </button>
                  )}
                </div>
              </div>

              {/* Messages */}
              <div className="flex-1 overflow-y-auto p-6 space-y-4">
                {messages.length === 0 && (
                  <div className="text-center py-12">
                    <div className="text-6xl mb-4">💬</div>
                    <p className="text-purple-200 text-lg">
                      Hi! I'm your AI medical assistant.
                      <br />
                      Tell me about your symptoms.
                    </p>
                  </div>
                )}

                {messages.map((msg, index) => (
                  <div
                    key={index}
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} ${
                      msg.isResult ? 'justify-center' : ''
                    }`}
                  >
                    {msg.isResult ? (
                      <div className="w-full p-4 bg-gradient-to-r from-green-500/20 to-blue-500/20 rounded-xl border border-white/30 text-center">
                        <div className="text-white font-bold text-lg">{msg.content}</div>
                      </div>
                    ) : (
                      <div
                        className={`max-w-[80%] p-4 rounded-2xl ${
                          msg.role === 'user'
                            ? 'bg-gradient-to-br from-blue-600 to-purple-600 text-white'
                            : 'bg-white/10 backdrop-blur-xl text-white border border-white/20'
                        }`}
                      >
                        <p className="whitespace-pre-wrap">{msg.content}</p>
                        <div className={`text-xs mt-2 ${
                          msg.role === 'user' ? 'text-blue-100' : 'text-purple-200'
                        }`}>
                          {msg.timestamp.toLocaleTimeString()}
                        </div>
                      </div>
                    )}
                  </div>
                ))}

                {loading && (
                  <div className="flex justify-start">
                    <div className="bg-white/10 backdrop-blur-xl rounded-2xl p-4 border border-white/20">
                      <div className="flex gap-2">
                        <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce"></div>
                        <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                        <div className="w-2 h-2 bg-purple-400 rounded-full animate-bounce" style={{animationDelay: '0.4s'}}></div>
                      </div>
                    </div>
                  </div>
                )}

                <div ref={messagesEndRef} />
              </div>

              {/* Input */}
              <div className="p-6 border-t border-white/20">
                <div className="flex gap-3">
                  <input
                    ref={inputRef}
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage(input)}
                    placeholder="Describe your symptoms..."
                    disabled={loading}
                    className="flex-1 px-4 py-3 bg-white/10 border border-white/20 rounded-xl text-white placeholder-purple-300 focus:outline-none focus:border-purple-400 backdrop-blur-xl disabled:opacity-50"
                  />
                  <button
                    onClick={() => sendMessage(input)}
                    disabled={loading || !input.trim()}
                    className="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white font-bold rounded-xl transition-all duration-200 hover:scale-105 disabled:opacity-50 disabled:hover:scale-100"
                  >
                    Send
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Right: Triage Result */}
          <div className="lg:col-span-1">
            <div className="bg-white/10 backdrop-blur-2xl rounded-2xl border border-white/20 p-6">
              <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <span className="text-2xl">📋</span>
                Triage Assessment
              </h2>

              {triageResult ? (
                <div className="space-y-4 animate-fadeIn">
                  {/* Priority */}
                  <div className={`p-4 rounded-xl bg-gradient-to-r ${triageResult.priorityColor}`}>
                    <div className="text-white text-sm mb-1">Priority Level</div>
                    <div className="text-white text-3xl font-bold">
                      {triageResult.priority}
                    </div>
                  </div>

                  {/* Department */}
                  <div className="p-4 bg-white/5 rounded-xl border border-white/20">
                    <div className="text-purple-200 text-sm mb-2">Recommended Department</div>
                    <div className="text-white text-xl font-bold">{triageResult.department}</div>
                  </div>

                  {/* Queue Info */}
                  <div className="grid grid-cols-2 gap-4">
                    <div className="p-4 bg-white/5 rounded-xl border border-white/20">
                      <div className="text-purple-200 text-sm mb-2">Queue Number</div>
                      <div className="text-white text-2xl font-mono font-bold">{triageResult.queueNumber}</div>
                    </div>
                    <div className="p-4 bg-white/5 rounded-xl border border-white/20">
                      <div className="text-purple-200 text-sm mb-2">Wait Time</div>
                      <div className="text-white text-2xl font-bold">{triageResult.waitTime}</div>
                    </div>
                  </div>

                  {/* Tests */}
                  <div className="p-4 bg-white/5 rounded-xl border border-white/20">
                    <div className="text-purple-200 text-sm mb-3">Recommended Tests</div>
                    <div className="space-y-2">
                      {triageResult.recommendedTests.map((test, index) => (
                        <div key={index} className="flex items-center gap-2 text-white">
                          <div className="w-2 h-2 bg-green-400 rounded-full"></div>
                          <span>{test}</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Doctor Notes */}
                  <div className="p-4 bg-blue-500/10 rounded-xl border border-blue-400/30">
                    <div className="text-blue-200 text-sm mb-2">Doctor Notes</div>
                    <div className="text-white">{triageResult.doctorNotes}</div>
                  </div>

                  {/* Confidence */}
                  <div className="p-4 bg-white/5 rounded-xl border border-white/20">
                    <div className="flex justify-between mb-2">
                      <span className="text-purple-200 text-sm">AI Confidence</span>
                      <span className="text-green-300 font-bold">{triageResult.confidence}%</span>
                    </div>
                    <div className="h-3 bg-white/10 rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-gradient-to-r from-green-500 to-emerald-400 rounded-full transition-all duration-1000"
                        style={{width: `${triageResult.confidence}%`}}
                      ></div>
                    </div>
                  </div>

                  {/* Time Saved */}
                  <div className="p-4 bg-gradient-to-r from-green-500/20 to-blue-500/20 rounded-xl border border-white/30">
                    <div className="text-center">
                      <div className="text-white text-sm mb-2">Total Assessment Time</div>
                      <div className="text-white text-4xl font-mono font-bold mb-2">
                        {formatTime(elapsedTime)}
                      </div>
                      <div className="text-green-300 text-lg font-bold">
                        vs 15 min traditional (87% faster!)
                      </div>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-12">
                  <div className="text-6xl mb-4 opacity-50">📋</div>
                  <p className="text-purple-200">
                    Start chatting to get
                    <br />
                    your triage assessment
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      <style jsx>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }
        
        .animate-fadeIn {
          animation: fadeIn 0.6s ease-out;
        }
      `}</style>
    </div>
  );
};

export default AITriage;
