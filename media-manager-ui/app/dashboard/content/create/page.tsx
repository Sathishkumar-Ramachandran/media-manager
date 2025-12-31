"use client";

import React, { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { API_URL } from '@/lib/config';
import { 
  Layout, 
  MessageSquare, 
  FileText, 
  Mic, 
  Globe, 
  Calendar as CalendarIcon, 
  CheckCircle, 
  Loader2,
  ArrowRight,
  ArrowLeft,
  Send,
  Upload,
  Image as ImageIcon,
  Sparkles,
  Bot,
  User
} from "lucide-react";

// --- API Client ---
const getAuthHeaders = () => {
  const token = localStorage.getItem('token');
  return {
    "Content-Type": "application/json",
    "Authorization": `Bearer ${token}`
  };
};

const api = {
  createFlow: async (data: any) => {
    const res = await fetch(`${API_URL}/content/create_flow`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify(data),
    });
    if (res.status === 401) {
      window.location.href = '/login';
      throw new Error("Unauthorized");
    }
    return res.json();
  },
  submitAnswers: async (sessionId: number, answer: string) => {
    const res = await fetch(`${API_URL}/content/agent_session/${sessionId}/answers`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ answers: answer }),
    });
    if (res.status === 401) {
      window.location.href = '/login';
      throw new Error("Unauthorized");
    }
    return res.json();
  },
  createVersion: async (contentId: number, scriptText: string) => {
    const res = await fetch(`${API_URL}/content/${contentId}/versions`, {
      method: "POST",
      headers: getAuthHeaders(),
      body: JSON.stringify({ script_text: scriptText, ai_generated: true }),
    });
    if (res.status === 401) {
      window.location.href = '/login';
      throw new Error("Unauthorized");
    }
    return res.json();
  }
};

// --- Components ---

const StepIndicator = ({ currentStep, steps }: { currentStep: number, steps: string[] }) => (
  <div className="flex items-center justify-center mb-12">
    {steps.map((step, idx) => (
      <div key={idx} className="flex items-center">
        <div className="flex flex-col items-center relative z-10">
          <div className={`w-12 h-12 rounded-full flex items-center justify-center border-2 transition-all duration-300 ${
            idx <= currentStep 
              ? "bg-gradient-to-r from-blue-600 to-indigo-600 border-transparent text-white shadow-lg scale-110" 
              : "bg-white border-gray-200 text-gray-300"
          }`}>
            {idx < currentStep ? <CheckCircle size={24} /> : <span className="font-bold">{idx + 1}</span>}
          </div>
          <span className={`text-sm mt-3 font-medium transition-colors duration-300 ${idx <= currentStep ? "text-gray-900" : "text-gray-400"}`}>
            {step}
          </span>
        </div>
        {idx < steps.length - 1 && (
          <div className={`w-24 h-0.5 mx-4 transition-colors duration-300 ${idx < currentStep ? "bg-blue-600" : "bg-gray-200"}`} />
        )}
      </div>
    ))}
  </div>
);

interface ChatMessage {
  role: 'agent' | 'user';
  content: string;
}

