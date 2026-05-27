import { useEffect, useRef, useState } from "react";
import axios from "axios";
import "./App.css";

function App() {

  const [prompt, setPrompt] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const chatEndRef = useRef(null);

  // Auto Scroll
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages]);

  // Send Message
  const sendMessage = async () => {

    if (!prompt.trim()) return;

    const userMessage = {
      role: "user",
      text: prompt
    };

    setMessages((prev) => [...prev, userMessage]);

    setLoading(true);

    try {

      const response = await axios.post(
        "http://127.0.0.1:8000/chat",
        {
          prompt: prompt
        }
      );

      const botMessage = {
        role: "bot",
        text: response.data.response
      };

      setMessages((prev) => [...prev, botMessage]);

    } catch (error) {

      const botMessage = {
        role: "bot",
        text: "Server error. Please try again."
      };

      setMessages((prev) => [...prev, botMessage]);
    }

    setLoading(false);

    setPrompt("");
  };

  // Enter Key Support
  const handleKeyPress = (e) => {
    if (e.key === "Enter") {
      sendMessage();
    }
  };

  return (

    <div className="main-container">

      <div className="chat-container">

        <div className="header">
          <h1>RCOEM AI Assistant</h1>
          <p>Fine-Tuned College FAQ Chatbot</p>
        </div>

        <div className="chat-box">

          {messages.length === 0 && (
            <div className="welcome">
              Ask questions about RCOEM placements, hostel, courses, attendance and more.
            </div>
          )}

          {messages.map((msg, index) => (

            <div
              key={index}
              className={`message ${msg.role}`}
            >
              {msg.text}
            </div>

          ))}

          {loading && (
            <div className="message bot typing">
              Typing...
            </div>
          )}

          <div ref={chatEndRef}></div>

        </div>

        <div className="input-area">

          <input
            type="text"
            placeholder="Ask something about RCOEM..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            onKeyDown={handleKeyPress}
          />

          <button onClick={sendMessage}>
            Send
          </button>

        </div>

      </div>

    </div>
  );
}

export default App;