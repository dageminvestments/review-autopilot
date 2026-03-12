import os

def w(path, content):
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(content)
    print(f'  Updated {path}')

print('Part 3: Updating dashboard and app.js...')

w('static/index.html', '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Review Autopilot - Dashboard</title>
  <link rel="stylesheet" href="/static/style.css" />
</head>
<body>
  <nav class="navbar">
    <div class="nav-brand">Review Autopilot</div>
    <div class="nav-tabs">
      <button class="nav-tab active" data-tab="dashboard">Dashboard</button>
      <button class="nav-tab" data-tab="customers">Customers</button>
      <button class="nav-tab" data-tab="reviews">Reviews</button>
      <button class="nav-tab" data-tab="settings">Settings</button>
    </div>
    <div class="nav-right">
      <div class="plan-badge-nav" id="plan-display">trial</div>
      <span class="nav-business" id="nav-business-name"></span>
      <button class="btn btn-ghost btn-sm" onclick="logout()">Log out</button>
    </div>
  </nav>

  <div id="upgrade-banner" class="upgrade-banner hidden">
    <span id="upgrade-banner-text"></span>
    <button class="btn btn-primary btn-sm" onclick="showUpgrade()">Upgrade Now</button>
  </div>

  <div id="tab-dashboard" class="tab-content active">
    <div class="page-header">
      <h1>Dashboard</h1>
      <p>Your review performance at a glance</p>
    </div>
    <div class="card usage-card" id="usage-card">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <span style="font-weight:600;font-size:14px">SMS Usage This Month</span>
        <span id="sms-usage-text" style="font-size:13px;color:var(--text-muted)"></span>
      </div>
      <div class="usage-bar">
        <div class="usage-fill" id="usage-fill"></div>
      </div>
      <div style="margin-top:10px;display:flex;gap:8px;align-items:center">
        <span id="plan-label" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--text-muted)"></span>
        <button class="btn btn-primary btn-sm" onclick="showUpgrade()" id="upgrade-btn">Upgrade Plan</button>
      </div>
    </div>
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-value" id="stat-total">-</div>
        <div class="stat-label">Total Reviews</div>
      </div>
      <div class="stat-card highlight">
        <div class="stat-value" id="stat-avg">-</div>
        <div class="stat-label">Average Rating</div>
      </div>
      <div class="stat-card">
        <div class="stat-value" id="stat-responded">-</div>
        <div class="stat-label">Responded</div>
      </div>
      <div class="stat-card warn">
        <div class="stat-value" id="stat-pending">-</div>
        <div class="stat-label">Awaiting Response</div>
      </div>
    </div>
    <div class="quick-actions">
      <h2>Quick Actions</h2>
      <div class="action-buttons">
        <button class="btn btn-primary" onclick="switchTab('customers')">+ Add Customer</button>
        <button class="btn btn-secondary" onclick="switchTab('reviews')">+ Log Review</button>
      </div>
    </div>
  </div>

  <div id="tab-customers" class="tab-content">
    <div class="page-header">
      <h1>Customers</h1>
      <p>Add customers and send them review requests via SMS</p>
    </div>
    <div class="card">
      <h2>Add Customer</h2>
      <form id="add-customer-form" class="form-inline">
        <input type="text" id="customer-name" placeholder="Customer name" required />
        <input type="tel" id="customer-phone" placeholder="+1 (555) 000-0000" required />
        <input type="text" id="customer-note" placeholder="Note (optional)" />
        <button type="submit" class="btn btn-primary">Add Customer</button>
      </form>
    </div>
    <div class="card">
      <h2>Customer List</h2>
      <div id="customers-list" class="table-container">
        <p class="empty-state">No customers yet. Add your first one above.</p>
      </div>
    </div>
  </div>

  <div id="tab-reviews" class="tab-content">
    <div class="page-header">
      <h1>Reviews</h1>
      <p>Log reviews from Google and generate AI responses</p>
    </div>
    <div class="card">
      <h2>Log a Review</h2>
      <form id="add-review-form">
        <div class="form-row">
          <div class="form-group">
            <label>Reviewer Name</label>
            <input type="text" id="review-name" placeholder="e.g. John D." />
          </div>
          <div class="form-group">
            <label>Star Rating</label>
            <div class="star-picker" id="star-picker">
              <span class="star" data-value="1">&#9733;</span>
              <span class="star" data-value="2">&#9733;</span>
              <span class="star" data-value="3">&#9733;</span>
              <span class="star" data-value="4">&#9733;</span>
              <span class="star" data-value="5">&#9733;</span>
            </div>
            <input type="hidden" id="review-rating" value="0" />
          </div>
        </div>
        <div class="form-group">
          <label>Review Text (paste from Google)</label>
          <textarea id="review-text" rows="3" placeholder="Paste the review text here..."></textarea>
        </div>
        <button type="submit" class="btn btn-primary">Log Review</button>
      </form>
    </div>
    <div class="card">
      <h2>Review Inbox</h2>
      <div id="reviews-list">
        <p class="empty-state">No reviews logged yet.</p>
      </div>
    </div>
  </div>

  <div id="tab-settings" class="tab-content">
    <div class="page-header">
      <h1>Settings</h1>
      <p>Configure your business info and SMS template</p>
    </div>
    <div class="card">
      <h2>Your Phone Number</h2>
      <div id="phone-number-display" style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
        <span id="tenant-phone" style="font-size:20px;font-weight:700;color:var(--primary)">Loading...</span>
        <span class="badge badge-success" id="phone-status"></span>
      </div>
      <p style="margin-top:8px;font-size:13px;color:var(--text-muted)">
        This is the number your customers receive SMS from. It was automatically assigned to your account.
      </p>
    </div>
    <div class="card">
      <h2>Business Info</h2>
      <form id="settings-form">
        <div class="form-group">
          <label>Business Name</label>
          <input type="text" id="setting-business-name" placeholder="e.g. Mario's Pizza" required />
        </div>
        <div class="form-group">
          <label>Google Review Link</label>
          <input type="url" id="setting-review-link" placeholder="https://g.page/r/YOUR_ID/review" required />
        </div>
        <div class="form-group">
          <label>SMS Template</label>
          <textarea id="setting-sms-template" rows="4"></textarea>
          <small>Variables: {customer_name}, {business_name}, {review_link}</small>
        </div>
        <button type="submit" class="btn btn-primary">Save Settings</button>
      </form>
    </div>
    <div class="card">
      <h2>API &amp; Integrations</h2>
      <p style="font-size:14px;color:var(--text-muted);margin-bottom:16px">
        Connect Zapier, Make, or your POS system to automatically add customers and send review requests.
      </p>
      <div class="form-group">
        <label>Your API Key</label>
        <div style="display:flex;gap:8px;align-items:center">
          <input type="text" id="api-key-display" readonly style="font-family:monospace;font-size:13px;background:var(--surface-2);flex:1" />
          <button class="btn btn-secondary btn-sm" onclick="copyApiKey()">Copy</button>
          <button class="btn btn-danger btn-sm" onclick="regenerateApiKey()">Regenerate</button>
        </div>
        <small>Keep this secret. Anyone with this key can add customers to your account.</small>
      </div>
      <div class="form-group">
        <label>Webhook URL</label>
        <div style="display:flex;gap:8px;align-items:center">
          <input type="text" id="webhook-url-display" readonly style="font-family:monospace;font-size:13px;background:var(--surface-2);flex:1" />
          <button class="btn btn-secondary btn-sm" onclick="copyWebhookUrl()">Copy</button>
        </div>
      </div>
      <div class="form-group">
        <label>Auto-Send SMS</label>
        <div style="display:flex;align-items:center;gap:10px">
          <button class="btn btn-sm" id="auto-send-toggle" onclick="toggleAutoSend()">Loading...</button>
          <span style="font-size:13px;color:var(--text-muted)">When enabled, SMS is sent automatically when a customer is added via API</span>
        </div>
      </div>
      <div style="margin-top:20px;padding:18px;background:var(--surface-2);border-radius:var(--radius-sm)">
        <h3 style="font-size:14px;font-weight:700;margin-bottom:10px">Zapier / Make Setup</h3>
        <ol style="font-size:13px;color:var(--text-muted);line-height:1.8;padding-left:18px">
          <li>Create a new Zap in Zapier (or Scenario in Make)</li>
          <li>Set your trigger (e.g. "New appointment in Calendly" or "New sale in Square")</li>
          <li>Add a Webhooks by Zapier action - choose POST</li>
          <li>Set the URL to your Webhook URL above</li>
          <li>Add header: X-API-Key = your API key above</li>
          <li>Set body type to JSON with: {"name": "customer name", "phone": "+1234567890"}</li>
          <li>Test it - the customer will appear in your dashboard and get an SMS automatically!</li>
        </ol>
      </div>
    </div>
    <div class="card">
      <h2>Subscription</h2>
      <div id="subscription-info"></div>
    </div>
  </div>

  <div id="upgrade-modal" class="modal-overlay hidden">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px">
        <h2 style="font-size:20px;font-weight:700">Upgrade Your Plan</h2>
        <button onclick="closeUpgrade()" style="background:none;border:none;font-size:20px;cursor:pointer;color:var(--text-muted)">x</button>
      </div>
      <div id="modal-plans" class="modal-plans"></div>
    </div>
  </div>

  <div id="toast" class="toast hidden"></div>
  <script src="/static/app.js"></script>
