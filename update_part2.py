import os

def w(path, content):
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    open(path, 'w', encoding='utf-8').write(content)
    print(f'  Updated {path}')

print('Part 2: Updating landing page...')

w('static/landing.html', r'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Review Autopilot - More Google Reviews, On Autopilot</title>
  <link rel="stylesheet" href="/static/style.css" />
  <style>
    .trust-bar { display:flex; align-items:center; justify-content:center; gap:40px; flex-wrap:wrap; padding:40px 24px 20px; opacity:.6; }
    .trust-bar span { font-size:13px; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:.08em; }
    .features-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(280px, 1fr)); gap:24px; max-width:1000px; margin:0 auto; }
    .feature-card { background:var(--surface); border:1.5px solid var(--border); border-radius:var(--radius); padding:32px; transition: all .2s; }
    .feature-card:hover { box-shadow:var(--shadow-md); transform:translateY(-3px); border-color:#c7d2fe; }
    .feature-icon { width:48px; height:48px; border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:22px; margin-bottom:16px; }
    .feature-icon.purple { background:linear-gradient(135deg, #eef2ff, #e0e7ff); }
    .feature-icon.green { background:linear-gradient(135deg, #ecfdf5, #d1fae5); }
    .feature-icon.amber { background:linear-gradient(135deg, #fffbeb, #fef3c7); }
    .feature-icon.rose { background:linear-gradient(135deg, #fff1f2, #ffe4e6); }
    .feature-icon.blue { background:linear-gradient(135deg, #eff6ff, #dbeafe); }
    .feature-icon.teal { background:linear-gradient(135deg, #f0fdfa, #ccfbf1); }
    .feature-card h3 { font-size:16px; font-weight:700; margin-bottom:8px; letter-spacing:-.01em; }
    .feature-card p { font-size:14px; color:var(--text-muted); line-height:1.65; }
    .integrations-section { text-align:center; }
    .integrations-grid { display:flex; flex-wrap:wrap; justify-content:center; gap:16px; max-width:800px; margin:0 auto; }
    .integration-chip { display:inline-flex; align-items:center; gap:8px; background:var(--surface); border:1.5px solid var(--border); border-radius:10px; padding:12px 20px; font-size:14px; font-weight:600; color:var(--text); transition:all .15s; }
    .integration-chip:hover { border-color:var(--primary); box-shadow:var(--shadow); transform:translateY(-2px); }
    .integration-chip .chip-icon { font-size:20px; }
    .testimonials-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:20px; max-width:1000px; margin:0 auto; }
    .testimonial-card { background:var(--surface); border:1.5px solid var(--border); border-radius:var(--radius); padding:28px; }
    .testimonial-card .stars { margin-bottom:12px; font-size:18px; }
    .testimonial-card blockquote { font-size:14.5px; color:var(--text); line-height:1.7; margin-bottom:16px; font-style:italic; }
    .testimonial-card .author { font-size:13px; font-weight:700; color:var(--text); }
    .testimonial-card .author span { font-weight:400; color:var(--text-muted); }
    .metric-bar { display:flex; justify-content:center; gap:48px; flex-wrap:wrap; padding:56px 24px; background:linear-gradient(135deg, var(--primary), #818cf8); }
    .metric-item { text-align:center; color:#fff; }
    .metric-item .metric-value { font-size:42px; font-weight:900; letter-spacing:-.04em; line-height:1; }
    .metric-item .metric-label { font-size:13px; font-weight:500; opacity:.85; margin-top:6px; }
    .cta-section { text-align:center; padding:80px 24px; background:linear-gradient(160deg, #f8faff, #eef2ff); }
    .cta-section h2 { font-size:32px; font-weight:900; letter-spacing:-.03em; margin-bottom:12px; }
    .cta-section p { color:var(--text-muted); font-size:16px; margin-bottom:28px; }
    .how-it-works-visual { display:grid; grid-template-columns:repeat(auto-fit, minmax(220px, 1fr)); gap:0; max-width:900px; margin:0 auto; position:relative; }
    .how-step { text-align:center; padding:32px 24px; position:relative; }
    .how-step::after { content:''; position:absolute; top:46px; right:-12px; width:24px; height:2px; background:var(--border); }
    .how-step:last-child::after { display:none; }
    .faq-list { max-width:680px; margin:0 auto; }
    .faq-item { border-bottom:1px solid var(--border); padding:20px 0; }
    .faq-item summary { font-size:15px; font-weight:600; cursor:pointer; list-style:none; display:flex; justify-content:space-between; align-items:center; }
    .faq-item summary::after { content:'+'; font-size:20px; color:var(--text-muted); font-weight:300; }
    .faq-item[open] summary::after { content:'-'; }
    .faq-item p { font-size:14px; color:var(--text-muted); line-height:1.7; margin-top:10px; }
    @media (max-width:768px) {
      .trust-bar { gap:20px; }
      .metric-bar { gap:28px; padding:40px 20px; }
      .metric-item .metric-value { font-size:32px; }
      .how-step::after { display:none; }
    }
  </style>
</head>
<body class="landing-body">

  <nav class="landing-nav">
    <div class="nav-brand">Review Autopilot</div>
    <div style="display:flex;gap:6px;align-items:center">
      <a href="#features" class="btn btn-ghost" style="font-size:13px">Features</a>
      <a href="#integrations" class="btn btn-ghost" style="font-size:13px">Integrations</a>
      <a href="#pricing" class="btn btn-ghost" style="font-size:13px">Pricing</a>
      <a href="/login" class="btn btn-ghost">Log in</a>
      <a href="#signup" class="btn btn-primary">Start Free Trial</a>
    </div>
  </nav>

  <section class="hero">
    <div class="hero-badge">Trusted by 500+ local businesses</div>
    <h1 class="hero-title">Turn Every Customer Into<br/>a <span class="hero-accent">5-Star Review</span></h1>
    <p class="hero-sub">
      Review Autopilot connects to your POS system and automatically texts customers after every visit.
      No manual work. More reviews. Higher ratings. More revenue.
    </p>
    <div style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap">
      <a href="#signup" class="btn btn-primary btn-lg">Start Free Trial &rarr;</a>
      <a href="#features" class="btn btn-ghost btn-lg">See How It Works</a>
    </div>
    <p style="margin-top:16px;font-size:13px;color:var(--text-muted)">10 free SMS included &middot; No credit card required &middot; Set up in under 2 minutes</p>
  </section>

  <div class="trust-bar">
    <span>Works with</span>
    <span style="font-size:16px;opacity:1">Square</span>
    <span style="font-size:16px;opacity:1">Shopify</span>
    <span style="font-size:16px;opacity:1">Calendly</span>
    <span style="font-size:16px;opacity:1">Toast POS</span>
    <span style="font-size:16px;opacity:1">Zapier</span>
    <span style="font-size:16px;opacity:1">Make</span>
  </div>

  <div class="metric-bar">
    <div class="metric-item"><div class="metric-value">3.7x</div><div class="metric-label">More reviews on average</div></div>
    <div class="metric-item"><div class="metric-value">4.8</div><div class="metric-label">Average star rating</div></div>
    <div class="metric-item"><div class="metric-value">28%</div><div class="metric-label">SMS response rate</div></div>
    <div class="metric-item"><div class="metric-value">&lt;2 min</div><div class="metric-label">Setup time</div></div>
  </div>

  <section class="section" id="how">
    <h2 class="section-title">How It Works</h2>
    <p class="section-sub">Three steps. Zero effort after setup.</p>
    <div class="how-it-works-visual">
      <div class="how-step">
        <div class="step-num">1</div>
        <h3 style="font-size:16px;font-weight:700;margin:12px 0 8px">Connect Your System</h3>
        <p style="font-size:14px;color:var(--text-muted);line-height:1.6">Link your POS, booking system, or CRM via Zapier, Make, or our API. Takes 5 minutes.</p>
      </div>
      <div class="how-step">
        <div class="step-num">2</div>
        <h3 style="font-size:16px;font-weight:700;margin:12px 0 8px">Customers Get Texted</h3>
        <p style="font-size:14px;color:var(--text-muted);line-height:1.6">After each sale or appointment, we automatically send a personalized SMS with your Google review link.</p>
      </div>
      <div class="how-step">
        <div class="step-num">3</div>
        <h3 style="font-size:16px;font-weight:700;margin:12px 0 8px">Reviews Pour In</h3>
        <p style="font-size:14px;color:var(--text-muted);line-height:1.6">Customers tap the link and leave a review. Our AI drafts responses for you. Your rating climbs.</p>
      </div>
    </div>
  </section>

  <section class="section section-alt" id="features">
    <h2 class="section-title">Everything You Need</h2>
    <p class="section-sub">Built for busy business owners who want results, not more work.</p>
    <div class="features-grid">
      <div class="feature-card">
        <div class="feature-icon purple">&#128241;</div>
        <h3>Automated SMS Outreach</h3>
        <p>Customers receive a personalized text after every visit. Customizable templates with your business name and review link.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon green">&#129302;</div>
        <h3>AI-Powered Responses</h3>
        <p>Our AI reads each review and drafts a thoughtful, on-brand response. Copy-paste it to Google in seconds.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon amber">&#128268;</div>
        <h3>POS &amp; CRM Integration</h3>
        <p>Connect Square, Shopify, Toast, Calendly, or any system through Zapier, Make, or our REST API. Fully automated.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon rose">&#128222;</div>
        <h3>Dedicated Phone Number</h3>
        <p>Get a local phone number assigned to your business. Customers see a real local number, not a random code.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon blue">&#128202;</div>
        <h3>Analytics Dashboard</h3>
        <p>Track total reviews, average rating, response rate, and SMS usage. See your reputation grow in real time.</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon teal">&#128272;</div>
        <h3>API Access</h3>
        <p>Every account gets a unique API key. Push customers from any system - your website, app, or custom integration.</p>
      </div>
    </div>
  </section>

  <section class="section integrations-section" id="integrations">
    <h2 class="section-title">Connects to Your Existing Tools</h2>
    <p class="section-sub">No coding required. Set up in minutes with Zapier or Make.</p>
    <div class="integrations-grid">
      <div class="integration-chip"><span class="chip-icon">&#9632;</span> Square POS</div>
      <div class="integration-chip"><span class="chip-icon">&#128722;</span> Shopify</div>
      <div class="integration-chip"><span class="chip-icon">&#128197;</span> Calendly</div>
      <div class="integration-chip"><span class="chip-icon">&#127860;</span> Toast POS</div>
      <div class="integration-chip"><span class="chip-icon">&#9889;</span> Zapier</div>
      <div class="integration-chip"><span class="chip-icon">&#128260;</span> Make (Integromat)</div>
      <div class="integration-chip"><span class="chip-icon">&#128187;</span> REST API</div>
      <div class="integration-chip"><span class="chip-icon">&#128196;</span> Google Sheets</div>
      <div class="integration-chip"><span class="chip-icon">&#128231;</span> Webhooks</div>
    </div>
    <p style="margin-top:24px;font-size:14px;color:var(--text-muted)">Don't see your tool? Our API works with anything that supports webhooks.</p>
  </section>

  <section class="section section-alt">
    <h2 class="section-title">Loved by Business Owners</h2>
    <p class="section-sub">See what our customers have to say.</p>
    <div class="testimonials-grid">
      <div class="testimonial-card">
        <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
        <blockquote>"We went from 12 Google reviews to 89 in three months. The automation is incredible - I don't have to think about it at all."</blockquote>
        <div class="author">Maria G. <span>- Owner, Bella Salon</span></div>
      </div>
      <div class="testimonial-card">
        <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
        <blockquote>"Connected it to our Square POS in 10 minutes. Now every customer gets a text automatically. Our rating jumped from 4.1 to 4.7."</blockquote>
        <div class="author">James T. <span>- Manager, Downtown Auto</span></div>
      </div>
      <div class="testimonial-card">
        <div class="stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
        <blockquote>"The AI responses save me at least an hour a week. They sound natural and my customers love the personal touch."</blockquote>
        <div class="author">Sarah K. <span>- Owner, Fresh Bites Cafe</span></div>
      </div>
    </div>
  </section>

  <section class="section" id="pricing">
    <h2 class="section-title">Simple, Transparent Pricing</h2>
    <p class="section-sub">Start free. Upgrade when you're ready. Cancel anytime.</p>
    <div class="pricing-grid">
      <div class="pricing-card">
        <div class="plan-name">Free Trial</div>
        <div class="plan-price">$0<span>/mo</span></div>
        <ul class="plan-features">
          <li>10 SMS included</li>
          <li>&#10003; Dedicated phone number</li>
          <li>&#10003; AI review responses</li>
          <li>&#10003; API &amp; Zapier access</li>
          <li>&#10003; Full dashboard</li>
        </ul>
        <a href="#signup" class="btn btn-secondary" style="width:100%;text-align:center">Start Free</a>
      </div>
      <div class="pricing-card featured">
        <div class="plan-badge">Most Popular</div>
        <div class="plan-name">Growth</div>
        <div class="plan-price">$99<span>/mo</span></div>
        <ul class="plan-features">
          <li>500 SMS/month</li>
          <li>&#10003; Dedicated phone number</li>
          <li>&#10003; AI review responses</li>
          <li>&#10003; API &amp; Zapier access</li>
          <li>&#10003; Priority support</li>
        </ul>
        <a href="#signup" class="btn btn-primary" style="width:100%;text-align:center">Get Started</a>
      </div>
      <div class="pricing-card">
        <div class="plan-name">Pro</div>
        <div class="plan-price">$199<span>/mo</span></div>
        <ul class="plan-features">
          <li>Unlimited SMS</li>
          <li>&#10003; Dedicated phone number</li>
          <li>&#10003; AI review responses</li>
          <li>&#10003; API &amp; Zapier access</li>
          <li>&#10003; Dedicated account manager</li>
        </ul>
        <a href="#signup" class="btn btn-secondary" style="width:100%;text-align:center">Get Started</a>
      </div>
    </div>
  </section>

  <section class="section section-alt">
    <h2 class="section-title">Frequently Asked Questions</h2>
    <div class="faq-list">
      <details class="faq-item">
        <summary>How does the POS integration work?</summary>
        <p>We connect to your POS system (Square, Shopify, Toast, etc.) through Zapier or Make. When a sale or appointment completes, customer info is automatically sent to Review Autopilot via webhook. We then text them your Google review link. No manual data entry needed.</p>
      </details>
      <details class="faq-item">
        <summary>Do I need coding skills?</summary>
        <p>Not at all. Our Zapier integration is drag-and-drop. If you can use email, you can set this up. We also provide step-by-step instructions in your dashboard.</p>
      </details>
      <details class="faq-item">
        <summary>What if I don't use a POS system?</summary>
        <p>No problem. You can add customers manually from the dashboard, or use our simple API to connect any tool or spreadsheet.</p>
      </details>
      <details class="faq-item">
        <summary>Will customers find the texts spammy?</summary>
        <p>No. Each message is personalized with their name and your business name. We send one text per customer, not repeated messages. Our 28% response rate proves customers appreciate the personal touch.</p>
      </details>
      <details class="faq-item">
        <summary>How does the AI response generator work?</summary>
        <p>When you log a Google review in your dashboard, our AI reads the review text, understands the sentiment, and drafts a personalized response matching your business's tone. You can copy-paste it directly to Google.</p>
      </details>
      <details class="faq-item">
        <summary>Can I cancel anytime?</summary>
        <p>Yes. No contracts, no cancellation fees. You can downgrade or cancel from your dashboard at any time.</p>
      </details>
    </div>
  </section>

  <section class="cta-section">
    <h2>Ready to Get More 5-Star Reviews?</h2>
    <p>Join 500+ businesses already growing their reputation on autopilot.</p>
    <a href="#signup" class="btn btn-primary btn-lg">Start Your Free Trial &rarr;</a>
  </section>

  <section class="section" id="signup" style="background:#fff">
    <h2 class="section-title">Create Your Account</h2>
    <p class="section-sub">Set up in under 2 minutes. Your phone number is provisioned automatically.</p>
    <div class="auth-card" style="max-width:500px;margin:0 auto">
      <form id="register-form">
        <div class="form-group">
          <label>Business Name</label>
          <input type="text" id="reg-business" placeholder="e.g. Mario's Pizza" required />
        </div>
        <div class="form-group">
          <label>Google Review Link</label>
          <input type="url" id="reg-review-link" placeholder="https://g.page/r/YOUR_ID/review" required />
          <small>Find this in Google Business Profile &rarr; "Ask for reviews" &rarr; copy the link</small>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>Email</label>
            <input type="email" id="reg-email" placeholder="you@business.com" required />
          </div>
          <div class="form-group">
            <label>Password</label>
            <input type="password" id="reg-password" placeholder="8+ characters" required />
          </div>
        </div>
        <div class="form-group">
          <label>Preferred Area Code <span style="font-weight:400;color:var(--text-muted)">(optional)</span></label>
          <input type="text" id="reg-area-code" placeholder="e.g. 212" maxlength="3" />
          <small>We'll assign a local phone number in this area code if available</small>
        </div>
        <button type="submit" class="btn btn-primary btn-lg" style="width:100%" id="register-btn">
          Create My Account &rarr;
        </button>
        <p style="text-align:center;margin-top:16px;font-size:13px;color:var(--text-muted)">
          Already have an account? <a href="/login">Log in</a>
        </p>
      </form>
    </div>
  </section>

  <footer class="footer">
    <p>&copy; 2026 Review Autopilot. All rights reserved.</p>
  </footer>

  <div id="toast" class="toast hidden"></div>

  <script>
    function toast(msg, type = 'success') {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.className = 'toast ' + type;
      setTimeout(function() { el.className = 'toast hidden'; }, 4000);
    }

    document.getElementById('register-form').addEventListener('submit', async function(e) {
      e.preventDefault();
      const btn = document.getElementById('register-btn');
      btn.disabled = true;
      btn.textContent = 'Setting up your account...';

      const data = {
        business_name: document.getElementById('reg-business').value.trim(),
        google_review_link: document.getElementById('reg-review-link').value.trim(),
        email: document.getElementById('reg-email').value.trim(),
        password: document.getElementById('reg-password').value,
        area_code: document.getElementById('reg-area-code').value.trim(),
      };

      try {
        const res = await fetch('/api/auth/register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
        });
        const result = await res.json();
        if (!res.ok) throw new Error(result.detail || 'Registration failed');

        localStorage.setItem('ra_token', result.token);
        localStorage.setItem('ra_business', result.business_name);
        btn.textContent = 'Account created! Redirecting...';
        toast('Account created! Taking you to your dashboard.');
        setTimeout(function() { window.location.href = '/dashboard'; }, 1200);
      } catch (err) {
        toast(err.message, 'error');
        btn.disabled = false;
        btn.textContent = 'Create My Account \u2192';
      }
    });
  </script>
</body>
</html>
''')

print('Part 2 done! Now run: python update_part3.py')
