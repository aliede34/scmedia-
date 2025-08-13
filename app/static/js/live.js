(() => {
  const role = window.LIVE_ROLE;
  const socket = io();
  let pc;
  let localStream;
  let screenStream;
  let pendingIceCandidates = [];

  const roomInput = document.getElementById('room');
  const remoteVideo = document.getElementById('remoteVideo');
  const localVideo = document.getElementById('localVideo');
  const micSelect = document.getElementById('micSelect');
  const statusEl = document.getElementById('status');

  function createPeerConnection() {
    pc = new RTCPeerConnection({
      iceServers: [{ urls: 'stun:stun.l.google.com:19302' }]
    });
    pc.onicecandidate = (e) => {
      if (e.candidate) {
        socket.emit('webrtc-ice-candidate', { room: roomInput.value, candidate: e.candidate });
      }
    };
    pc.ontrack = (e) => {
      if (remoteVideo && e.streams[0]) {
        remoteVideo.srcObject = e.streams[0];
      }
    };
  }

  async function enumerateDevices() {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      if (micSelect) {
        micSelect.innerHTML = '<option value="">Mikrofon (varsayılan)</option>';
        devices.filter(d => d.kind === 'audioinput').forEach(d => {
          const opt = document.createElement('option');
          opt.value = d.deviceId;
          opt.textContent = d.label || `Mikrofon ${micSelect.length}`;
          micSelect.appendChild(opt);
        });
      }

  async function drainPendingCandidates() {
    if (!pc || !pc.remoteDescription || !pc.remoteDescription.type) return;
    const toApply = pendingIceCandidates;
    pendingIceCandidates = [];
    for (const c of toApply) {
      try { await pc.addIceCandidate(c); } catch (e) { console.error('ICE add (drain) error', e); }
    }
  }
    } catch (e) {
      console.warn('enumerateDevices failed', e);
    }
  }

  async function startBroadcast() {
    const room = roomInput.value || 'global';
    createPeerConnection();
    try {
      // Screen (video)
      screenStream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: false });
      if (localVideo) localVideo.srcObject = screenStream;
      screenStream.getVideoTracks().forEach(t => pc.addTrack(t, screenStream));

      // Microphone (audio)
      const audioDeviceId = micSelect && micSelect.value ? { deviceId: { exact: micSelect.value } } : true;
      localStream = await navigator.mediaDevices.getUserMedia({ video: false, audio: audioDeviceId });
      localStream.getAudioTracks().forEach(t => pc.addTrack(t, localStream));
    } catch (e) {
      if (statusEl) statusEl.textContent = 'Ekran veya mikrofon için izin verilmedi/bulunamadı.';
      console.error(e);
      return;
    }
    socket.emit('join-room', { room });
    const offer = await pc.createOffer();
    await pc.setLocalDescription(offer);
    socket.emit('webrtc-offer', { room, sdp: offer });

    // Eğer izleyici sonradan gelirse ve offer istemi gönderirse yeni offer üret
    socket.on('need-offer', async ({ room: r }) => {
      if (r !== room) return;
      const newOffer = await pc.createOffer();
      await pc.setLocalDescription(newOffer);
      socket.emit('webrtc-offer', { room, sdp: newOffer });
    });
  }

  async function joinAsViewer() {
    const room = roomInput.value || 'global';
    createPeerConnection();
    // Önce dinleyiciyi kur, sonra odaya katıl (yarış durumunu engelle)
    socket.once('room-joined', ({ room: r }) => {
      if (r === room) {
        socket.emit('request-offer', { room });
      }
    });
    socket.emit('join-room', { room });
    // Emisyon yarışını kaçırırsak emniyet valfi olarak kısa bir gecikmeyle tekrar iste
    setTimeout(() => socket.emit('request-offer', { room }), 500);
  }

  socket.on('webrtc-offer', async ({ sdp }) => {
    if (role !== 'viewer') return;
    await pc.setRemoteDescription(new RTCSessionDescription(sdp));
    const answer = await pc.createAnswer();
    await pc.setLocalDescription(answer);
    socket.emit('webrtc-answer', { room: roomInput.value, sdp: answer });
    await drainPendingCandidates();
  });

  socket.on('webrtc-answer', async ({ sdp }) => {
    if (role !== 'broadcaster') return;
    await pc.setRemoteDescription(new RTCSessionDescription(sdp));
    await drainPendingCandidates();
  });

  socket.on('webrtc-ice-candidate', async ({ candidate }) => {
    try {
      if (pc && pc.remoteDescription && pc.remoteDescription.type) {
        await pc.addIceCandidate(candidate);
      } else {
        pendingIceCandidates.push(candidate);
      }
    } catch (e) {
      console.error('ICE add error', e);
    }
  });

  function stop() {
    if (localStream) localStream.getTracks().forEach(t => t.stop());
    if (screenStream) screenStream.getTracks().forEach(t => t.stop());
    if (pc) pc.close();
    pc = null;
    pendingIceCandidates = [];
  }

  const startBtn = document.getElementById('startBtn');
  const stopBtn = document.getElementById('stopBtn');
  const joinBtn = document.getElementById('joinBtn');
  const screenBtn = null;

  if (startBtn) startBtn.addEventListener('click', startBroadcast);
  if (stopBtn) stopBtn.addEventListener('click', stop);
  if (joinBtn) joinBtn.addEventListener('click', joinAsViewer);
  if (screenBtn) screenBtn.addEventListener('click', async () => {
    try {
      const room = roomInput.value || 'global';
      if (!pc) {
        createPeerConnection();
        socket.emit('join-room', { room });
      }
      screenStream = await navigator.mediaDevices.getDisplayMedia({ video: true, audio: true });
      if (localVideo) localVideo.srcObject = screenStream;
      screenStream.getTracks().forEach(t => pc.addTrack(t, screenStream));
      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);
      socket.emit('webrtc-offer', { room, sdp: offer });
    } catch (e) {
      console.error('Screen share error', e);
      if (statusEl) statusEl.textContent = 'Ekran paylaşımı iptal edildi veya izin verilmedi.';
    }
  });

  // İlk açılışta enumerate: etiketlerin gelmesi için bir kez medya izni isteyebilir
  if (micSelect) {
    navigator.mediaDevices.getUserMedia({ video: false, audio: true })
      .then((s) => {
        s.getTracks().forEach(t => t.stop());
        return enumerateDevices();
      })
      .catch(() => enumerateDevices());
  }
})();


