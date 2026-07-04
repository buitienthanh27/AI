"use client";

import React, { useState, useRef, useEffect } from "react";
import { MessageSquare, Send, BrainCircuit, User, Sparkles, Database, AlertCircle } from "lucide-react";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export default function CopilotPage() {
  const [messages, setMessages] = useState<Message[]>([
    { role: "assistant", content: "Xin chào! Tôi là AI Copilot của doanh nghiệp. Tôi đã được cấu hình với Domain Agriculture. Bạn cần hỗ trợ gì?" }
  ]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [facts, setFacts] = useState<string[]>([]);
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isTyping]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = input.trim();
    setMessages(prev => [...prev, { role: "user", content: userMessage }]);
    setInput("");
    setIsTyping(true);

    try {
      // Connect to RAG Streaming API
      const response = await fetch("http://localhost:8000/api/rag/chat/agriculture/stream", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": "my-secret-key-123"
        },
        body: JSON.stringify({
          query: userMessage,
          session_id: "default-copilot-session"
        })
      });

      if (!response.ok) throw new Error("API Request Failed");

      const reader = response.body?.getReader();
      const decoder = new TextDecoder("utf-8");

      let assistantMessage = "";
      setMessages(prev => [...prev, { role: "assistant", content: "" }]);

      if (reader) {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          const chunk = decoder.decode(value, { stream: true });
          assistantMessage += chunk;

          setMessages(prev => {
            const newMsgs = [...prev];
            newMsgs[newMsgs.length - 1].content = assistantMessage;
            return newMsgs;
          });
        }
      }

      // Mocking some fact extraction for UI demo purposes since backend entity extraction happens async
      if (userMessage.toLowerCase().includes("hecta") || userMessage.toLowerCase().includes("ha")) {
        setFacts(prev => [...new Set([...prev, "Diện tích: " + userMessage.match(/\d+\s*(ha|hecta)/i)?.[0]])].filter(Boolean) as string[]);
      }
      if (userMessage.toLowerCase().includes("sầu riêng") || userMessage.toLowerCase().includes("cà phê")) {
        setFacts(prev => [...new Set([...prev, "Cây trồng: " + (userMessage.toLowerCase().includes("sầu riêng") ? "Sầu riêng" : "Cà phê")])]);
      }

    } catch (error) {
      console.error(error);
      setMessages(prev => [...prev, { role: "assistant", content: "Lỗi kết nối. Vui lòng kiểm tra lại đường truyền hoặc cấu hình API." }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="flex-1 h-full w-full bg-[#f9fafb] flex overflow-hidden">
      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col max-w-5xl mx-auto border-r border-slate-200/50 bg-white/40 backdrop-blur-2xl shadow-[inset_0_1px_0_rgba(255,255,255,0.3)]">
        {/* Chat Header */}
        <div className="h-16 border-b border-slate-200/50 flex items-center px-6 bg-white/80 backdrop-blur-md z-10 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-slate-900 flex items-center justify-center shadow-lg shadow-slate-900/20">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-slate-900 tracking-tight">Enterprise AI Copilot</h1>
              <p className="text-xs font-medium text-slate-500">Domain: Agriculture (EUDR Standard)</p>
            </div>
          </div>
        </div>

        {/* Chat Messages Area */}
        <div 
          ref={scrollRef}
          className="flex-1 overflow-y-auto p-6 space-y-6 scroll-smooth"
        >
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex gap-4 max-w-3xl ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : ''}`}>
              <div className={`w-8 h-8 shrink-0 rounded-full flex items-center justify-center shadow-sm ${msg.role === 'user' ? 'bg-slate-100 text-slate-600' : 'bg-slate-900 text-white'}`}>
                {msg.role === 'user' ? <User className="w-4 h-4" /> : <BrainCircuit className="w-4 h-4" />}
              </div>
              <div className={`px-5 py-3.5 rounded-2xl text-sm leading-relaxed ${
                msg.role === 'user' 
                  ? 'bg-slate-900 text-white shadow-md' 
                  : 'bg-white border border-slate-200/60 shadow-sm text-slate-800'
              }`}>
                {msg.content || <span className="animate-pulse flex items-center gap-1"><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span></span>}
              </div>
            </div>
          ))}
          {isTyping && messages[messages.length - 1]?.role === 'user' && (
             <div className="flex gap-4 max-w-3xl">
              <div className="w-8 h-8 shrink-0 rounded-full flex items-center justify-center shadow-sm bg-slate-900 text-white">
                 <BrainCircuit className="w-4 h-4" />
              </div>
              <div className="px-5 py-3.5 rounded-2xl bg-white border border-slate-200/60 shadow-sm text-slate-800">
                <span className="animate-pulse flex items-center gap-1"><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span><span className="w-1.5 h-1.5 bg-slate-400 rounded-full"></span></span>
              </div>
           </div>
          )}
        </div>

        {/* Chat Input Area */}
        <div className="p-4 bg-white/80 backdrop-blur-md border-t border-slate-200/50">
          <div className="max-w-3xl mx-auto relative flex items-center">
            <input 
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleSend()}
              placeholder="Ask anything about EUDR compliance, farms, or rules..."
              className="w-full bg-white/60 backdrop-blur-sm border border-slate-200/60 rounded-2xl py-4 pl-5 pr-14 text-sm text-slate-900 shadow-[inset_0_2px_4px_rgba(0,0,0,0.02)] focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all placeholder:text-slate-400"
            />
            <button
              type="button"
              onClick={handleSend}
              disabled={!input.trim() || isTyping}
              aria-label="Send message"
              title="Send message"
              className="absolute right-2 top-1/2 -translate-y-1/2 w-10 h-10 flex items-center justify-center bg-slate-900 text-white rounded-xl hover:bg-slate-800 disabled:opacity-50 transition-all"
            >
              <Send className="w-4 h-4 -ml-0.5" />
            </button>
          </div>
          <p className="text-center text-[11px] font-medium text-slate-400 mt-3">
            Enterprise RAG Platform powered by Antigravity AI
          </p>
        </div>
      </div>

      {/* Right Side-Panel: AI Memory Context (Liquid Glass) */}
      <div className="w-80 bg-slate-50/40 border-l border-white/60 backdrop-blur-2xl p-6 hidden lg:block relative overflow-hidden shadow-[-20px_0_40px_-15px_rgba(0,0,0,0.03)]">
        {/* Subtle decorative glow */}
        <div className="absolute top-[-50px] right-[-50px] w-40 h-40 bg-blue-400/10 rounded-full blur-3xl pointer-events-none"></div>
        
        <div className="flex items-center gap-2 mb-8 relative z-10">
          <Database className="w-4 h-4 text-slate-700" />
          <h2 className="text-sm font-bold text-slate-800 uppercase tracking-wider">AI Memory Context</h2>
        </div>

        <div className="space-y-4 relative z-10">
          <p className="text-xs font-medium text-slate-500 leading-relaxed mb-6">
            Hệ thống Memory (Phase 5) tự động trích xuất các thông tin quan trọng từ cuộc hội thoại và lưu trữ vĩnh viễn vào SQLite.
          </p>

          <div className="bg-white/70 border border-white/90 rounded-2xl p-5 shadow-[0_4px_20px_-10px_rgba(0,0,0,0.05)] backdrop-blur-md transition-all hover:bg-white/90">
            <h3 className="text-xs font-semibold text-slate-900 mb-3 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>
              Extracted Facts
            </h3>
            {facts.length === 0 ? (
              <p className="text-[11px] text-slate-400 italic">Chưa có dữ liệu. Hãy thử nhắc đến diện tích hoặc loại cây trồng...</p>
            ) : (
              <ul className="space-y-2">
                {facts.map((f, i) => (
                  <li key={i} className="text-xs font-medium text-slate-700 bg-slate-100/50 px-2 py-1.5 rounded-md border border-slate-200/50">
                    {f}
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="bg-white/70 border border-white/90 rounded-2xl p-5 shadow-[0_4px_20px_-10px_rgba(0,0,0,0.05)] backdrop-blur-md">
            <h3 className="text-xs font-semibold text-slate-900 mb-2 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
              Session Info
            </h3>
            <div className="space-y-1">
              <p className="text-[11px] text-slate-500 flex justify-between">
                <span>User ID:</span> <span className="font-medium text-slate-700">usr_8923</span>
              </p>
              <p className="text-[11px] text-slate-500 flex justify-between">
                <span>Thread ID:</span> <span className="font-medium text-slate-700">default-copilot-session</span>
              </p>
              <p className="text-[11px] text-slate-500 flex justify-between">
                <span>Status:</span> <span className="font-medium text-emerald-600">Active</span>
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
