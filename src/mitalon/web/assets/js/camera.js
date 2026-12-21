(() => {
  const $ = (id) => document.getElementById(id);
  const page = document.querySelector('.capture-page');
  if (!page) return;

  const mode = page.dataset.mode;
  const uploadUrl = page.dataset.uploadUrl;
  const video = $('video');
  const canvas = $('canvas');
  const context = canvas.getContext('2d');
  const captureButton = $('ambilFoto');
  const switchButton = $('toggleCamera');
  const galleryButton = $('galeriBtn');
  const fileInput = $('fileInput');
  const retakeButton = $('fotoUlang');
  const uploadButton = $('uploadFoto');
  const downloadButton = $('downloadFoto');
  const controls = $('camera-controls');
  const actions = $('fotoActions');
  const addressLabel = $('alamat');
  const liveTime = $('live-time');
  const cameraStatus = $('camera-status');
  const previewBadge = $('preview-badge');
  const loading = $('loadingPopup');
  const toast = $('app-toast');
  const nameInput = $('nama');
  const watermarkName = $('watermark-name');
  const navToggle = $('navToggle');
  const cameraNav = $('cameraNav');
  const shutterFlash = $('shutter-flash');

  let stream = null;
  let frontCamera = mode === 'attendance';
  let capturedBlob = null;
  let latitude = null;
  let longitude = null;
  let address = 'Tidak ditemukan';
  let toastTimer = null;
  let flashTimer = null;

  const now = () => new Date();
  const formatTime = (date = now()) => new Intl.DateTimeFormat('id-ID', {
    timeZone: 'Asia/Jakarta', day: '2-digit', month: 'long', year: 'numeric',
    hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
  }).format(date).replace(/ pukul /i, ' • ');
  const formatFileTime = (date = now()) => new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'Asia/Jakarta', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false
  }).format(date).replace(/[ :]/g, '').replace('T', '_');

  function updateClock() {
    liveTime.textContent = formatTime();
  }
  updateClock();
  window.setInterval(updateClock, 1000);

  function updateWatermarkName() {
    if (!watermarkName) return;
    watermarkName.textContent = mode === 'attendance'
      ? (nameInput.value.trim() || 'Nama Pegawai')
      : 'DOKUMENTASI PERJALANAN DINAS';
  }
  nameInput?.addEventListener('input', updateWatermarkName);
  updateWatermarkName();

  function setAddress(value) {
    address = value && String(value).trim() ? String(value).trim() : 'Tidak ditemukan';
    addressLabel.textContent = address;
  }

  function notify(message) {
    toast.textContent = message;
    toast.classList.add('show');
    window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(() => toast.classList.remove('show'), 3000);
  }

  function toggleNavigation(force) {
    const open = typeof force === 'boolean' ? force : cameraNav.classList.contains('is-hidden');
    cameraNav.classList.toggle('is-hidden', !open);
    navToggle.setAttribute('aria-expanded', String(open));
    navToggle.setAttribute('aria-label', open ? 'Tutup menu navigasi' : 'Buka menu navigasi');
    navToggle.classList.toggle('open', open);
  }
  navToggle.addEventListener('click', () => toggleNavigation());
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') toggleNavigation(false);
  });
  document.addEventListener('click', event => {
    if (!cameraNav.classList.contains('is-hidden') && !cameraNav.contains(event.target) && !navToggle.contains(event.target)) {
      toggleNavigation(false);
    }
  });

  async function startCamera() {
    if (!navigator.mediaDevices?.getUserMedia) {
      cameraStatus.textContent = 'Kamera tidak didukung browser';
      notify('Gunakan browser yang mendukung kamera melalui HTTPS.');
      return;
    }
    if (stream) stream.getTracks().forEach(track => track.stop());
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        audio: false,
        video: { facingMode: { ideal: frontCamera ? 'user' : 'environment' }, width: { ideal: 1920 }, height: { ideal: 1080 } }
      });
      video.srcObject = stream;
      video.style.transform = frontCamera ? 'scaleX(-1)' : 'none';
      await video.play();
      cameraStatus.textContent = 'KAMERA AKTIF';
    } catch (error) {
      console.error('Camera access failed:', error);
      cameraStatus.textContent = 'Kamera tidak dapat diakses';
      notify('Tidak dapat membuka kamera. Periksa izin kamera pada browser.');
    }
  }

  async function locateDevice() {
    if (!navigator.geolocation) {
      setAddress('Tidak ditemukan');
      return;
    }
    navigator.geolocation.getCurrentPosition(async position => {
      latitude = position.coords.latitude;
      longitude = position.coords.longitude;
      try {
        const url = `https://nominatim.openstreetmap.org/reverse?lat=${encodeURIComponent(latitude)}&lon=${encodeURIComponent(longitude)}&format=jsonv2`;
        const response = await fetch(url, { headers: { 'Accept': 'application/json' } });
        if (!response.ok) throw new Error(`Reverse geocoding HTTP ${response.status}`);
        const result = await response.json();
        setAddress(result.display_name || 'Tidak ditemukan');
      } catch (error) {
        console.warn('Address lookup failed:', error);
        setAddress('Tidak ditemukan');
      }
    }, error => {
      console.warn('Geolocation unavailable:', error.message);
      latitude = null;
      longitude = null;
      setAddress('Tidak ditemukan');
    }, { enableHighAccuracy: true, timeout: 15000, maximumAge: 0 });
  }

  async function loadEmployees() {
    if (!nameInput) return;
    try {
      const response = await fetch('/employees');
      if (!response.ok) throw new Error('Daftar pegawai tidak dapat dimuat');
      const employees = await response.json();
      const options = $('pegawai-options');
      employees.forEach(name => {
        const option = document.createElement('option');
        option.value = name;
        options.appendChild(option);
      });
    } catch (error) {
      console.warn(error);
      notify('Daftar pegawai tidak dapat dimuat. Nama tetap dapat diketik.');
    }
  }

  function wrapText(ctx, text, maxWidth) {
    const result = [];
    const words = String(text || '').trim().split(/\s+/).filter(Boolean);
    let line = '';
    for (const word of words) {
      // Break unusually long address tokens rather than allowing them to overflow.
      const chunks = [];
      let chunk = '';
      for (const character of word) {
        if (chunk && ctx.measureText(chunk + character).width > maxWidth) {
          chunks.push(chunk);
          chunk = character;
        } else chunk += character;
      }
      if (chunk) chunks.push(chunk);
      for (const part of chunks) {
        const candidate = line ? `${line} ${part}` : part;
        if (line && ctx.measureText(candidate).width > maxWidth) {
          result.push(line);
          line = part;
        } else {
          line = candidate;
        }
      }
    }
    if (line) result.push(line);
    return result.length ? result : ['Tidak ditemukan'];
  }

  function drawRoundedPanel(ctx, x, y, width, height, radius) {
    const r = Math.min(radius, width / 2, height / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + width, y, x + width, y + height, r);
    ctx.arcTo(x + width, y + height, x, y + height, r);
    ctx.arcTo(x, y + height, x, y, r);
    ctx.arcTo(x, y, x + width, y, r);
    ctx.closePath();
  }

  async function drawWatermark(source) {
    const width = source.videoWidth || source.naturalWidth || source.width;
    const height = source.videoHeight || source.naturalHeight || source.height;
    if (!width || !height) throw new Error('Foto belum siap diproses.');
    canvas.width = width;
    canvas.height = height;
    context.drawImage(source, 0, 0, width, height);

    const stampTime = formatTime();
    const person = mode === 'attendance'
      ? (nameInput.value.trim() || 'Nama Pegawai')
      : 'DOKUMENTASI PERJALANAN DINAS';

    const maxPanelWidth = width * 0.96;
    const horizontalPadding = Math.max(9, Math.round(width * 0.018));
    const panelWidth = maxPanelWidth;
    const panelX = (width - panelWidth) / 2;
    const contentWidth = panelWidth - horizontalPadding * 2;

    // Scale against both image dimensions: portrait and landscape photos remain balanced.
    let fontSize = Math.max(8, Math.min(25, Math.round(Math.min(width / 78, height / 43))));
    let layout;

    const calculateLayout = (baseSize) => {
      const lineHeight = baseSize * 1.32;
      const gap = baseSize * 0.48;
      context.font = `700 ${baseSize}px Arial, sans-serif`;
      const institutionLines = ['KEMENTERIAN HUKUM', 'KANWIL ACEH'];
      context.font = `500 ${baseSize * 0.88}px Arial, sans-serif`;
      const addressLines = wrapText(context, address || 'Tidak ditemukan', contentWidth);
      context.font = `700 ${baseSize * 0.86}px Arial, sans-serif`;
      const personLines = wrapText(context, person, contentWidth);
      const labelSize = baseSize * 0.68;
      const topPadding = baseSize * 0.9;
      const bottomPadding = baseSize * 0.9;
      const institutionHeight = institutionLines.length * lineHeight;
      const addressLabelHeight = labelSize * 1.5;
      const addressHeight = addressLines.length * lineHeight;
      const personHeight = personLines.length * lineHeight;
      const timeHeight = lineHeight;
      const dividerGap = gap * 0.8;
      const panelHeight = topPadding + institutionHeight + gap + addressLabelHeight +
        addressHeight + dividerGap + personHeight + timeHeight + bottomPadding;
      return { lineHeight, gap, institutionLines, addressLines, personLines, labelSize,
        topPadding, bottomPadding, institutionHeight, addressLabelHeight, addressHeight,
        personHeight, timeHeight, dividerGap, panelHeight };
    };

    layout = calculateLayout(fontSize);
    while (layout.panelHeight > height * 0.58 && fontSize > 6) {
      fontSize -= 1;
      layout = calculateLayout(fontSize);
    }

    const panelHeight = Math.min(layout.panelHeight, height * 0.62);
    const panelY = height - panelHeight - Math.max(4, height * 0.012);
    const radius = Math.max(5, fontSize * 0.55);

    context.save();
    context.shadowColor = 'rgba(0,0,0,.22)';
    context.shadowBlur = Math.max(4, fontSize * 0.6);
    context.fillStyle = 'rgba(5, 17, 30, 0.72)';
    drawRoundedPanel(context, panelX, panelY, panelWidth, panelHeight, radius);
    context.fill();
    context.shadowBlur = 0;

    let cursorY = panelY + layout.topPadding;
    const textX = panelX + horizontalPadding;

    context.textAlign = 'left';
    context.textBaseline = 'top';
    context.fillStyle = '#ffffff';
    context.font = `700 ${fontSize}px Arial, sans-serif`;
    context.fillText('KEMENTERIAN HUKUM', textX, cursorY, contentWidth);
    cursorY += layout.lineHeight * 0.92;
    context.fillStyle = '#e5c995';
    context.font = `600 ${fontSize * 0.76}px Arial, sans-serif`;
    context.fillText('KANWIL ACEH', textX, cursorY, contentWidth);
    cursorY += layout.lineHeight * 0.82;

    cursorY += layout.gap * 0.45;
    context.fillStyle = '#e5c995';
    context.font = `700 ${layout.labelSize}px Arial, sans-serif`;
    context.fillText('LOKASI', textX, cursorY);
    cursorY += layout.addressLabelHeight;

    context.fillStyle = '#ffffff';
    context.font = `500 ${fontSize * 0.88}px Arial, sans-serif`;
    layout.addressLines.forEach(line => {
      context.fillText(line, textX, cursorY, contentWidth);
      cursorY += layout.lineHeight;
    });

    cursorY += layout.dividerGap;
    context.strokeStyle = 'rgba(255,255,255,.34)';
    context.lineWidth = Math.max(1, fontSize * 0.045);
    context.beginPath();
    context.moveTo(textX, cursorY);
    context.lineTo(panelX + panelWidth - horizontalPadding, cursorY);
    context.stroke();
    cursorY += layout.gap;

    context.fillStyle = '#f0d9a8';
    context.font = `700 ${fontSize * 0.86}px Arial, sans-serif`;
    layout.personLines.forEach(line => {
      context.fillText(line, textX, cursorY, contentWidth);
      cursorY += layout.lineHeight;
    });

    context.fillStyle = '#ffffff';
    context.font = `500 ${fontSize * 0.82}px Arial, sans-serif`;
    context.fillText(stampTime, textX, cursorY, contentWidth);
    context.restore();

    return new Promise((resolve, reject) => canvas.toBlob(
      blob => blob ? resolve(blob) : reject(new Error('Gagal membuat foto.')),
      'image/jpeg', 0.92
    ));
  }

  function playShutterAnimation() {
    shutterFlash.classList.remove('is-hidden');
    shutterFlash.classList.remove('animate');
    // Force a reflow so repeated captures replay the short shutter flash.
    void shutterFlash.offsetWidth;
    shutterFlash.classList.add('animate');
    window.clearTimeout(flashTimer);
    flashTimer = window.setTimeout(() => {
      shutterFlash.classList.add('is-hidden');
      shutterFlash.classList.remove('animate');
    }, 420);
  }

  async function showCaptured(source, isCamera = false) {
    try {
      if (isCamera) playShutterAnimation();
      capturedBlob = await drawWatermark(source);
      video.classList.add('is-hidden');
      canvas.classList.remove('is-hidden');
      $('live-watermark').classList.add('is-hidden');
      $('camera-hint').classList.add('is-hidden');
      previewBadge.classList.remove('is-hidden');
      controls.classList.add('is-hidden');
      actions.classList.remove('is-hidden');
      toggleNavigation(false);
      notify('Periksa foto dan watermark sebelum mengunggah.');
    } catch (error) {
      console.error(error);
      notify(error.message || 'Gagal memproses foto.');
    }
  }

  captureButton.addEventListener('click', () => {
    if (!video.videoWidth) return notify('Kamera belum siap. Tunggu sebentar.');
    showCaptured(video, true);
  });
  switchButton.addEventListener('click', async () => {
    frontCamera = !frontCamera;
    await startCamera();
  });
  galleryButton.addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    const image = new Image();
    image.onload = () => showCaptured(image);
    image.onerror = () => notify('File foto tidak dapat dibuka.');
    image.src = URL.createObjectURL(file);
  });
  retakeButton.addEventListener('click', () => {
    capturedBlob = null;
    canvas.classList.add('is-hidden');
    video.classList.remove('is-hidden');
    $('live-watermark').classList.remove('is-hidden');
    $('camera-hint').classList.remove('is-hidden');
    previewBadge.classList.add('is-hidden');
    controls.classList.remove('is-hidden');
    actions.classList.add('is-hidden');
    fileInput.value = '';
  });


  async function uploadPhoto() {
    if (!capturedBlob) return notify('Ambil foto terlebih dahulu.');
    const employeeName = nameInput?.value.trim() || '';
    if (mode === 'attendance' && !employeeName) return notify('Pilih nama pegawai terlebih dahulu.');
    loading.classList.remove('is-hidden');
    uploadButton.disabled = true;
    try {
      const image = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = () => reject(new Error('Gagal membaca file foto.'));
        reader.readAsDataURL(capturedBlob);
      });
      const payload = {
        image,
        nama: employeeName,
        alamat: address,
        koordinat: latitude !== null && longitude !== null ? `${latitude}, ${longitude}` : 'Tidak ditemukan',
        timestamp: formatTime()
      };
      const response = await fetch(uploadUrl, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload)
      });
      const result = await response.json();
      if (!response.ok || result.status !== 'ok') throw new Error(result.message || 'Gagal menyimpan foto.');
      notify(mode === 'attendance' ? 'Presensi berhasil disimpan.' : 'Dokumentasi perjalanan dinas berhasil disimpan.');
      window.setTimeout(() => { window.location.assign('/list_absen'); }, 650);
    } catch (error) {
      console.error('Upload failed:', error);
      notify(error.message || 'Terjadi kesalahan saat menyimpan foto.');
      uploadButton.disabled = false;
    } finally {
      loading.classList.add('is-hidden');
    }
  }
  uploadButton.addEventListener('click', uploadPhoto);

  if (downloadButton) downloadButton.addEventListener('click', () => {
    if (!capturedBlob) return;
    const url = URL.createObjectURL(capturedBlob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `mitalon_perjadin_${formatFileTime()}.jpg`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  window.addEventListener('pagehide', () => stream?.getTracks().forEach(track => track.stop()));
  loadEmployees();
  locateDevice();
  startCamera();
})();