export default function ContentCreatePage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [loading, setLoading] = useState(false);
  
  // State
  const [contentId, setContentId] = useState<number | null>(null);
  const [sessionId, setSessionId] = useState<number | null>(null);
  
  // Form Data
  const [title, setTitle] = useState("");
  const [startPrompt, setStartPrompt] = useState("");
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [currentInput, setCurrentInput] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [isListening, setIsListening] = useState(false);
  
  const chatEndRef = useRef<HTMLDivElement>(null);

  const toggleListening = () => {
    if (isListening) {
      setIsListening(false);
      return;
    }

    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Your browser does not support speech recognition.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
      setIsListening(true);
    };

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setCurrentInput((prev) => prev + (prev ? " " : "") + transcript);
      setIsListening(false);
    };

    recognition.onerror = (event: any) => {
      console.error("Speech recognition error", event.error);
      setIsListening(false);
    };

    recognition.onend = () => {
      setIsListening(false);
    };

    recognition.start();
  };

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatHistory]);

  const handleStartSession = async () => {
    if (!title || !startPrompt) return;
    setLoading(true);
    try {
      const res = await api.createFlow({ title, start_prompt: startPrompt });
      setContentId(res.content_id);
      setSessionId(res.agent_session_id);
      setChatHistory([
        { role: 'user', content: startPrompt },
        { role: 'agent', content: res.response }
      ]);
      setStep(1);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!currentInput.trim() || !sessionId) return;
    
    const userMsg = currentInput;
    setChatHistory(prev => [...prev, { role: 'user', content: userMsg }]);
    setCurrentInput("");
    setLoading(true);

    try {
      const res = await api.submitAnswers(sessionId, userMsg);
      setChatHistory(prev => [...prev, { role: 'agent', content: res.response }]);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateDraft = async () => {
    // Find the last agent message as the script candidate
    const lastAgentMsg = [...chatHistory].reverse().find(m => m.role === 'agent');
    if (lastAgentMsg && contentId) {
      setLoading(true);
      try {
        const res = await api.createVersion(contentId, lastAgentMsg.content);
        router.push(`/dashboard/studio?content_id=${contentId}&version_id=${res.id}`);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-8">
      <div className="mb-12 text-center">
        <h1 className="text-4xl font-extrabold text-gray-900 tracking-tight">
          Create <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">Magic</span> Content
        </h1>
        <p className="text-lg text-gray-500 mt-3 max-w-2xl mx-auto">
          Collaborate with our AI Creative Director to craft the perfect script, then bring it to life with voice and translation.
        </p>
      </div>

      <StepIndicator 
        currentStep={step} 
        steps={["Concept", "Refinement", "Studio"]} 
      />

      <div className="bg-white rounded-2xl shadow-xl border border-gray-100 overflow-hidden min-h-[600px] flex flex-col transition-all duration-500">
        
        {/* Step 0: Concept */}
        {step === 0 && (
          <div className="p-10 max-w-3xl mx-auto w-full flex-1 flex flex-col justify-center animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div className="space-y-8">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">Project Title</label>
                <input
                  type="text"
                  className="w-full p-4 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all outline-none text-lg"
                  placeholder="e.g., Q4 Product Launch Announcement"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                />
              </div>
              
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-2">What's your vision?</label>
                <div className="relative">
                  <textarea
                    className="w-full p-4 bg-gray-50 border border-gray-200 rounded-xl h-48 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all outline-none resize-none"
                    placeholder="Describe your idea, target audience, key message, and desired tone. The more details, the better!"
                    value={startPrompt}
                    onChange={(e) => setStartPrompt(e.target.value)}
                  />
                  <div className="absolute bottom-4 right-4 flex gap-2">
                    <button className="p-2 bg-white rounded-lg shadow-sm border border-gray-200 hover:bg-gray-50 text-gray-500 transition-colors" title="Upload Context (Image/PDF)">
                      <Upload size={18} />
                    </button>
                    <button className="p-2 bg-white rounded-lg shadow-sm border border-gray-200 hover:bg-gray-50 text-gray-500 transition-colors" title="Generate Ideas">
                      <Sparkles size={18} />
                    </button>
                  </div>
                </div>
              </div>

              <button
                onClick={handleStartSession}
                disabled={loading || !title || !startPrompt}
                className="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white py-4 rounded-xl font-bold text-lg hover:shadow-lg hover:scale-[1.01] transition-all disabled:opacity-50 disabled:hover:scale-100 flex items-center justify-center gap-3"
              >
                {loading ? <Loader2 className="animate-spin" /> : "Start Brainstorming"} <ArrowRight size={20} />
              </button>
            </div>
          </div>
        )}

        {/* Step 1: Refinement (Chat) */}
        {step === 1 && (
          <div className="flex flex-col h-[700px] animate-in fade-in duration-500">
            {/* Chat Header */}
            <div className="bg-gray-50 border-b border-gray-200 p-4 flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-full flex items-center justify-center text-white shadow-md">
                  <Bot size={20} />
                </div>
                <div>
                  <h3 className="font-bold text-gray-900">Creative Director AI</h3>
                  <p className="text-xs text-gray-500 flex items-center gap-1">
                    <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" /> Online
                  </p>
                </div>
              </div>
              <button className="text-sm text-gray-500 hover:text-gray-900 underline">
                Reset Session
              </button>
            </div>

            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-white">
              {chatHistory.map((msg, idx) => (
                <div key={idx} className={`flex gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                  <div className={`w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center ${
                    msg.role === 'user' ? 'bg-gray-200 text-gray-600' : 'bg-indigo-100 text-indigo-600'
                  }`}>
                    {msg.role === 'user' ? <User size={16} /> : <Bot size={16} />}
                  </div>
                  <div className={`max-w-[80%] p-5 rounded-2xl shadow-sm ${
                    msg.role === 'user' 
                      ? 'bg-blue-600 text-white rounded-tr-none' 
                      : 'bg-gray-50 border border-gray-100 text-gray-800 rounded-tl-none'
                  }`}>
                    <div className="whitespace-pre-wrap text-sm leading-relaxed">{msg.content}</div>
                  </div>
                </div>
              ))}
              {loading && (
                <div className="flex gap-4">
                  <div className="w-8 h-8 bg-indigo-100 text-indigo-600 rounded-full flex-shrink-0 flex items-center justify-center">
                    <Bot size={16} />
                  </div>
                  <div className="bg-gray-50 border border-gray-100 p-4 rounded-2xl rounded-tl-none flex items-center gap-2">
                    <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
                    <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-100" />
                    <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Input Area */}
            <div className="p-6 bg-gray-50 border-t border-gray-200">
              <div className="flex gap-3 mb-4">
                <div className="flex-1 relative">
                  <textarea
                    className="w-full p-4 pr-12 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none shadow-sm outline-none"
                    rows={2}
                    placeholder="Type your answer..."
                    value={currentInput}
                    onChange={(e) => setCurrentInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        handleSendMessage();
                      }
                    }}
                  />
                  <button 
                    onClick={toggleListening}
                    className={`absolute right-3 bottom-3 transition-colors ${isListening ? "text-red-500 animate-pulse" : "text-gray-400 hover:text-gray-600"}`}
                  >
                    <Mic size={20} />
                  </button>
                </div>
                <button
                  onClick={handleSendMessage}
                  disabled={loading || !currentInput.trim()}
                  className="bg-blue-600 text-white px-6 rounded-xl hover:bg-blue-700 disabled:opacity-50 shadow-md transition-all hover:shadow-lg"
                >
                  <Send size={24} />
                </button>
              </div>
              
              <div className="flex justify-between items-center pt-4 border-t border-gray-200">
                <span className="text-xs text-gray-500 font-medium">
                  AI is generating ideas based on your input.
                </span>
                <button
                  onClick={handleCreateDraft}
                  className="px-6 py-2 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 shadow-md transition-all flex items-center gap-2"
                >
                  <CheckCircle size={18} /> Finalize & Create Draft
                </button>
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}

