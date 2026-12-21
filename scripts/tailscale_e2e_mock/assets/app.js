const conn = document.getElementById('conn');
const healthEl = document.getElementById('health');
const itemsEl = document.getElementById('items');
const echoEl = document.getElementById('echo');

async function getJson(path, options) {
  const started = performance.now();
  const res = await fetch(path, { cache: 'no-store', ...options });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  const body = await res.json();
  body._latencyMs = Math.round(performance.now() - started);
  return body;
}

async function load() {
  try {
    const health = await getJson('/api/health');
    healthEl.textContent = JSON.stringify(health, null, 2);
    const items = await getJson('/api/items');
    itemsEl.innerHTML = '';
    for (const item of items.items) {
      const li = document.createElement('li');
      li.textContent = `#${item.id} ${item.name} (${item.status})`;
      itemsEl.appendChild(li);
    }
    conn.textContent = `online - ${health._latencyMs} ms`;
    conn.className = 'badge ok';
  } catch (err) {
    conn.textContent = `failed: ${err.message}`;
    conn.className = 'badge fail';
    healthEl.textContent = String(err);
  }
}

document.getElementById('echo-btn').addEventListener('click', async () => {
  echoEl.textContent = 'sending...';
  try {
    const payload = { message: 'hello from phone', sentAt: new Date().toISOString() };
    const data = await getJson('/api/echo', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload),
    });
    echoEl.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    echoEl.textContent = `failed: ${err.message}`;
  }
});

load();
