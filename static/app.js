const video = document.getElementById('video');
const startBtn = document.getElementById('start');
const stopBtn = document.getElementById('stop');
const descEl = document.getElementById('desc');
const modeSel = document.getElementById('mode');
const statusEl = document.getElementById('status');
const updatedEl = document.getElementById('updated');

let stream = null;
let ws = null;
let sendInterval = null;

async function start() {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    video.srcObject = stream;

    ws = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws');

    ws.onopen = () => {
      statusEl.textContent = 'Connected';
      statusEl.classList.remove('disconnected');
      statusEl.classList.add('connected');
      descEl.textContent = 'WebSocket connected. Streaming...';
    };
    ws.onclose = () => {
      statusEl.textContent = 'Disconnected';
      statusEl.classList.remove('connected');
      statusEl.classList.add('disconnected');
    }
    ws.onerror = () => {
      statusEl.textContent = 'Error';
      statusEl.classList.remove('connected');
      statusEl.classList.add('disconnected');
    }

    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        if (data.description) {
          descEl.textContent = data.description;
          updatedEl.textContent = new Date().toLocaleTimeString();
        } else if (data.error) {
          descEl.textContent = 'Error: ' + data.error;
        }
      } catch (e) {
        // ignore
      }
    };

    // Capture frames and send every 900ms
    const canvas = document.createElement('canvas');
    const ctx = canvas.getContext('2d');
    // adapt to video element size for better responsiveness
    canvas.width = 640;
    canvas.height = 480;

    sendInterval = setInterval(async () => {
      if (!ws || ws.readyState !== WebSocket.OPEN) return;
      try {
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        const dataUrl = canvas.toDataURL('image/jpeg', 0.7);
        const base64 = dataUrl.split(',')[1];
        const payload = JSON.stringify({ image: base64, mode: modeSel.value });
        ws.send(payload);
      } catch (e) {
        console.warn('Send error', e);
      }
    }, 900);

    startBtn.disabled = true;
    stopBtn.disabled = false;
  } catch (err) {
    descEl.textContent = 'Could not access camera: ' + err.message;
    statusEl.textContent = 'No Camera';
    statusEl.classList.remove('connected');
    statusEl.classList.add('disconnected');
  }
}

function stop() {
  if (sendInterval) {
    clearInterval(sendInterval);
    sendInterval = null;
  }
  if (ws) {
    try { ws.close(); } catch(_) {}
    ws = null;
  }
  if (stream) {
    stream.getTracks().forEach(t => t.stop());
    stream = null;
    video.srcObject = null;
  }
  startBtn.disabled = false;
  stopBtn.disabled = true;
  descEl.textContent = 'Stopped.';
  statusEl.textContent = 'Disconnected';
  statusEl.classList.remove('connected');
  statusEl.classList.add('disconnected');
}

startBtn.addEventListener('click', start);
stopBtn.addEventListener('click', stop);
