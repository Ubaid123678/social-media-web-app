/* ─── API Client ─────────────────────────────────────── */
const BASE = 'http://localhost:8001/api';

function getToken() { return localStorage.getItem('token'); }
function setToken(t) { localStorage.setItem('token', t); }
function removeToken() { localStorage.removeItem('token'); }
function getUser() {
  try { return JSON.parse(localStorage.getItem('user')); } catch { return null; }
}
function setUser(u) { localStorage.setItem('user', JSON.stringify(u)); }
function removeUser() { localStorage.removeItem('user'); }

async function apiFetch(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };
  if (token) headers['Authorization'] = `Token ${token}`;

  // Don't set Content-Type for FormData (browser sets boundary automatically)
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    if (options.body && typeof options.body !== 'string') {
      options.body = JSON.stringify(options.body);
    }
  }

  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (res.status === 204) return {};
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw { status: res.status, data };
  return data;
}

const api = {
  // Auth
  register: (d) => apiFetch('/auth/register/', { method: 'POST', body: d }),
  login:    (d) => apiFetch('/auth/login/',    { method: 'POST', body: d }),
  logout:   ()  => apiFetch('/auth/logout/',   { method: 'POST' }),
  me:       ()  => apiFetch('/auth/me/'),

  // Profiles
  profiles:      (search = '') => apiFetch(`/profiles/${search ? '?search=' + encodeURIComponent(search) : ''}`),
  profile:       (id)          => apiFetch(`/profiles/${id}/`),
  profilePosts:  (id)          => apiFetch(`/profiles/${id}/posts/`),
  follow:        (id)          => apiFetch(`/profiles/${id}/follow/`, { method: 'POST' }),
  updateProfile: (fd)          => apiFetch('/profiles/update_profile/', { method: 'PATCH', body: fd }),

  // Posts
  posts:      (feed = 'all') => apiFetch(`/posts/?feed=${feed}`),
  createPost: (fd)           => apiFetch('/posts/', { method: 'POST', body: fd }),
  deletePost: (id)           => apiFetch(`/posts/${id}/`, { method: 'DELETE' }),
  likePost:   (id)           => apiFetch(`/posts/${id}/like/`, { method: 'POST' }),

  // Comments
  comments:      (postId)          => apiFetch(`/posts/${postId}/comments/`),
  addComment:    (postId, content) => apiFetch(`/posts/${postId}/comments/`, { method: 'POST', body: { content } }),
  deleteComment: (postId, id)      => apiFetch(`/posts/${postId}/comments/${id}/`, { method: 'DELETE' }),
};

/* ─── Utilities ─────────────────────────────────────── */
function avatarColor(username) {
  const colors = ['#7c5cfc','#a78bfa','#34d399','#60a5fa','#f472b6','#fb923c','#facc15'];
  let h = 0;
  for (let i = 0; i < username.length; i++) h = username.charCodeAt(i) + ((h << 5) - h);
  return colors[Math.abs(h) % colors.length];
}

function avatarEl(user, sizeClass = 'avatar-md') {
  const wrap = document.createElement('div');
  wrap.className = `avatar ${sizeClass}`;
  if (user.avatar_url) {
    const img = document.createElement('img');
    img.src = user.avatar_url;
    img.alt = user.username;
    wrap.appendChild(img);
  } else {
    wrap.style.background = avatarColor(user.username);
    wrap.style.color = '#fff';
    wrap.textContent = (user.first_name?.[0] || user.username[0]).toUpperCase();
  }
  return wrap;
}

function timeAgo(dateStr) {
  const diff = (Date.now() - new Date(dateStr)) / 1000;
  if (diff < 60) return 'just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  if (diff < 604800) return `${Math.floor(diff / 86400)}d ago`;
  return new Date(dateStr).toLocaleDateString();
}

function toast(msg, type = 'success') {
  let container = document.getElementById('toast-container');
  if (!container) {
    container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container';
    document.body.appendChild(container);
  }
  const t = document.createElement('div');
  t.className = `toast ${type}`;
  t.textContent = msg;
  container.appendChild(t);
  setTimeout(() => t.remove(), 3500);
}

function requireAuth() {
  if (!getToken()) { window.location.href = 'index.html'; return false; }
  return true;
}