</body>
</html>
''')

w('static/app.js', '''const token = localStorage.getItem('ra_token');
if (!token) window.location.href = '/login';

async function api(method, path, body) {
  const headers = { 'Authorization': 'Bearer ' + token };
  if (body) headers['Content-Type'] = 'application/json';
  const res = await fetch(path, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 401) {
    localStorage.removeItem('ra_token');
    window.location.href = '/login';
    return;
  }
  if (!res.ok) {
    const err = await res.json().catch(function() { return { detail: 'Request failed' }; });
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

function switchTab(name) {
  document.querySelectorAll('.tab-content').forEach(function(el) { el.classList.remove('active'); });
  document.querySelectorAll('.nav-tab').forEach(function(el) { el.classList.remove('active'); });
  document.getElementById('tab-' + name).classList.add('active');
  document.querySelector('[data-tab="' + name + '"]').classList.add('active');
}

document.querySelectorAll('.nav-tab').forEach(function(tab) {
  tab.addEventListener('click', function() { switchTab(tab.dataset.tab); });
});

function toast(msg, type) {
  if (!type) type = 'success';
  var el = document.getElementById('toast');
  el.textContent = msg;
  el.className = 'toast ' + type;
  setTimeout(function() { el.className = 'toast hidden'; }, 3500);
}

function logout() {
  localStorage.removeItem('ra_token');
  localStorage.removeItem('ra_business');
  window.location.href = '/login';
}

async function loadAccountInfo() {
  try {
    const me = await api('GET', '/api/auth/me');
    document.getElementById('nav-business-name').textContent = me.business_name;
    var planEl = document.getElementById('plan-display');
    planEl.textContent = me.plan.toUpperCase();
    planEl.className = 'plan-badge-nav plan-' + me.plan;
    var used = me.sms_sent_this_month;
    var limit = me.sms_limit;
    var pct = limit >= 99999 ? 5 : Math.min(100, Math.round((used / limit) * 100));
    document.getElementById('sms-usage-text').textContent = limit >= 99999 ? used + ' sent (Unlimited)' : used + ' / ' + limit;
    var fill = document.getElementById('usage-fill');
    fill.style.width = pct + '%';
    fill.className = 'usage-fill ' + (pct >= 90 ? 'danger' : pct >= 70 ? 'warn' : '');
    document.getElementById('plan-label').textContent = me.plan + ' plan';
    if (me.plan === 'pro') {
      document.getElementById('upgrade-btn').style.display = 'none';
    }
    var banner = document.getElementById('upgrade-banner');
    var bannerText = document.getElementById('upgrade-banner-text');
    if (me.plan === 'trial') {
      bannerText.textContent = 'You are on the free trial (' + used + '/' + limit + ' SMS used). Upgrade to keep sending.';
      banner.classList.remove('hidden');
    } else if (pct >= 90) {
      bannerText.textContent = 'You have used ' + pct + '% of your SMS limit this month.';
      banner.classList.remove('hidden');
    }
    if (me.twilio_number) {
      document.getElementById('tenant-phone').textContent = me.twilio_number;
      document.getElementById('phone-status').textContent = 'Active';
    } else {
      document.getElementById('tenant-phone').textContent = 'No number assigned';
      document.getElementById('phone-status').textContent = 'Contact support';
      document.getElementById('phone-status').className = 'badge badge-warning';
    }
    document.getElementById('subscription-info').innerHTML = '<p style="margin-bottom:12px">Current plan: <strong style="text-transform:capitalize">' + me.plan + '</strong></p>' + (me.plan !== 'pro' ? '<button class="btn btn-primary" onclick="showUpgrade()">Upgrade Plan</button>' : '<span class="badge badge-success">Max plan active</span>');
  } catch (e) {
    console.error('Failed to load account info', e);
  }
}

async function showUpgrade() {
  document.getElementById('upgrade-modal').classList.remove('hidden');
  var container = document.getElementById('modal-plans');
  container.innerHTML = '<p style="text-align:center;color:var(--text-muted)">Loading plans...</p>';
  try {
    const plans = await api('GET', '/api/billing/plans');
    container.innerHTML = plans.map(function(p) { return '<div class="modal-plan-card"><div class="plan-name">' + p.name + '</div><div class="plan-price">$' + p.price + '<span>/mo</span></div><div style="font-size:13px;color:var(--text-muted);margin-bottom:16px">' + (p.sms_limit === 'Unlimited' ? 'Unlimited SMS' : p.sms_limit + ' SMS/month') + '</div><button class="btn btn-primary" style="width:100%" onclick="startCheckout(\\'' + p.id + '\\', this)">Select ' + p.name + '</button></div>'; }).join('');
  } catch (e) {
    container.innerHTML = '<p style="color:var(--danger);text-align:center">' + e.message + '</p>';
  }
}

function closeUpgrade() {
  document.getElementById('upgrade-modal').classList.add('hidden');
}

async function startCheckout(plan, btn) {
  btn.disabled = true;
  btn.textContent = 'Redirecting...';
  try {
    const result = await api('POST', '/api/billing/checkout', { plan: plan });
    window.location.href = result.url;
  } catch (e) {
    toast(e.message, 'error');
    btn.disabled = false;
    btn.textContent = 'Select ' + plan;
  }
}

document.getElementById('upgrade-modal').addEventListener('click', function(e) {
  if (e.target === e.currentTarget) closeUpgrade();
});

async function loadDashboard() {
  try {
    const stats = await api('GET', '/api/reviews/stats');
    document.getElementById('stat-total').textContent = stats.total;
    document.getElementById('stat-avg').textContent = stats.average_rating || '-';
    document.getElementById('stat-responded').textContent = stats.responded;
    document.getElementById('stat-pending').textContent = stats.pending;
  } catch (e) {}
}

async function loadCustomers() {
  try {
    const customers = await api('GET', '/api/customers');
    var container = document.getElementById('customers-list');
    if (!customers.length) {
      container.innerHTML = '<p class="empty-state">No customers yet. Add your first one above.</p>';
      return;
    }
    var html = '<table><thead><tr><th>Name</th><th>Phone</th><th>Note</th><th>Status</th><th>Actions</th></tr></thead><tbody>';
    customers.forEach(function(c) {
      html += '<tr><td><strong>' + esc(c.name) + '</strong></td><td>' + esc(c.phone) + '</td><td style="color:var(--text-muted)">' + esc(c.note) + '</td><td>' + (c.review_requested ? '<span class="badge badge-success">Sent</span>' : '<span class="badge badge-pending">Not sent</span>') + '</td><td><div style="display:flex;gap:6px"><button class="btn btn-success btn-sm" onclick="sendRequest(' + c.id + ', this)">' + (c.review_requested ? 'Re-send' : 'Send Request') + '</button><button class="btn btn-danger btn-sm" onclick="deleteCustomer(' + c.id + ')">Delete</button></div></td></tr>';
    });
    html += '</tbody></table>';
    container.innerHTML = html;
  } catch (e) {
    toast(e.message, 'error');
  }
}

document.getElementById('add-customer-form').addEventListener('submit', async function(e) {
  e.preventDefault();
  var name = document.getElementById('customer-name').value.trim();
  var phone = document.getElementById('customer-phone').value.trim();
  var note = document.getElementById('customer-note').value.trim();
  try {
    await api('POST', '/api/customers', { name: name, phone: phone, note: note });
    toast('Customer added!');
    e.target.reset();
    loadCustomers();
  } catch (err) {
    toast(err.message, 'error');
  }
});

async function sendRequest(id, btn) {
  var original = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'Sending...';
  try {
    var result = await api('POST', '/api/customers/' + id + '/send-request');
    if (result.success) {
      toast('SMS sent!');
      loadCustomers();
      loadAccountInfo();
    } else {
      toast(result.error || 'Failed to send SMS', 'error');
    }
  } catch (err) {
    toast(err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = original;
  }
}

async function deleteCustomer(id) {
  if (!confirm('Delete this customer?')) return;
  try {
    await api('DELETE', '/api/customers/' + id);
    toast('Customer deleted');
    loadCustomers();
  } catch (err) {
    toast(err.message, 'error');
  }
}

var selectedRating = 0;

document.querySelectorAll('.star-picker .star').forEach(function(star) {
  star.addEventListener('mouseover', function() { highlightStars(+star.dataset.value); });
  star.addEventListener('mouseleave', function() { highlightStars(selectedRating); });
  star.addEventListener('click', function() {
    selectedRating = +star.dataset.value;
    document.getElementById('review-rating').value = selectedRating;
    highlightStars(selectedRating);
  });
});

function highlightStars(n) {
  document.querySelectorAll('.star-picker .star').forEach(function(s) {
    s.classList.toggle('active', +s.dataset.value <= n);
  });
}

document.getElementById('add-review-form').addEventListener('submit', async function(e) {
  e.preventDefault();
  var rating = parseInt(document.getElementById('review-rating').value);
  if (!rating) { toast('Please select a star rating', 'error'); return; }
  var data = {
    reviewer_name: document.getElementById('review-name').value.trim() || 'Anonymous',
    rating: rating,
    review_text: document.getElementById('review-text').value.trim(),
  };
  try {
    await api('POST', '/api/reviews', data);
    toast('Review logged!');
    e.target.reset();
    selectedRating = 0;
    highlightStars(0);
    loadReviews();
    loadDashboard();
  } catch (err) {
    toast(err.message, 'error');
  }
});

async function loadReviews() {
  try {
    const reviews = await api('GET', '/api/reviews');
    var container = document.getElementById('reviews-list');
    if (!reviews.length) {
      container.innerHTML = '<p class="empty-state">No reviews logged yet. Add your first one above.</p>';
      return;
    }
    var html = '';
    reviews.forEach(function(r) {
      var stars = '';
      for (var i = 0; i < r.rating; i++) stars += '&#9733;';
      for (var j = r.rating; j < 5; j++) stars += '&#9734;';
      html += '<div class="review-card ' + (r.responded ? 'responded' : '') + '" id="review-' + r.id + '"><div class="review-header"><span class="review-name">' + esc(r.reviewer_name) + '</span><span class="stars">' + stars + '</span>' + (r.responded ? '<span class="badge badge-success">Responded</span>' : '<span class="badge badge-warning">Needs Response</span>') + '</div>';
      if (r.review_text) html += '<div class="review-text">"' + esc(r.review_text) + '"</div>';
      if (r.ai_response) {
        html += '<div class="review-response"><strong>AI Response:</strong><br/>' + esc(r.ai_response) + '</div>';
        html += '<div style="display:flex;gap:8px;margin-bottom:8px"><button class="btn btn-sm btn-secondary" onclick="copyResponse(' + r.id + ')">Copy</button></div>';
      }
      html += '<div class="review-actions"><button class="btn btn-ai" onclick="generateResponse(' + r.id + ', this)">Generate AI Response</button>';
      if (!r.responded) html += '<button class="btn btn-success btn-sm" onclick="markResponded(' + r.id + ')">Mark Responded</button>';
      html += '<button class="btn btn-danger btn-sm" onclick="deleteReview(' + r.id + ')">Delete</button></div></div>';
    });
    container.innerHTML = html;
  } catch (e) {
    toast(e.message, 'error');
  }
}

async function generateResponse(id, btn) {
  var original = btn.textContent;
  btn.disabled = true;
  btn.textContent = 'Generating...';
  try {
    await api('POST', '/api/reviews/' + id + '/generate-response');
    toast('Response generated!');
    loadReviews();
    loadDashboard();
  } catch (err) {
    toast(err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = original;
  }
}

async function markResponded(id) {
  try {
    await api('POST', '/api/reviews/' + id + '/mark-responded');
    toast('Marked as responded');
    loadReviews();
    loadDashboard();
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function deleteReview(id) {
  if (!confirm('Delete this review?')) return;
  try {
    await api('DELETE', '/api/reviews/' + id);
    toast('Review deleted');
    loadReviews();
    loadDashboard();
  } catch (err) {
    toast(err.message, 'error');
  }
}

function copyResponse(id) {
  var card = document.getElementById('review-' + id);
  var responseEl = card.querySelector('.review-response');
  if (!responseEl) return;
  var text = responseEl.textContent.replace('AI Response:', '').trim();
  navigator.clipboard.writeText(text).then(function() { toast('Copied to clipboard!'); });
}

async function loadSettings() {
  try {
    var s = await api('GET', '/api/settings');
    document.getElementById('setting-business-name').value = s.business_name || '';
    document.getElementById('setting-review-link').value = s.google_review_link || '';
    document.getElementById('setting-sms-template').value = s.sms_template || '';
    document.getElementById('api-key-display').value = s.api_key || 'No API key';
    document.getElementById('webhook-url-display').value = window.location.origin + '/api/webhook/customer';
    var toggleBtn = document.getElementById('auto-send-toggle');
    if (s.auto_send_sms) {
      toggleBtn.textContent = 'ON - Auto-sending';
      toggleBtn.className = 'btn btn-sm btn-success';
    } else {
      toggleBtn.textContent = 'OFF - Manual only';
      toggleBtn.className = 'btn btn-sm btn-secondary';
    }
  } catch (e) {}
}

function copyApiKey() {
  var el = document.getElementById('api-key-display');
  navigator.clipboard.writeText(el.value).then(function() { toast('API key copied!'); });
}

function copyWebhookUrl() {
  var el = document.getElementById('webhook-url-display');
  navigator.clipboard.writeText(el.value).then(function() { toast('Webhook URL copied!'); });
}

async function regenerateApiKey() {
  if (!confirm('Regenerate your API key? Your old key will stop working immediately.')) return;
  try {
    var result = await api('POST', '/api/settings/regenerate-api-key');
    document.getElementById('api-key-display').value = result.api_key;
    toast('New API key generated!');
  } catch (err) {
    toast(err.message, 'error');
  }
}

async function toggleAutoSend() {
  try {
    var result = await api('PUT', '/api/settings/auto-send');
    var toggleBtn = document.getElementById('auto-send-toggle');
    if (result.auto_send_sms) {
      toggleBtn.textContent = 'ON - Auto-sending';
      toggleBtn.className = 'btn btn-sm btn-success';
      toast('Auto-send enabled');
    } else {
      toggleBtn.textContent = 'OFF - Manual only';
      toggleBtn.className = 'btn btn-sm btn-secondary';
      toast('Auto-send disabled');
    }
  } catch (err) {
    toast(err.message, 'error');
  }
}

document.getElementById('settings-form').addEventListener('submit', async function(e) {
  e.preventDefault();
  try {
    await api('PUT', '/api/settings', {
      business_name: document.getElementById('setting-business-name').value.trim(),
      google_review_link: document.getElementById('setting-review-link').value.trim(),
      sms_template: document.getElementById('setting-sms-template').value.trim(),
    });
    toast('Settings saved!');
    loadAccountInfo();
  } catch (err) {
    toast(err.message, 'error');
  }
});

function esc(str) {
  return String(str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

var params = new URLSearchParams(window.location.search);
if (params.get('upgraded') === '1') {
  toast('Plan upgraded successfully!');
  history.replaceState({}, '', '/dashboard');
}

loadAccountInfo();
loadDashboard();
loadCustomers();
loadReviews();
loadSettings();
''')

print()
print('All done! All v2 files updated.')
print('Start the server: python -m uvicorn main:app --reload')
