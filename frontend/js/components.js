/* ── Reusable render helpers ── */

function renderPostCard(post, currentUserId) {
  const author = post.author;
  const isOwn = author.id === currentUserId;

  const card = document.createElement('div');
  card.className = 'post-card';
  card.id = `post-${post.id}`;

  const avatarHtml = author.avatar_url
    ? `<img src="${author.avatar_url}" alt="${author.username}"/>`
    : `<span>${(author.first_name?.[0] || author.username[0]).toUpperCase()}</span>`;

  card.innerHTML = `
    <div class="post-header">
      <div class="avatar avatar-md" id="post-av-${post.id}"
        style="${!author.avatar_url ? 'background:' + avatarColor(author.username) + ';color:#fff' : ''}"
        onclick="goProfile(${author.id})" style="cursor:pointer">
        ${avatarHtml}
      </div>
      <div class="post-author-info" style="flex:1">
        <h4 style="cursor:pointer" onclick="goProfile(${author.id})">
          ${author.first_name || author.username} ${author.last_name || ''}
        </h4>
        <span>@${author.username} · ${timeAgo(post.created_at)}</span>
      </div>
      ${isOwn ? `<button class="action-btn btn-sm" onclick="deletePost(${post.id})" title="Delete post">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>
      </button>` : ''}
    </div>
    <p class="post-content">${escHtml(post.content)}</p>
    ${post.image_url ? `<div class="post-image"><img src="${post.image_url}" alt="post image"/></div>` : ''}
    <div class="post-actions">
      <button class="action-btn like-btn ${post.is_liked ? 'liked' : ''}" id="like-btn-${post.id}" onclick="toggleLike(${post.id})">
        <svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" fill="${post.is_liked ? 'currentColor' : 'none'}">
          <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"/>
        </svg>
        <span id="like-count-${post.id}">${post.likes_count}</span>
      </button>
      <button class="action-btn" onclick="toggleComments(${post.id})">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
        </svg>
        <span id="comment-count-${post.id}">${post.comments_count}</span>
      </button>
    </div>
    <div class="comments-section" id="comments-${post.id}">
      <div id="comments-list-${post.id}"></div>
      <div class="comment-input-wrap">
        <textarea class="comment-input" id="comment-input-${post.id}" placeholder="Write a comment…" rows="1"></textarea>
        <button class="comment-submit" onclick="submitComment(${post.id})">Post</button>
      </div>
    </div>`;

  return card;
}

function renderComment(comment, postId, currentUserId) {
  const author = comment.author;
  const isOwn = author.id === currentUserId;
  const div = document.createElement('div');
  div.className = 'comment-item';
  div.id = `comment-${comment.id}`;

  const avatarStyle = !author.avatar_url ? `background:${avatarColor(author.username)};color:#fff` : '';
  const avatarContent = author.avatar_url
    ? `<img src="${author.avatar_url}" alt="${author.username}"/>`
    : (author.first_name?.[0] || author.username[0]).toUpperCase();

  div.innerHTML = `
    <div class="avatar avatar-sm" style="${avatarStyle}">${avatarContent}</div>
    <div class="comment-body" style="flex:1">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <span class="comment-author">@${author.username}</span>
        ${isOwn ? `<button onclick="deleteComment(${postId},${comment.id})" style="background:none;color:var(--text3);font-size:.75rem;padding:0 2px">✕</button>` : ''}
      </div>
      <p class="comment-text">${escHtml(comment.content)}</p>
      <div class="comment-time">${timeAgo(comment.created_at)}</div>
    </div>`;
  return div;
}

function renderUserRow(profile, currentUserId, onFollow) {
  const user = profile.user;
  const div = document.createElement('div');
  div.className = 'user-suggestion';

  const avatarStyle = !profile.avatar_url ? `background:${avatarColor(user.username)};color:#fff` : '';
  const avatarContent = profile.avatar_url
    ? `<img src="${profile.avatar_url}" alt="${user.username}"/>`
    : (user.first_name?.[0] || user.username[0]).toUpperCase();

  const isOwn = user.id === currentUserId;

  div.innerHTML = `
    <div class="avatar avatar-sm" style="${avatarStyle}" onclick="goProfile(${user.id})" style="cursor:pointer">${avatarContent}</div>
    <div class="user-suggestion-info">
      <h5 onclick="goProfile(${user.id})" style="cursor:pointer">${user.first_name || user.username} ${user.last_name || ''}</h5>
      <span>@${user.username}</span>
    </div>
    ${!isOwn ? `<button class="btn-follow ${profile.is_following ? 'following' : ''}" id="follow-btn-${profile.id}"
      onclick="handleFollow(${profile.id}, this)">${profile.is_following ? 'Following' : 'Follow'}</button>` : ''}`;
  return div;
}

function escHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

function goProfile(userId) {
  window.location.href = `profile.html?id=${userId}`;
}
