import React, { useState, useRef } from 'react';
import {
  MainContainer,
  ChatContainer,
  MessageList,
  Message,
  MessageInput,
  TypingIndicator
} from '@chatscope/chat-ui-kit-react';
import '@chatscope/chat-ui-kit-styles/dist/default/styles.min.css';
import { Sheet, IconButton, CircularProgress, Box } from '@mui/joy';
import MicIcon from '@mui/icons-material/Mic';
import SpeechRecognition, { useSpeechRecognition } from 'react-speech-recognition';
import axios from 'axios';

const AI_AVATAR = 'https://api.dicebear.com/7.x/bottts/svg?seed=AI';
const USER_AVATAR = 'https://api.dicebear.com/7.x/personas/svg?seed=User';

const Copilot = () => {
  const [messages, setMessages] = useState([
    {
      message: "Hi! I'm your AI scheduling copilot. How can I help you today?",
      sender: "ai",
      direction: "incoming",
      avatar: AI_AVATAR
    }
  ]);
  const [loading, setLoading] = useState(false);
  const [typing, setTyping] = useState(false);
  const [input, setInput] = useState('');
  const { transcript, listening, resetTranscript } = useSpeechRecognition();
  const inputRef = useRef();

  // Multi-turn state
  const [pendingRequest, setPendingRequest] = useState(null);
  const [suggestedTimes, setSuggestedTimes] = useState([]);

  const sendMessage = (msg, sender = 'user') => {
    setMessages((prev) => [
      ...prev,
      {
        message: msg,
        sender,
        direction: sender === 'user' ? 'outgoing' : 'incoming',
        avatar: sender === 'user' ? USER_AVATAR : AI_AVATAR
      }
    ]);
  };

  const handleSend = async (msg) => {
    if (!msg.trim()) return;
    sendMessage(msg, 'user');
    setInput('');
    setLoading(true);
    setTyping(true);

    // Multi-turn: If user is confirming a time
    if (pendingRequest && suggestedTimes.length > 0) {
      const idx = parseInt(msg.trim(), 10) - 1;
      if (!isNaN(idx) && suggestedTimes[idx]) {
        // Confirm and schedule
        try {
          await axios.post('http://localhost:8000/api/schedule-meeting', {
            ...pendingRequest,
            preferred_times: [suggestedTimes[idx]]
          });
          sendMessage('Meeting scheduled! 🎉', 'ai');
        } catch {
          sendMessage('Sorry, I could not schedule the meeting. Please try again.', 'ai');
        }
        setPendingRequest(null);
        setSuggestedTimes([]);
        setLoading(false);
        setTyping(false);
        return;
      } else {
        sendMessage('Please reply with a valid number to select a time.', 'ai');
        setLoading(false);
        setTyping(false);
        return;
      }
    }

    // Otherwise, parse and suggest
    try {
      const parseRes = await axios.post('http://localhost:8000/api/parse-request', { text: msg });
      const { title, attendees, duration_minutes } = parseRes.data;
      if (!title || !attendees || !duration_minutes) {
        sendMessage('Could you clarify the meeting details? (title, attendees, duration)', 'ai');
        setLoading(false);
        setTyping(false);
        return;
      }
      const suggestRes = await axios.post('http://localhost:8000/api/predict-times', {
        attendees,
        duration_minutes
      });
      const times = suggestRes.data;
      setPendingRequest({ title, attendees, duration_minutes });
      setSuggestedTimes(times);
      let aiMsg = `I found these times for "${title}" with ${attendees.join(', ')}:`;
      aiMsg += '\n' + times.map((t, i) => `${i + 1}. ${new Date(t).toLocaleString()}`).join('\n');
      aiMsg += '\nReply with the number to confirm.';
      sendMessage(aiMsg, 'ai');
    } catch (err) {
      sendMessage("Sorry, I couldn't process that. Please try again.", 'ai');
    } finally {
      setLoading(false);
      setTyping(false);
    }
  };

  const handleMicClick = () => {
    if (listening) {
      SpeechRecognition.stopListening();
      setInput(transcript);
      resetTranscript();
      inputRef.current && inputRef.current.focus();
    } else {
      SpeechRecognition.startListening({ continuous: false });
    }
  };

  return (
    <Sheet sx={{
      maxWidth: 600,
      mx: 'auto',
      my: 4,
      p: 0,
      borderRadius: 12,
      boxShadow: 'lg',
      background: 'rgba(255,255,255,0.7)',
      backdropFilter: 'blur(8px)',
      display: 'flex',
      flexDirection: 'column',
      minHeight: 600
    }}>
      <MainContainer style={{
        borderRadius: 12,
        background: 'rgba(255,255,255,0.5)',
        minHeight: 500,
        display: 'flex',
        flexDirection: 'column'
      }}>
        <ChatContainer style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <MessageList
            typingIndicator={typing ? <TypingIndicator content="AI is typing..." /> : null}
            style={{ flex: 1 }}
          >
            {messages.map((msg, idx) => (
              <Message key={idx} model={msg} avatarPosition="tl" />
            ))}
          </MessageList>
          <Box sx={{ display: 'flex', alignItems: 'center', p: 1, background: 'rgba(255,255,255,0.6)', borderTop: '1px solid #eee' }}>
            <MessageInput
              placeholder="Type or use the mic..."
              value={listening ? transcript : input}
              onChange={val => setInput(val)}
              onSend={handleSend}
              disabled={loading}
              attachButton={false}
              ref={inputRef}
              style={{ flex: 1 }}
            />
            <IconButton color={listening ? 'danger' : 'primary'} onClick={handleMicClick} disabled={loading} sx={{ ml: 1 }}>
              <MicIcon />
            </IconButton>
            {loading && <CircularProgress size="sm" sx={{ ml: 1 }} />}
          </Box>
        </ChatContainer>
      </MainContainer>
    </Sheet>
  );
};

export default Copilot; 