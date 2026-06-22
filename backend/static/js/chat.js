// Professional Flipkart/Amazon-style chat
const CHAT_HISTORY = [];
let socket = null;

document.addEventListener('DOMContentLoaded', initChat);

function initChat() {
  const chatBubble = document.getElementById('chat-bubble');
  chatBubble.addEventListener('click', toggleChatWindow);
  
  // Load Socket.IO
  const script = document.createElement('script');
  script.src = '/socket.io/socket.io.js';
  script.onload = connectSocket;
  document.head.appendChild(script);
}

function connectSocket() {
  socket = io();
  socket.on('bot_response', (msg) => {
    addMessage('bot', msg);
    saveChatHistory();
  });
  
  socket.on('connect', () => {
    console.log('✅ Connected to Shop Verse AI Support');
  });
}

function toggleChatWindow() {
  const chatWindow = document.getElementById('chat-window');
  chatWindow.classList.toggle('open');
}

function sendMessage() {
  const input = document.getElementById('chat-input');
  const message = input.value.trim();
  if (!message || !socket) return;
  
  addMessage('user', message);
  socket.emit('user_message', {
    message,
    user: '{{ session.username or "Guest" }}',
    timestamp: new Date().toISOString()
  });
  input.value = '';
}

function addMessage(sender, message) {
  const chatMessages = document.getElementById('chat-messages');
  const msgDiv = document.createElement('div');
  msgDiv.className = `message ${sender}`;
  
  msgDiv.innerHTML = `
    <div class="message-time">${formatTime(new Date())}</div>
    <div class="message-text">${escapeHtml(message)}</div>
  `;
  
  chatMessages.appendChild(msgDiv);
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatTime(date) {
  return date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

// Quick replies
function quickReply(text) {
  document.getElementById('chat-input').value = text;
  sendMessage();
}

// Predefined bot responses (offline fallback)
const BOT_RESPONSES = {
  'order': 'Track your order at /orders or contact support@shopverse.com',
  'payment': 'We accept Cash/UPI/Card/EMI. See checkout for options.',
  'delivery': 'Standard delivery 2-5 days. Enter pincode at checkout.',
  'return': '30-day easy returns. Contact us via chat.',
  'default': 'Hi! Ask about orders, payments, delivery or returns. 😊'
};

function getBotResponse(message) {
  const lower = message.toLowerCase();
  for (let key in BOT_RESPONSES) {
    if (lower.includes(key)) return BOT_RESPONSES[key];
  }
  return BOT_RESPONSES.default;
}

// Enter to send
document.addEventListener('keypress', (e) => {
  if (e.key === 'Enter' && e.target.id === 'chat-input') {
    sendMessage();
  }
});
