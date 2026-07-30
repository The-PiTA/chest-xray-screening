const sampleButton = document.querySelector('#sample-button');
const analyzeButton = document.querySelector('#analyze-button');
const input = document.querySelector('#image-input');
const image = document.querySelector('#xray-image');
const layer = document.querySelector('#box-layer');
const list = document.querySelector('#finding-list');
const count = document.querySelector('#finding-count');
const message = document.querySelector('#result-message');
const studyName = document.querySelector('#study-name');
const engine = document.querySelector('#engine');
let imageDataUrl = '';
let lastResult = null;

function escapeHtml(value) { return String(value).replace(/[&<>'"]/g, character => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#039;','"':'&quot;'}[character])); }
function drawBoxes() {
  if (!lastResult || !image.naturalWidth) return;
  const canvasBounds = document.querySelector('#image-canvas').getBoundingClientRect();
  const imageBounds = image.getBoundingClientRect();
  layer.style.inset = 'auto';
  layer.style.left = `${imageBounds.left - canvasBounds.left}px`;
  layer.style.top = `${imageBounds.top - canvasBounds.top}px`;
  layer.style.width = `${imageBounds.width}px`;
  layer.style.height = `${imageBounds.height}px`;
  layer.innerHTML = '';
  lastResult.findings.forEach((item, index) => {
    const [x1, y1, x2, y2] = item.bbox;
    const box = document.createElement('div'); box.className = 'box';
    box.style.left = `${x1 / lastResult.image_width * 100}%`; box.style.top = `${y1 / lastResult.image_height * 100}%`;
    box.style.width = `${(x2 - x1) / lastResult.image_width * 100}%`; box.style.height = `${(y2 - y1) / lastResult.image_height * 100}%`;
    box.innerHTML = `<span>${index + 1} · ${escapeHtml(item.label)}</span>`; layer.appendChild(box);
  });
}
function renderResult(data) {
  const findings = data.findings || [];
  lastResult = data;
  count.textContent = `${findings.length} vùng`;
  message.textContent = data.message;
  engine.textContent = data.mode === 'yolo_checkpoint' ? 'YOLO CHECKPOINT' : 'DEMO CHECKPOINT';
  list.innerHTML = findings.length ? findings.map((item, index) => `<article class="finding"><span class="index">${String(index + 1).padStart(2,'0')}</span><div><b>${escapeHtml(item.label)}</b><small>Vùng ${index + 1} trên ảnh</small></div><strong>${Math.round(item.confidence * 100)}%</strong></article>`).join('') : '<p class="result-message">Không có vùng nào vượt ngưỡng hiển thị.</p>';
  requestAnimationFrame(drawBoxes);
}
async function loadSample() { image.src = '/sample/chest_xray_abnormal_sample.png'; studyName.textContent = 'CA MẪU · ẢNH CÔNG KHAI'; imageDataUrl = ''; analyzeButton.disabled = true; const response = await fetch('/api/studies/sample'); renderResult(await response.json()); }
input.addEventListener('change', event => { const file = event.target.files[0]; if (!file) return; const reader = new FileReader(); reader.onload = () => { imageDataUrl = reader.result; image.src = imageDataUrl; studyName.textContent = file.name.toUpperCase(); analyzeButton.disabled = false; layer.innerHTML = ''; list.innerHTML = ''; count.textContent = 'Chưa phân tích'; message.textContent = 'Ảnh đã sẵn sàng. Chọn “Phân tích ảnh” để gọi checkpoint YOLO.'; engine.textContent = 'SẴN SÀNG'; }; reader.readAsDataURL(file); });
analyzeButton.addEventListener('click', async () => { analyzeButton.disabled = true; message.textContent = 'Đang chạy object detection…'; try { const response = await fetch('/api/studies/analyze', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({image_data_url:imageDataUrl, confidence:0.35})}); const data = await response.json(); if (!response.ok) throw new Error(data.detail || 'Không thể phân tích ảnh.'); renderResult(data); } catch (error) { message.textContent = error.message; engine.textContent = 'CẦN CHECKPOINT'; } finally { analyzeButton.disabled = false; } });
sampleButton.addEventListener('click', loadSample); loadSample();
image.addEventListener('load', () => requestAnimationFrame(drawBoxes));
window.addEventListener('resize', () => requestAnimationFrame(drawBoxes));
