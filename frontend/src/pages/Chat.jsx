import React, { useEffect, useState, useRef } from 'react';
import { useAuthStore } from '../store/authStore';
import { useChatStore } from '../store/chatStore';
import { Send, Loader, LogOut, Menu, X, Plus, Trash2 } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export default function Chat() {
  const { user, logout } = useAuthStore();
  const {
    messages,
    currentChatId,
    isLoading,
    isStreaming,
    error,
    sessions,
    sendMessageStream,
    startNewChat,
    loadSession,
    fetchSessions,
    deleteSession,
  } = useChatStore();

  const [input, setInput] = useState('');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const messagesEndRef = useRef(null);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Load sessions on mount
  useEffect(() => {
    fetchSessions();
  }, [fetchSessions]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const message = input;
    setInput('');

    try {
      await sendMessageStream(message);
    } catch (err) {
      console.error('Failed to send message:', err);
    }
  };
  const handleNewChat = () => {
    startNewChat();
    setInput('');
  };

  const handleDeleteSession = async (chatId, e) => {
    e.stopPropagation();
    if (window.confirm('Delete this session?')) {
      await deleteSession(chatId);
    }
  };

  const handleLoadSession = (chatId) => {
    loadSession(chatId);
    setSidebarOpen(false);
  };

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <div
        className={`${
          sidebarOpen ? 'w-64' : 'w-0'
        } bg-gray-900 text-white transition-all duration-300 overflow-hidden flex flex-col`}
      >
        {/* Header */}
        <div className="p-4 border-b border-gray-800">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-xl font-bold flex items-center">
              <span className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center mr-2">
                A
              </span>
              Astor AI
            </h1>
          </div>
          <button
            onClick={handleNewChat}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-2 px-4 rounded-lg flex items-center justify-center transition"
          >
            <Plus size={18} className="mr-2" />
            New Chat
          </button>
        </div>

        {/* Sessions List */}
        <div className="flex-1 overflow-y-auto p-4">
          <p className="text-xs text-gray-500 mb-2 px-2">Recent Conversations</p>
          <div className="space-y-2">
            {sessions.length === 0 ? (
              <p className="text-xs text-gray-600 px-2">No sessions yet</p>
            ) : (
              sessions.map((session) => (
                <div
                  key={session.chat_id}
                  onClick={() => handleLoadSession(session.chat_id)}
                  className={`p-3 rounded-lg cursor-pointer transition group ${
                    currentChatId === session.chat_id
                      ? 'bg-blue-600'
                      : 'bg-gray-800 hover:bg-gray-700'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <p className="text-sm truncate flex-1">
                      {session.title || 'Conversation'}
                    </p>
                    <button
                      onClick={(e) => handleDeleteSession(session.chat_id, e)}
                      className="opacity-0 group-hover:opacity-100 text-red-400 hover:text-red-300 transition"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                  <p className="text-xs text-gray-400 mt-1">
                    {new Date(session.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))
            )}
          </div>
        </div>

        {/* User Info */}
        <div className="p-4 border-t border-gray-800">
          <div className="bg-gray-800 rounded-lg p-3 mb-3">
            <p className="text-xs text-gray-400">Logged in as</p>
            <p className="text-sm font-semibold truncate">{user?.email}</p>
          </div>
          <button
            onClick={logout}
            className="w-full bg-red-600 hover:bg-red-700 text-white font-semibold py-2 px-4 rounded-lg flex items-center justify-center transition"
          >
            <LogOut size={18} className="mr-2" />
            Logout
          </button>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Top Bar */}
        <div className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between shadow-sm z-10">
          <div className="flex items-center">
            {!sidebarOpen && (
              <button
                onClick={() => setSidebarOpen(true)}
                className="mr-4 p-2 hover:bg-gray-100 rounded-lg transition"
              >
                <Menu size={24} />
              </button>
            )}
            <h2 className="text-xl font-bold text-gray-800 truncate max-w-xl">
              {currentChatId 
                ? (sessions.find(s => s.chat_id === currentChatId)?.title || 'Active Conversation') 
                : 'New Chat'}
            </h2>
          </div>
          {sidebarOpen && (
            <button
              onClick={() => setSidebarOpen(false)}
              className="p-2 hover:bg-gray-100 rounded-lg transition lg:hidden"
            >
              <X size={24} />
            </button>
          )}
        </div>

        {/* Messages Area */}
        <div className="flex-1 overflow-y-auto p-6 space-y-4">
          {messages.length === 0 ? (
            <div className="h-full flex items-center justify-center">
              <div className="text-center">
                <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                  <span className="text-3xl">💬</span>
                </div>
                <h3 className="text-lg font-semibold text-gray-800">
                  Start a Conversation
                </h3>
                <p className="text-gray-600 mt-2">
                  Send a message to begin chatting with Astor AI
                </p>
              </div>
            </div>
          ) : (
            messages.map((message, index) => (
              <div
                key={index}
                className={`flex w-full ${
                  message.role === 'user' ? 'justify-end' : 'justify-start'
                }`}
              >
                <div
                  className={`${
                    message.role === 'user'
                      ? 'max-w-xl lg:max-w-2xl bg-blue-600 text-white'
                      : 'w-full lg:max-w-5xl bg-white border border-gray-200 text-gray-800 shadow-sm'
                  } px-5 py-4 rounded-xl`}
                >
                  {message.role === 'user' ? (
                    <p className="text-sm whitespace-pre-wrap break-words">
                      {message.content}
                    </p>
                  ) : (
                    <div className="markdown-content text-sm overflow-x-auto w-full">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {message.content}
                      </ReactMarkdown>
                    </div>
                  )}
                  <p
                    className={`text-xs mt-3 ${
                      message.role === 'user'
                        ? 'text-blue-100'
                        : 'text-gray-400'
                    }`}
                  >
                    {new Date(message.timestamp).toLocaleTimeString()}
                  </p>
                </div>
              </div>
            ))
          )}
          {error && (
            <div className="flex justify-start">
              <div className="bg-red-50 border border-red-200 text-red-800 px-4 py-3 rounded-lg max-w-xl">
                <p className="text-sm font-semibold">Error</p>
                <p className="text-sm">{error}</p>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white border-t border-gray-200 p-6">
          <form onSubmit={handleSendMessage} className="space-y-3">
            <div className="flex gap-3">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Type your message... (Shift + Enter for new line)"
                disabled={isLoading || isStreaming}
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100 disabled:cursor-not-allowed"
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    handleSendMessage(e);
                  }
                }}
              />
              <button
                type="submit"
                disabled={isLoading || isStreaming || !input.trim()}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed text-white font-semibold py-3 px-6 rounded-lg flex items-center gap-2 transition"
              >
                {isLoading || isStreaming ? (
                  <Loader size={18} className="animate-spin" />
                ) : (
                  <Send size={18} />
                )}
              </button>
            </div>
            <p className="text-xs text-gray-500">
              AI responses are generated in real-time using your orchestration system.
            </p>
          </form>
        </div>
      </div>
    </div>
  );
}
