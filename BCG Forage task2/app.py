"""
Flask Web Interface — GFC Financial Chatbot v2.0
=================================================
Run  : python app.py
Visit: http://localhost:5000
"""

from flask import Flask, request, jsonify, render_template_string
from chatbot import financial_chatbot

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>GFC Financial Chatbot | BCG Analytics</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; }

    header {
      background: linear-gradient(135deg, #1e3a5f, #0ea5e9);
      padding: 16px 28px; display: flex; align-items: center; gap: 14px;
      box-shadow: 0 2px 12px rgba(0,0,0,.4);
    }
    header h1 { font-size: 1.25rem; font-weight: 700; }
    header p  { font-size: 0.76rem; color: #bae6fd; margin-top: 2px; }

    .stats-bar {
      display: flex; gap: 10px; flex-wrap: wrap;
      padding: 10px 28px; background: #1e293b;
      border-bottom: 1px solid #334155;
    }
    .stat-card {
      background: #0f172a; border: 1px solid #334155;
      border-radius: 8px; padding: 7px 14px; flex: 1; min-width: 120px;
    }
    .stat-card .lbl { font-size: 0.65rem; color: #94a3b8; text-transform: uppercase; letter-spacing:.4px; }
    .stat-card .val { font-size: 1rem; font-weight: 700; color: #38bdf8; }
    .stat-card .co  { font-size: 0.68rem; color: #64748b; }

    .chat-wrap {
      max-width: 900px; margin: 20px auto; padding: 0 14px;
      display: flex; flex-direction: column; height: calc(100vh - 210px);
    }

    #chat-box {
      flex: 1; overflow-y: auto; background: #1e293b;
      border: 1px solid #334155; border-radius: 12px;
      padding: 18px; display: flex; flex-direction: column; gap: 12px;
    }

    .msg { display: flex; gap: 9px; align-items: flex-start; }
    .msg.user { flex-direction: row-reverse; }
    .avatar {
      width: 34px; height: 34px; border-radius: 50%;
      display: flex; align-items: center; justify-content: center;
      font-size: 1rem; flex-shrink: 0;
    }
    .user .avatar { background: #0ea5e9; }
    .bot  .avatar { background: #1e3a5f; border: 1px solid #0ea5e9; }
    .bubble {
      max-width: 78%; padding: 10px 15px; border-radius: 12px;
      line-height: 1.55; font-size: 0.85rem; white-space: pre-wrap;
    }
    .user .bubble { background: #0ea5e9; color: #fff; border-bottom-right-radius: 3px; }
    .bot  .bubble { background: #0f172a; border: 1px solid #334155;
                    border-bottom-left-radius: 3px; font-family: monospace; }

    .chips { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 9px; }
    .chip {
      padding: 4px 11px; border-radius: 18px; border: 1px solid #334155;
      background: #1e293b; color: #94a3b8; font-size: 0.73rem;
      cursor: pointer; transition: all .18s;
    }
    .chip:hover { border-color: #0ea5e9; color: #0ea5e9; }

    .input-row { display: flex; gap: 9px; margin-top: 11px; }
    #user-input {
      flex: 1; padding: 11px 15px; border-radius: 9px;
      border: 1px solid #334155; background: #1e293b; color: #e2e8f0;
      font-size: 0.88rem; outline: none;
    }
    #user-input:focus { border-color: #0ea5e9; }
    #send-btn {
      padding: 11px 20px; border-radius: 9px; border: none;
      background: #0ea5e9; color: #fff; font-weight: 700;
      cursor: pointer; font-size: 0.88rem; transition: background .2s;
    }
    #send-btn:hover { background: #0284c7; }
  </style>
</head>
<body>
<header>
  <div style="font-size:1.8rem">🏦</div>
  <div>
    <h1>GFC Financial Chatbot</h1>
    <p>BCG GenAI Consulting · Microsoft · Tesla · Apple · FY2023–FY2025</p>
  </div>
</header>

<div class="stats-bar">
  <div class="stat-card"><div class="lbl">MSFT Revenue</div><div class="val">$281.7B</div><div class="co">FY2025 · +14.9% YoY</div></div>
  <div class="stat-card"><div class="lbl">MSFT Net Income</div><div class="val">$101.8B</div><div class="co">Margin 36.15%</div></div>
  <div class="stat-card"><div class="lbl">AAPL Revenue</div><div class="val">$416.2B</div><div class="co">FY2025 · +6.4% YoY</div></div>
  <div class="stat-card"><div class="lbl">AAPL Net Income</div><div class="val">$112.0B</div><div class="co">Margin 26.92%</div></div>
  <div class="stat-card"><div class="lbl">TSLA Revenue</div><div class="val">$94.8B</div><div class="co">FY2025 · -2.9% YoY</div></div>
  <div class="stat-card"><div class="lbl">TSLA Net Income</div><div class="val">$3.9B</div><div class="co">Margin 4.07% ⚠️</div></div>
</div>

<div class="chat-wrap">
  <div id="chat-box">
    <div class="msg bot">
      <div class="avatar">🤖</div>
      <div class="bubble">Welcome to the GFC Financial Chatbot! 👋

I analyse 10-K financial data for Microsoft (MSFT), Tesla (TSLA), and Apple (AAPL) across FY2023–FY2025.

Try asking:
  • "What is Microsoft revenue?"
  • "Net income trend for Tesla"
  • "Compare all metrics for 2025"
  • "Debt to equity ratio for Apple"
  • "FY2025 snapshot"

Type 'help' for the full query list.</div>
    </div>
  </div>

  <div class="chips">
    <span class="chip" onclick="sendChip(this)">Microsoft revenue 2025</span>
    <span class="chip" onclick="sendChip(this)">Tesla net income trend</span>
    <span class="chip" onclick="sendChip(this)">Apple profit margin trend</span>
    <span class="chip" onclick="sendChip(this)">Compare all metrics 2025</span>
    <span class="chip" onclick="sendChip(this)">FY2025 snapshot</span>
    <span class="chip" onclick="sendChip(this)">Debt to equity all companies</span>
    <span class="chip" onclick="sendChip(this)">Apple operating cash flow</span>
    <span class="chip" onclick="sendChip(this)">Full summary for Tesla</span>
    <span class="chip" onclick="sendChip(this)">Analyst notes on Apple</span>
    <span class="chip" onclick="sendChip(this)">help</span>
  </div>

  <div class="input-row">
    <input id="user-input" type="text" placeholder="Ask a financial question about Microsoft, Tesla, or Apple…" autocomplete="off"/>
    <button id="send-btn" onclick="sendMessage()">Send ➤</button>
  </div>
</div>

<script>
  const chatBox = document.getElementById('chat-box');
  const inp     = document.getElementById('user-input');
  inp.addEventListener('keydown', e => { if (e.key === 'Enter') sendMessage(); });

  function appendMsg(text, role) {
    const d = document.createElement('div');
    d.className = `msg ${role}`;
    d.innerHTML = `<div class="avatar">${role==='user'?'👤':'🤖'}</div><div class="bubble">${esc(text)}</div>`;
    chatBox.appendChild(d);
    chatBox.scrollTop = chatBox.scrollHeight;
  }
  function esc(t) { return t.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;'); }
  function sendChip(el) { inp.value = el.textContent; sendMessage(); }

  async function sendMessage() {
    const text = inp.value.trim();
    if (!text) return;
    appendMsg(text, 'user');
    inp.value = '';
    const res  = await fetch('/chat', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({query: text}) });
    const data = await res.json();
    appendMsg(data.response, 'bot');
  }
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route("/chat", methods=["POST"])
def chat():
    query = request.get_json(force=True).get("query", "").strip()
    return jsonify({"response": financial_chatbot(query), "query": query})

@app.route("/health")
def health():
    return jsonify({"status": "ok", "companies": ["Microsoft", "Tesla", "Apple"], "years": ["2023","2024","2025"]})

if __name__ == "__main__":
    print("🏦  GFC Financial Chatbot Web App")
    print("   Visit: http://localhost:5000")
    app.run(debug=True, port=5000)
