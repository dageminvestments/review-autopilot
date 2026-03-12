import os

# Read the current index.html
with open('static/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# The API section to insert before the Subscription card
api_section = '''    <div class="card">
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
'''

# Insert before the Subscription card
if 'API &amp; Integrations' not in html:
    html = html.replace('<div class="card">\n      <h2>Subscription</h2>', api_section + '\n    <div class="card">\n      <h2>Subscription</h2>')
    with open('static/index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    print('Fixed! API & Integrations section added.')
else:
    print('Already has API section.')
