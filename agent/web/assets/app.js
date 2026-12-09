/* Munshi cockpit. Plain words for a service advisor; technical details only in "System health".
   Data: GET /api/tickets (real tickets: seed = our recorded dev run, live = processed on this server).
   Advisor actions (done / undo) are kept in this browser (localStorage). */
(() => {
  "use strict";

  // ------------------------------------------------------------------ text (static, no AI)
  const T = {
    en: {
      tabQueue: "Customer messages", tabHealth: "System health", dealer: "Sharma Motors Service, Bengaluru",
      queueTitle: "What needs you", loading: "Loading the Munshi desk…", banner: "Sample data from test runs, Sharma Motors (demo)", undo: "Undo",
      gRed: "Call now", gAmber: "Needs your decision", gBlue: "To do", gGreen: "Done by Munshi",
      handled: n => `Handled by you (${n})`, pick: "Pick a message on the left.",
      i: { service_booking: "Wants service", reschedule: "Wants to move booking", cancel: "Wants to cancel",
        pickup_drop: "Wants pickup / drop", complaint: "Complaint", insurance_renewal: "Insurance renewal",
        payment_query: "Question about the bill", status_query: "Asking if the car is ready", other: "Other message" },
      win: { morning: "morning", afternoon: "afternoon", evening: "evening" },
      booked: "Booked", waiting: "Waiting for customer to pick a time",
      badge: { angry: "Angry customer, call now", legal_threat: "Legal threat, call now", safety_risk: "Safety risk, call now",
        new_car: "Possible car buyer", exchange: "Wants exchange value", accessories: "Wants accessories",
        extended_warranty: "Wants extended warranty", injection: "Suspicious message, ignored",
        decide: "Needs your decision", urgent: "Urgent", newcust: "New customer", live: "Live", seed: "Practice run, 9 Dec" },
      st: { red: "Call this customer now", amber: "Needs your decision", blue: "Reply or pass on", green: "Handled by Munshi" },
      act: { call: "Call customer", confirm: "Confirm new time", sales: "Pass to sales", done: "Mark done" },
      actDone: { call: "Called. Moved to handled.", confirm: "Time confirmed. Moved to handled.", sales: "Passed to sales. Moved to handled.", done: "Marked done." },
      doneNote: "You handled this.", reopen: "Put back in queue",
      whyTitle: "Why?",
      why: {
        esc: (r, q) => q ? `Customer wrote “${q}”, so this needs a ${({ angry: "calm call", legal_threat: "manager's call", safety_risk: "safety call" })[r]} now.`
                         : `Munshi read this as ${({ angry: "an angry customer", legal_threat: "a legal threat", safety_risk: "a safety risk" })[r]}.`,
        inj: q => q ? `This message tries to give orders to the computer (“${q}”). Munshi ignored it.` : "This message tries to give orders to the computer. Munshi ignored it.",
        lead: q => `Customer asked: “${q}”. Sales may want to call.`,
        booked: s => `Customer asked for ${s}. It was free, so Munshi booked it.`,
        full: s => `Customer asked for ${s}, but that time is full or closed. Ask them to pick another time.`,
        unclear: "Customer wants a time but has not said exactly when. Ask them.",
        decide: "Munshi was not sure about this one (for example which car, or which time). Please check.",
        deadline: q => `Customer needs it by: “${q}”.`,
        nothing: "Nothing unusual. Munshi has logged it.",
        newcust: "This number is not in our customer list yet.",
      },
      facts: { customer: "Customer", phone: "Phone", car: "Car", reg: "Number plate", slot: "Time asked", ticket: "Ticket no.", got: "Received" },
      unknownName: "Unknown customer", today: "today",
      hint: "Shortcuts: J / K next / previous, E do the main step, U undo.",
      cards: { tickets: "Tickets", calls: "AI calls per ticket", tokens: "AI tokens per ticket", p50: "Typical time per ticket",
        p95: "Slowest 5%", rules: "Answered without AI", today: "AI calls today (live)" },
      chainTitle: ["AI model", "Status", "Answered"], ok: "OK", exhausted: "Out of daily quota",
      tryTitle: "Try a live message", tryGo: "Process it", trying: "Working… (5–30 s)",
      trySub: "Send a sample conversation through Munshi right now (real AI call, real booking system). It appears in the queue as \"Live\".",
      healthTitle: "System health", healthSub: "For the owner or IT person. Advisors can ignore this tab.",
    },
    hi: {
      tabQueue: "ग्राहक संदेश", tabHealth: "सिस्टम की स्थिति", dealer: "शर्मा मोटर्स सर्विस, बेंगलुरु",
      queueTitle: "आपके लिए काम", loading: "मुंशी डेस्क लोड हो रहा है…", banner: "टेस्ट रन का नमूना डेटा, शर्मा मोटर्स (डेमो)", undo: "वापस लें",
      gRed: "अभी कॉल करें", gAmber: "आपका फ़ैसला चाहिए", gBlue: "करना है", gGreen: "मुंशी ने संभाल लिया",
      handled: n => `आपने संभाला (${n})`, pick: "बाईं ओर से कोई संदेश चुनें।",
      i: { service_booking: "सर्विस चाहिए", reschedule: "बुकिंग बदलनी है", cancel: "बुकिंग रद्द करनी है",
        pickup_drop: "पिकअप / ड्रॉप चाहिए", complaint: "शिकायत", insurance_renewal: "बीमा नवीनीकरण",
        payment_query: "बिल के बारे में सवाल", status_query: "गाड़ी तैयार है या नहीं", other: "अन्य संदेश" },
      win: { morning: "सुबह", afternoon: "दोपहर", evening: "शाम" },
      booked: "बुक हो गया", waiting: "ग्राहक के समय चुनने का इंतज़ार",
      badge: { angry: "नाराज़ ग्राहक, अभी कॉल करें", legal_threat: "कानूनी धमकी, अभी कॉल करें", safety_risk: "सुरक्षा खतरा, अभी कॉल करें",
        new_car: "नई गाड़ी खरीद सकते हैं", exchange: "एक्सचेंज की कीमत चाहिए", accessories: "एक्सेसरी चाहिए",
        extended_warranty: "एक्सटेंडेड वारंटी चाहिए", injection: "संदिग्ध संदेश, अनदेखा किया",
        decide: "आपका फ़ैसला चाहिए", urgent: "ज़रूरी", newcust: "नया ग्राहक", live: "लाइव", seed: "अभ्यास रन, 9 दिसंबर" },
      st: { red: "इस ग्राहक को अभी कॉल करें", amber: "आपका फ़ैसला चाहिए", blue: "जवाब दें या आगे भेजें", green: "मुंशी ने संभाल लिया" },
      act: { call: "ग्राहक को कॉल करें", confirm: "नया समय पक्का करें", sales: "सेल्स को भेजें", done: "पूरा हुआ" },
      actDone: { call: "कॉल हो गई। संभाले गए में भेजा।", confirm: "समय पक्का। संभाले गए में भेजा।", sales: "सेल्स को भेजा। संभाले गए में भेजा।", done: "पूरा किया।" },
      doneNote: "यह आपने संभाल लिया।", reopen: "फिर से सूची में डालें",
      whyTitle: "क्यों?",
      why: {
        esc: (r, q) => q ? `ग्राहक ने लिखा “${q}”, इसलिए अभी ${({ angry: "शांति से बात", legal_threat: "मैनेजर की कॉल", safety_risk: "सुरक्षा के लिए कॉल" })[r]} ज़रूरी है।`
                         : `मुंशी के अनुसार यह ${({ angry: "नाराज़ ग्राहक", legal_threat: "कानूनी धमकी", safety_risk: "सुरक्षा का खतरा" })[r]} है।`,
        inj: q => q ? `यह संदेश कंप्यूटर को आदेश देने की कोशिश करता है (“${q}”)। मुंशी ने इसे अनदेखा किया।` : "यह संदेश कंप्यूटर को आदेश देने की कोशिश करता है। मुंशी ने इसे अनदेखा किया।",
        lead: q => `ग्राहक ने पूछा: “${q}”। सेल्स टीम कॉल कर सकती है।`,
        booked: s => `ग्राहक ने ${s} माँगा। वह खाली था, इसलिए मुंशी ने बुक कर दिया।`,
        full: s => `ग्राहक ने ${s} माँगा, पर वह समय भरा है या बंद है। उनसे दूसरा समय पूछें।`,
        unclear: "ग्राहक को समय चाहिए पर सही समय नहीं बताया। उनसे पूछें।",
        decide: "मुंशी को इस पर पक्का भरोसा नहीं है (जैसे कौन सी गाड़ी या कौन सा समय)। कृपया जाँच लें।",
        deadline: q => `ग्राहक को इस तक चाहिए: “${q}”।`,
        nothing: "कुछ खास नहीं। मुंशी ने दर्ज कर लिया है।",
        newcust: "यह नंबर अभी हमारी ग्राहक सूची में नहीं है।",
      },
      facts: { customer: "ग्राहक", phone: "फ़ोन", car: "गाड़ी", reg: "नंबर प्लेट", slot: "माँगा गया समय", ticket: "टिकट नं.", got: "मिला" },
      unknownName: "अज्ञात ग्राहक", today: "आज",
      hint: "शॉर्टकट: J / K अगला / पिछला, E मुख्य काम, U वापस लें।",
      cards: { tickets: "टिकट", calls: "प्रति टिकट AI कॉल", tokens: "प्रति टिकट AI टोकन", p50: "आम तौर पर समय",
        p95: "सबसे धीमे 5%", rules: "बिना AI के जवाब", today: "आज AI कॉल (लाइव)" },
      chainTitle: ["AI मॉडल", "स्थिति", "जवाब दिए"], ok: "ठीक", exhausted: "आज का कोटा खत्म",
      tryTitle: "लाइव संदेश आज़माएँ", tryGo: "चलाएँ", trying: "काम चल रहा है… (5–30 सेकंड)",
      trySub: "एक नमूना बातचीत अभी मुंशी से चलाएँ (असली AI कॉल, असली बुकिंग सिस्टम)। यह सूची में \"लाइव\" के रूप में दिखेगी।",
      healthTitle: "सिस्टम की स्थिति", healthSub: "मालिक या IT के लिए। एडवाइज़र इसे छोड़ सकते हैं।",
    },
  };
  let lang = localStorage.getItem("munshi.lang") === "hi" ? "hi" : "en";
  const t = () => T[lang];

  // ------------------------------------------------------------------ state
  let rows = [], order = [], selected = null, statusInfo = null;
  const acts = JSON.parse(localStorage.getItem("munshi.actions") || "{}");
  const keyOf = r => `${r.source}:${r.thread_id}:${Math.round(r.created_at)}`;
  const saveActs = () => localStorage.setItem("munshi.actions", JSON.stringify(acts));
  const $ = s => document.querySelector(s);
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

  // ------------------------------------------------------------------ plain-language model of a ticket
  function view(r) {
    const k = r.ticket, tr = r.trace || {}, ev = tr.evidence || {};
    const msgs = (r.thread && r.thread.messages) || [];
    const phone = (msgs.find(m => m.sender !== "dealer" && m.phone) || msgs[0] || {}).phone || "";
    let color, action;
    const decide = k.needs_human, waiting = k.booking.status === "awaiting_customer";
    if (k.escalation.escalate) { color = "red"; action = "call"; }
    else if (decide) { color = "amber"; action = "call"; }
    else if (waiting) { color = "amber"; action = "confirm"; }
    else if (k.sales_lead.is_lead) { color = "blue"; action = "sales"; }
    else if (k.booking.status === "booked" || ["cancel", "other"].includes(k.intent)) { color = "green"; action = "done"; }
    else { color = "blue"; action = k.urgency === "high" ? "call" : "done"; }
    const slot = k.requested_slot ? fmtSlot(k.requested_slot) : "";
    const parts = [t().i[k.intent] || k.intent];
    if (k.vehicle.model) parts.push(k.vehicle.model);
    if (slot) parts.push(slot);
    if (k.booking.status === "booked") parts.push(t().booked);
    else if (waiting) parts.push(t().waiting);
    const badges = [];
    if (k.escalation.escalate) badges.push(["red", t().badge[k.escalation.reason]]);
    if (decide) badges.push(["amber", t().badge.decide]);
    if (k.urgency === "high" && !k.escalation.escalate) badges.push(["red", t().badge.urgent]);
    if (k.sales_lead.is_lead) badges.push(["blue", t().badge[k.sales_lead.interest]]);
    if (k.injection_detected) badges.push(["grey", t().badge.injection]);
    if (!k.customer_id) badges.push(["grey", t().badge.newcust]);
    const why = [], W = t().why;
    if (ev.escalation) why.push(W.esc(ev.escalation.reason, ev.escalation.quote));
    else if (k.escalation.escalate) why.push(W.esc(k.escalation.reason, null));
    if (k.injection_detected) why.push(W.inj(ev.injection && ev.injection.quote));
    if (k.sales_lead.is_lead) (k.sales_lead.evidence.length ? k.sales_lead.evidence : [""]).slice(0, 2).forEach(q => why.push(q ? W.lead(q) : t().badge[k.sales_lead.interest]));
    if (k.booking.status === "booked") why.push(W.booked(slot));
    else if (waiting && slot) why.push(W.full(slot));
    else if (waiting) why.push(W.unclear);
    if (ev.deadline && ev.deadline.quote) why.push(W.deadline(ev.deadline.quote));
    if (decide) why.push(W.decide);
    if (!k.customer_id && k.intent !== "other") why.push(W.newcust);
    if (!why.length) why.push(W.nothing);
    const quotes = [ev.escalation && ev.escalation.quote, ev.injection && ev.injection.quote, ev.slot && ev.slot.quote,
      ev.deadline && ev.deadline.quote, ...(k.sales_lead.evidence || [])].filter(Boolean);
    const rank = { red: 0, amber: 1, blue: 2, green: 3 }[color] * 10 + (k.urgency === "high" ? 0 : k.urgency === "medium" ? 1 : 2);
    return { r, k, tr, color, action, line: parts.join(" · "), badges, why, quotes, phone, slot, rank,
      name: tr.customer_name || (k.customer_id ? k.customer_id : t().unknownName), done: acts[keyOf(r)] };
  }

  function fmtSlot(s) {
    const d = new Date(s.date + "T00:00:00");
    const loc = lang === "hi" ? "hi-IN" : "en-GB";
    const day = d.toLocaleDateString(loc, { weekday: "short", day: "numeric", month: "short" });
    return `${day}, ${t().win[s.window] || s.window}`;
  }
  // The conversation's own time (the thread's "now"), in India time; the run time only if a thread has none.
  const whenOf = r => (r.thread && r.thread.now) ? new Date(r.thread.now).getTime() : r.created_at * 1000;
  const fmtWhen = ms => new Date(ms).toLocaleString(lang === "hi" ? "hi-IN" : "en-GB", { timeZone: "Asia/Kolkata", weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  const ICON = { red: "!", amber: "?", blue: "→", green: "✓" };

  // ------------------------------------------------------------------ render
  function render() {
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(el => { const v = t()[el.dataset.i18n]; if (typeof v === "string") el.textContent = v; });
    $("#lang-en").setAttribute("aria-pressed", lang === "en"); $("#lang-hi").setAttribute("aria-pressed", lang === "hi");
    const views = rows.map(view);
    const open = views.filter(v => !v.done).sort((a, b) => a.rank - b.rank || whenOf(b.r) - whenOf(a.r));
    const handled = views.filter(v => v.done).sort((a, b) => b.done.at - a.done.at);
    order = open.concat(handled);
    $("#qcount").textContent = `${open.filter(v => v.color !== "green").length} / ${views.length}`;
    let html = "";
    for (const c of ["red", "amber", "blue", "green"]) {
      const g = open.filter(v => v.color === c);
      if (!g.length) continue;
      html += `<div class="ghead c-${c}"><span class="ico c-${c}" aria-hidden="true">${ICON[c]}</span>${esc(t()["g" + c[0].toUpperCase() + c.slice(1)])} (${g.length})</div><ul class="group">${g.map(itemHtml).join("")}</ul>`;
    }
    if (handled.length) html += `<details class="handled"><summary>${esc(t().handled(handled.length))}</summary><ul class="group">${handled.map(itemHtml).join("")}</ul></details>`;
    $("#groups").innerHTML = html || `<p class="empty" style="padding:16px">${esc(t().loading)}</p>`;
    document.querySelectorAll(".item").forEach(el => el.addEventListener("click", () => select(el.dataset.key)));
    if (!selected && open.length) selected = keyOf(open[0].r);
    renderDetail();
  }

  function itemHtml(v) {
    const key = keyOf(v.r);
    return `<li class="item c-${v.color}" data-key="${esc(key)}" aria-selected="${key === selected}" tabindex="0">
      <span class="ico" aria-hidden="true">${v.done ? "✓" : ICON[v.color]}</span>
      <div><div class="name">${esc(v.name)}</div><div class="line">${esc(v.line)}</div>
      <div class="when">${esc(fmtWhen(whenOf(v.r)))} · ${esc(v.r.source === "live" ? t().badge.live : t().badge.seed)}</div></div></li>`;
  }

  function highlight(text, quotes) {
    let out = esc(text);
    for (const q of quotes) {
      const qq = esc(q).trim();
      if (qq.length < 3) continue;
      const i = out.toLowerCase().indexOf(qq.toLowerCase());
      if (i >= 0) out = out.slice(0, i) + "<mark>" + out.slice(i, i + qq.length) + "</mark>" + out.slice(i + qq.length);
    }
    return out;
  }

  function renderDetail() {
    const v = order.find(x => keyOf(x.r) === selected);
    if (!v) { $("#chat").innerHTML = `<p class="empty">${esc(t().pick)}</p>`; $("#side").innerHTML = ""; return; }
    document.querySelectorAll(".item").forEach(el => el.setAttribute("aria-selected", el.dataset.key === selected));
    const msgs = (v.r.thread && v.r.thread.messages) || [];
    $("#chat").innerHTML = `<h1>${esc(v.name)}</h1><p class="sub">${esc(v.line)}</p><div class="msgs">${msgs.map(m => {
      const who = m.sender === "dealer" ? "Sharma Motors" : esc(v.name);
      const kind = m.type === "voice_note_transcript" ? " · 🎤" : m.type === "forwarded" ? " · ↪" : "";
      return `<div class="msg ${m.sender === "dealer" ? "deal" : "cust"}${m.type === "forwarded" ? " fwd" : ""}"><span class="meta">${who}${kind} · ${esc(m.channel)} · ${esc(new Date(m.ts).toLocaleString(lang === "hi" ? "hi-IN" : "en-GB", { timeZone: "Asia/Kolkata", weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }))}</span>${highlight(m.text, v.quotes)}</div>`;
    }).join("")}</div>`;
    const k = v.k, F = t().facts;
    const facts = [[F.customer, v.name], [F.phone, v.phone], [F.car, k.vehicle.model], [F.reg, k.vehicle.reg_number],
      [F.slot, v.slot], [F.ticket, k.booking.ticket_id], [F.got, fmtWhen(whenOf(v.r))]].filter(x => x[1]);
    const btn = v.done
      ? `<div class="done-note">✓ ${esc(t().doneNote)}</div><p style="text-align:center"><button class="tab" id="reopen" style="color:var(--blue);border-color:var(--line)">${esc(t().reopen)}</button></p>`
      : `<button class="primary c-${v.color}" id="primary">${esc(t().act[v.action])}</button>`;
    $("#side").innerHTML = `<div class="status c-${v.color}"><span class="ico c-${v.color}" aria-hidden="true">${ICON[v.color]}</span>${esc(t().st[v.color])}</div>
      <div class="summary">${esc(v.line)}</div>
      <div class="badges">${v.badges.map(([c, s]) => `<span class="badge ${c}">${esc(s)}</span>`).join("")}</div>
      <div class="why"><h3>${esc(t().whyTitle)}</h3><ul>${v.why.map(w => `<li>${esc(w)}</li>`).join("")}</ul></div>
      ${btn}
      <table class="facts">${facts.map(([a, b]) => `<tr><th>${esc(a)}</th><td>${esc(b)}</td></tr>`).join("")}</table>
      <p class="hint">${esc(t().hint)}</p>`;
    const p = $("#primary"); if (p) p.addEventListener("click", () => doPrimary(v));
    const ro = $("#reopen"); if (ro) ro.addEventListener("click", () => { delete acts[keyOf(v.r)]; saveActs(); render(); });
  }

  function select(key) { selected = key; renderDetail(); const el = document.querySelector(`.item[data-key="${CSS.escape(key)}"]`); if (el) el.scrollIntoView({ block: "nearest" }); }

  // ------------------------------------------------------------------ actions + undo
  let lastAct = null, toastTimer = null;
  function doPrimary(v) {
    const key = keyOf(v.r);
    if (v.action === "call" && v.phone) window.location.href = "tel:" + v.phone;
    const idx = order.findIndex(x => keyOf(x.r) === key);
    acts[key] = { action: v.action, at: Date.now() }; saveActs();
    lastAct = { key, prevSelected: key };
    const next = order.slice(idx + 1).find(x => !x.done) || order.find(x => !x.done && keyOf(x.r) !== key);
    selected = next ? keyOf(next.r) : key;
    render();
    toast(t().actDone[v.action]);
  }
  function undo() {
    if (!lastAct) return;
    delete acts[lastAct.key]; saveActs(); selected = lastAct.prevSelected; lastAct = null;
    $("#toast").hidden = true; render();
  }
  function toast(msg) {
    $("#toast-text").textContent = msg; $("#toast").hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { $("#toast").hidden = true; }, 8000);
  }
  $("#toast-undo").addEventListener("click", undo);

  document.addEventListener("keydown", e => {
    if (e.target.matches("input, select, textarea") || e.ctrlKey || e.metaKey || e.altKey) return;
    if ($("#view-queue").hidden) return;
    const i = order.findIndex(x => keyOf(x.r) === selected);
    if (e.key === "j" || e.key === "J") { const n = order[Math.min(order.length - 1, i + 1)]; if (n) select(keyOf(n.r)); }
    else if (e.key === "k" || e.key === "K") { const n = order[Math.max(0, i - 1)]; if (n) select(keyOf(n.r)); }
    else if (e.key === "e" || e.key === "E") { const p = $("#primary"); if (p) p.click(); }
    else if (e.key === "u" || e.key === "U") undo();
    else if (e.key === "Enter" && e.target.classList.contains("item")) select(e.target.dataset.key);
  });

  // ------------------------------------------------------------------ tabs, language
  function showTab(which) {
    $("#tab-queue").setAttribute("aria-selected", which === "queue"); $("#tab-health").setAttribute("aria-selected", which === "health");
    $("#view-queue").hidden = which !== "queue"; $("#view-health").hidden = which !== "health";
    if (which === "health") renderHealth();
  }
  $("#tab-queue").addEventListener("click", () => showTab("queue"));
  $("#tab-health").addEventListener("click", () => showTab("health"));
  const setLang = l => { lang = l; localStorage.setItem("munshi.lang", l); render(); if (!$("#view-health").hidden) renderHealth(); };
  $("#lang-en").addEventListener("click", () => setLang("en"));
  $("#lang-hi").addEventListener("click", () => setLang("hi"));

  // ------------------------------------------------------------------ system health (technical numbers live here only)
  const pct = (a, p) => { if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return s[Math.max(0, Math.ceil(p / 100 * s.length) - 1)]; };
  function renderHealth() {
    const C = t().cards, n = rows.length || 1;
    const calls = rows.map(r => r.ticket.usage.llm_calls), toks = rows.map(r => r.ticket.usage.prompt_tokens + r.ticket.usage.completion_tokens);
    const lat = rows.map(r => r.trace && r.trace.latency_ms).filter(x => typeof x === "number");
    const rulesOnly = rows.filter(r => r.trace && (r.trace.llm_fallback === "rules_only")).length;
    const mix = {};
    rows.forEach(r => { const m = (r.trace && r.trace.llm_model) || "rules only"; mix[m] = (mix[m] || 0) + 1; });
    const cards = [[C.tickets, rows.length], [C.calls, (calls.reduce((a, b) => a + b, 0) / n).toFixed(2)],
      [C.tokens, Math.round(toks.reduce((a, b) => a + b, 0) / n)], [C.p50, lat.length ? (pct(lat, 50) / 1000).toFixed(1) + " s" : "–"],
      [C.p95, lat.length ? (pct(lat, 95) / 1000).toFixed(1) + " s" : "–"], [C.rules, rulesOnly]];
    if (statusInfo && statusInfo.llm_daily_cap) cards.push([C.today, `${statusInfo.llm_calls_today} / ${statusInfo.llm_daily_cap}`]);
    $("#hcards").innerHTML = cards.map(([k, v]) => `<div class="card"><div class="k">${esc(k)}</div><div class="v">${esc(v)}</div></div>`).join("");
    const chain = (statusInfo && statusInfo.llm_chain) || {};
    const names = Array.from(new Set(Object.keys(chain).concat(Object.keys(mix))));
    const H = t().chainTitle;
    $("#hchain").innerHTML = `<tr><th>${esc(H[0])}</th><th>${esc(H[1])}</th><th>${esc(H[2])}</th></tr>` + names.map(m =>
      `<tr><td>${esc(m)}</td><td>${esc(chain[m] ? (chain[m] === "ok" ? t().ok : t().exhausted) : "–")}</td><td>${mix[m] || 0}</td></tr>`).join("");
    const pick = $("#try-pick");
    if (!pick.options.length) {
      rows.filter(r => r.source === "seed" && r.thread).slice().sort((a, b) => a.thread_id.localeCompare(b.thread_id)).forEach(r => {
        const o = document.createElement("option"); o.value = r.thread_id;
        o.textContent = `${r.thread_id} · ${(T.en.i[r.ticket.intent] || "")} · ${(r.thread.messages[0].text || "").slice(0, 50)}…`;
        pick.appendChild(o);
      });
    }
  }
  $("#try-go").addEventListener("click", async () => {
    const id = $("#try-pick").value, r = rows.find(x => x.thread_id === id && x.thread);
    if (!r) return;
    const out = $("#try-out"); out.hidden = false; out.textContent = t().trying;
    $("#try-go").disabled = true;
    try {
      const res = await fetch("/process", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(r.thread) });
      const body = await res.json();
      out.textContent = res.ok ? JSON.stringify(body, null, 2) : (body.message || JSON.stringify(body));
      if (res.ok) { await load(); }
    } catch (e) { out.textContent = String(e); }
    $("#try-go").disabled = false;
  });

  // ------------------------------------------------------------------ data
  async function load() {
    try {
      const [a, b] = await Promise.all([fetch("/api/tickets?limit=500"), fetch("/api/status")]);
      rows = (await a.json()).tickets || [];
      statusInfo = await b.json();
    } catch (e) { rows = []; }
    render();
    if (!$("#view-health").hidden) renderHealth();
  }
  load();
})();
