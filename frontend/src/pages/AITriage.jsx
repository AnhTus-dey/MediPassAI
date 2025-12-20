// AITriage.jsx (Edited)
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
    inputRef.current?.focus();
  }, [messages]);

  useEffect(() => {
    if (startTime && !triageResult) {
      const timer = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);
      return () => clearInterval(timer);
    }
  }, [startTime, triageResult]);

  const addMessage = (text, sender) => {
    setMessages(prev => [...prev, { text, sender }]);
  };

  const handleSendMessage = async (msg) => {
    addMessage(msg, 'user');
    setInput('');
    setLoading(true);

    try {
      const res = await axios.post('http://localhost:8000/api/vnpt/smartbot/chat', {
        message: msg,
        patient_id: 'guest',
        session_id: 'session_' + Date.now()
      });
      addMessage(res.data.response, 'bot');
      // Cập nhật triageResult từ res.data nếu có
      setTriageResult({
        department: 'Internal Medicine',  // Mock or from res
        priority: 'normal',
        recommended_tests: ['Blood Test'],
        ai_reasoning: res.data.response,
        confidence: 95
      });
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleSymptomSelect = (symptom) => {
    handleSendMessage(symptom.value);
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 to-indigo-900 text-white">
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Left: Agent Workflow */}
          <div className="space-y-6">
            <h1 className="text-3xl font-bold mb-6">AI Triage Agent</h1>
            
            {agentWorkflow.map((step, index) => (
              <div
                key={step.id}
                className={`p-6 rounded-xl bg-gradient-to-r ${step.color} opacity-70 ${
                  index < currentStep ? 'opacity-100' : ''
                } transition-all duration-500`}
              >
                <div className="flex items-center gap-4">
                  <div className="text-4xl">{step.icon}</div>
                  <div>
                    <h3 className="text-xl font-bold">{step.name}</h3>
                    <p className="text-sm">{step.description}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Right: Chat Interface */}
          <div className="flex flex-col h-[80vh]">
            <div className="flex-1 overflow-y-auto space-y-4 p-4 bg-white/5 rounded-xl backdrop-blur-md">
              {messages.map((msg, idx) => (
                <div
                  key={idx}
                  className={`max-w-[80%] ${
                    msg.sender === 'user' ? 'ml-auto bg-purple-600' : 'bg-indigo-600'
                  } rounded-lg p-3 animate-fadeIn`}
                >
                  {msg.text}
                </div>
              ))}
              {loading && (
                <div className="bg-indigo-600 rounded-lg p-3 inline-block">
                  <div className="flex gap-2">
                    <div className="w-2 h-2 bg-white rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-white rounded-full animate-bounce delay-100" />
                    <div className="w-2 h-2 bg-white rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="mt-4 space-y-4">
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyPress={e => e.key === 'Enter' && handleSendMessage(input)}
                placeholder="Describe your symptoms..."
                className="w-full p-4 bg-white/10 rounded-xl border border-white/20 focus:outline-none focus:border-purple-400 placeholder-purple-200"
              />
              
              <div className="grid grid-cols-3 gap-2">
                {symptoms.map(sym => (
                  <button
                    key={sym.value}
                    onClick={() => handleSymptomSelect(sym)}
                    className="p-2 bg-white/10 rounded-lg hover:bg-white/20 transition-colors"
                  >
                    {sym.text}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Results Panel */}
        {triageResult && (
          <div className="mt-8 p-6 bg-white/10 rounded-xl backdrop-blur-md space-y-6 animate-slideDown">
            <h2 className="text-2xl font-bold">Triage Assessment</h2>
            
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="p-4 bg-gradient-to-r from-red-500/20 to-purple-500/20 rounded-xl">
                <p className="text-sm mb-2">Recommended Department</p>
                <p className="text-xl font-bold">{triageResult.department}</p>
              </div>
              
              <div className="p-4 bg-gradient-to-r from-yellow-500/20 to-orange-500/20 rounded-xl">
                <p className="text-sm mb-2">Priority Level</p>
                <p className="text-xl font-bold capitalize">{triageResult.priority}</p>
              </div>
              
              <div className="p-4 bg-gradient-to-r from-green-500/20 to-blue-500/20 rounded-xl">
                <p className="text-sm mb-2">Recommended Tests</p>
                <p className="text-xl font-bold">{triageResult.recommended_tests.length}</p>
              </div>
            </div>

            <div className="p-4 bg-white/5 rounded-xl">
              <p className="text-sm mb-2">AI Confidence</p>
              <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-green-400 to-blue-400"
                  style={{ width: `${triageResult.confidence}%` }}
                />
              </div>
              <p className="text-right text-sm mt-1">{triageResult.confidence}%</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AITriage;