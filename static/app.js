async function request(path, options) {
  const response = await fetch(path, { headers: { 'Content-Type': 'application/json' }, ...options });
  if (!response.ok) { const body = await response.json().catch(() => ({})); throw new Error(body.detail || `Request failed (${response.status})`); }
  return response.json();
}
const esc = (value) => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function loadProjects() {
  const data = await request('/api/projects');
  document.querySelector('#project-count').textContent = data.projects.length;
  document.querySelector('#project-subtitle').textContent = `${data.projects.length} projects`;
  const host = document.querySelector('#project-list');
  host.className = data.projects.length ? '' : 'empty';
  host.innerHTML = data.projects.length ? data.projects.map(p => `<div class="project-row"><div><b>${esc(p.name)}</b><small>${esc(p.framework)} · ${esc(p.target)} · ${new Date(p.created_at).toLocaleString()}</small></div><span class="status">${esc(p.status)}</span></div>`).join('') : 'โปรเจกต์ที่สร้างจะแสดงที่นี่';
}
async function loadProviders() {
  const data = await request('/api/providers');
  const labels = {github:'GitHub',railway:'Railway',render:'Render',vercel:'Vercel',supabase:'Supabase'};
  document.querySelector('#provider-list').innerHTML = Object.entries(data).map(([key, value]) => `<div class="provider-row"><div><b>${labels[key] || esc(key)}</b><small>${esc(value.detail)}</small></div><span class="status">${esc(value.status.replaceAll('_',' '))}</span></div>`).join('');
}
document.querySelector('#project-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  const form = new FormData(event.currentTarget);
  const message = document.querySelector('#form-message');
  try {
    await request('/api/projects', { method: 'POST', body: JSON.stringify(Object.fromEntries(form.entries())) });
    event.currentTarget.reset(); message.textContent = 'สร้างโปรเจกต์ Draft สำเร็จ'; await loadProjects();
  } catch (error) { message.textContent = error.message; }
});
Promise.all([loadProjects(), loadProviders()]).catch(error => { document.querySelector('#form-message').textContent = error.message; });
