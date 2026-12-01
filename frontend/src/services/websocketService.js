import { ref } from 'vue';

const isConnected = ref(false);
const lastMessage = ref(null);
let socket = null;

const connect = () => {
  const token = localStorage.getItem('access_token');
  if (!token) {
    console.error('WebSocket: No auth token found.');
    return;
  }
  
  if (socket && socket.readyState === WebSocket.OPEN) {
    console.log('WebSocket is already connected.');
    return;
  }

  // Определяем адрес WebSocket.
  // - Если задан абсолютный ws:// или wss:// URL — используем его (dev).
  // - Если задан относительный путь (напр. /ws) или ничего — строим
  //   абсолютный адрес от текущего origin (prod, за nginx).
  const configuredWsUrl = import.meta.env.VITE_WS_URL;
  let wsUrl;
  if (configuredWsUrl && /^wss?:\/\//.test(configuredWsUrl)) {
    wsUrl = `${configuredWsUrl}?token=${token}`;
  } else {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const path = configuredWsUrl || '/ws';
    wsUrl = `${protocol}//${window.location.host}${path}?token=${token}`;
  }

  socket = new WebSocket(wsUrl);

  socket.onopen = () => {
    console.log('WebSocket connection established.');
    isConnected.value = true;
  };

  socket.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);
      console.log('WebSocket message received:', message);
      lastMessage.value = { ...message, timestamp: new Date() }; // Добавляем timestamp для уникальности
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  };

  socket.onerror = (error) => {
    console.error('WebSocket error:', error);
    isConnected.value = false;
  };

  socket.onclose = (event) => {
    console.log('WebSocket connection closed:', event.reason);
    isConnected.value = false;
    socket = null;
  };
};

const disconnect = () => {
  if (socket) {
    socket.close();
  }
};

// --- НОВЫЙ МЕТОД ---
const sendMessage = (message) => {
  if (socket && socket.readyState === WebSocket.OPEN) {
    socket.send(JSON.stringify(message));
  } else {
    console.error('WebSocket is not connected.');
  }
};

export default {
  connect,
  disconnect,
  sendMessage, // <-- Экспортируем новый метод
  isConnected,
  lastMessage,
};