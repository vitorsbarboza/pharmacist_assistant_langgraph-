import React, { useState, useRef, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [threadId, setThreadId] = useState(null);
  const messagesEndRef = useRef(null);
  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    
    // Add user message to chat
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage,
          thread_id: threadId
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to send message');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let assistantMessage = '';
      let currentThreadId = threadId;

      // Add empty assistant message that we'll update
      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            try {
              const parsed = JSON.parse(data);
              
              if (parsed.thread_id && !currentThreadId) {
                currentThreadId = parsed.thread_id;
                setThreadId(currentThreadId);
              }
              
              if (parsed.content) {
                assistantMessage += parsed.content;
                // Update the last message (assistant's message)
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = {
                    role: 'assistant',
                    content: assistantMessage
                  };
                  return newMessages;
                });
              }
              
              if (parsed.error) {
                assistantMessage = `Error: ${parsed.error}`;
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = {
                    role: 'assistant',
                    content: assistantMessage
                  };
                  return newMessages;
                });
              }
            } catch (e) {
              // Ignore JSON parse errors
            }
          }
        }
      }
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: 'Sorry, there was an error processing your request. Please try again.'
        }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setThreadId(null);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>💊 Pharmacy Assistant</h1>
        <p>AI-powered medication information & prescription verification</p>
      </header>

      <div className="chat-container">
        {messages.length === 0 && (
          <div className="welcome-message">
            <h2>Welcome! How can I help you today?</h2>
            <div className="suggestion-cards">
              <button 
                className="suggestion-card"
                onClick={() => setInput("What is Ibuprofen used for?")}
              >
                <span className="icon">ℹ️</span>
                <span>Medication Information</span>
              </button>
              <button 
                className="suggestion-card"
                onClick={() => setInput("Is Metformin in stock?")}
              >
                <span className="icon">📦</span>
                <span>Check Inventory</span>
              </button>
              <button 
                className="suggestion-card"
                onClick={() => setInput("Verify my prescription for Sarah Cohen and Amoxicillin")}
              >
                <span className="icon">📋</span>
                <span>Verify Prescription</span>
              </button>
            </div>
            <div className="info-banner">
              <p>🇮🇱 🇺🇸 I support both Hebrew and English</p>
              <p>⚠️ I provide factual information only. For medical advice, please consult a healthcare professional.</p>
            </div>
          </div>
        )}

        <div className="messages">
          {messages.map((message, index) => (
            <div key={index} className={`message ${message.role}`}>
              <div className="message-avatar">
                {message.role === 'user' ? '👤' : '💊'}
              </div>
              <div className="message-content">
                <ReactMarkdown>{message.content}</ReactMarkdown>
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="message assistant">
              <div className="message-avatar">💊</div>
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <div className="input-container">
        {threadId && (
          <button 
            className="new-conversation-btn"
            onClick={handleNewConversation}
            title="Start new conversation"
          >
            ➕ New
          </button>
        )}
        <form onSubmit={handleSendMessage} className="input-form">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about medications, check inventory, or verify prescriptions..."
            disabled={isLoading}
            className="message-input"
          />
          <button 
            type="submit" 
            disabled={isLoading || !input.trim()}
            className="send-button"
          >
            {isLoading ? '⏳' : '📤'}
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
