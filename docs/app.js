/* קוד צעיר – גרסת GitHub Pages: הכול רץ בדפדפן, ההתקדמות נשמרת במחשב הזה */
(() => {
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
  const MAX_LINES = 3_000_000;
  const LESSONS = window.LESSONS;
  const app = document.getElementById("app");
  const LEVELS = [
    [0, "ביצת קוד", "🥚"], [100, "נחשון קטן", "🐍"], [250, "מתכנת/ת צעיר/ה", "💻"],
    [450, "קוסם/ת לולאות", "🪄"], [700, "אלוף/ת הפונקציות", "🏆"], [1000, "מאסטר פייתון", "🚀"],
  ];

  // ------------------------------------------------------------ שמירה מקומית
  const store = {
    get profiles() { try { return JSON.parse(localStorage.getItem("kod:profiles")) || []; } catch { return []; } },
    set profiles(v) { localStorage.setItem("kod:profiles", JSON.stringify(v)); },
    get currentId() { return localStorage.getItem("kod:current"); },
    set currentId(v) { v ? localStorage.setItem("kod:current", v) : localStorage.removeItem("kod:current"); },
  };
  const me = () => store.profiles.find((p) => p.id === store.currentId) || null;
  function saveMe(update) {
    const all = store.profiles;
    const i = all.findIndex((p) => p.id === store.currentId);
    if (i < 0) return;
    update(all[i]);
    store.profiles = all;
  }
  const xpOf = (p) => LESSONS.reduce((s, l) => s + (p.progress[l.id] ? l.xp : 0), 0);
  const doneOf = (p) => LESSONS.filter((l) => p.progress[l.id]).length;
  function levelFor(xp) {
    let i = 0;
    LEVELS.forEach(([need], k) => { if (xp >= need) i = k; });
    const [need, name, emoji] = LEVELS[i];
    const next = LEVELS[i + 1] ? LEVELS[i + 1][0] : null;
    return { num: i + 1, name, emoji, next, pct: next === null ? 100 : Math.floor(((xp - need) * 100) / (next - need)) };
  }

  // ------------------------------------------------------------ עזרים
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  function md(text) {
    const parts = (text || "").split(/```(?:python)?\n?([\s\S]*?)```/);
    return parts.map((part, i) => {
      if (i % 2) return `<pre class="code-block" dir="ltr">${esc(part.trim())}</pre>`;
      return part.trim().split(/\n\s*\n/).filter((p) => p.trim()).map((para) => {
        let h = esc(para.trim())
          .replace(/`([^`]+)`/g, '<code dir="ltr">$1</code>')
          .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
        const lines = h.split("\n");
        if (lines.every((l) => l.trim().startsWith("- "))) return "<ul>" + lines.map((l) => `<li>${l.trim().slice(2)}</li>`).join("") + "</ul>";
        return `<p>${lines.join("<br>")}</p>`;
      }).join("");
    }).join("");
  }
  function toast(msg, cat = "success") {
    let box = document.querySelector(".toasts");
    if (!box) { box = document.createElement("div"); box.className = "toasts"; document.body.appendChild(box); }
    const t = document.createElement("div");
    t.className = "toast " + cat; t.textContent = msg; box.appendChild(t);
    setTimeout(() => t.classList.add("hide"), 3800);
    setTimeout(() => t.remove(), 4400);
  }
  function confetti(n) {
    const box = document.getElementById("confetti");
    const colors = ["#ff5fa2", "#ffd23f", "#3ec7ff", "#7c5cff", "#36e2a0", "#ff8a3d"];
    for (let i = 0; i < n; i++) {
      const p = document.createElement("i");
      p.style.left = Math.random() * 100 + "vw";
      p.style.background = colors[i % colors.length];
      p.style.animationDelay = Math.random() * 0.4 + "s";
      p.style.animationDuration = 1.8 + Math.random() * 1.6 + "s";
      p.style.setProperty("--dx", Math.random() * 200 - 100 + "px");
      p.style.setProperty("--rot", Math.random() * 720 + "deg");
      box.appendChild(p);
      setTimeout(() => p.remove(), 4000);
    }
  }
  function refreshTopbar() {
    const p = me();
    const bar = document.getElementById("topbar");
    bar.hidden = !p;
    if (!p) return;
    const xp = xpOf(p), lv = levelFor(xp);
    document.getElementById("xp-num").textContent = xp;
    document.getElementById("lvl-emoji").textContent = lv.emoji;
    document.getElementById("me-avatar").textContent = p.name.slice(0, 1);
    document.getElementById("me-name").textContent = p.name;
    const route = location.hash.split("/")[1] || "";
    bar.querySelectorAll("[data-nav]").forEach((a) =>
      a.classList.toggle("active", a.dataset.nav === route || (a.dataset.nav === "map" && route === "lesson")));
    bar.querySelector("details").open = false;
  }

  // ------------------------------------------------------------ מסכים
  function viewProfiles() {
    const profiles = store.profiles;
    app.className = "auth-wrap";
    app.innerHTML = `
      <div class="auth-card pop-in">
        <div class="mascot" aria-hidden="true"><div class="snake">🐍</div><div class="bubble" dir="ltr">print("hi!")</div></div>
        <h1>קוד <span class="grad">צעיר</span></h1>
        <p class="muted">לומדים פייתון, משחקים ובונים דברים מגניבים</p>
        ${profiles.length ? `<h3 style="margin-top:22px">מי משחק עכשיו?</h3><div class="profile-list">${profiles.map((p) => `
          <button class="profile-btn" data-id="${esc(p.id)}"><span class="avatar">${esc(p.name.slice(0, 1))}</span>
            <span class="grow">${esc(p.name)}</span><span class="muted small">${xpOf(p)} XP</span></button>`).join("")}</div>` : ""}
        <form class="stack" id="new-profile">
          <label>${profiles.length ? "או שחקן/ית חדש/ה:" : "איך קוראים לך?"}<input name="name" maxlength="30" required placeholder="השם שלך" autocomplete="off"></label>
          <button class="btn btn-primary btn-big">יאללה, מתחילים 🚀</button>
        </form>
        <p class="muted small">ההתקדמות נשמרת בדפדפן במחשב הזה.</p>
      </div>`;
    app.querySelectorAll(".profile-btn").forEach((b) => b.addEventListener("click", () => { store.currentId = b.dataset.id; location.hash = "#/map"; }));
    app.querySelector("#new-profile").addEventListener("submit", (e) => {
      e.preventDefault();
      const name = e.target.name.value.trim();
      if (!name) return;
      const id = "p" + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
      store.profiles = [...store.profiles, { id, name, progress: {} }];
      store.currentId = id;
      location.hash = "#/map";
    });
  }

  function viewMap() {
    const p = me();
    const xp = xpOf(p), lv = levelFor(xp), done = doneOf(p);
    let prevDone = true;
    const steps = LESSONS.map((l, i) => {
      const isDone = !!p.progress[l.id];
      const unlocked = prevDone;
      const current = unlocked && !isDone;
      prevDone = isDone;
      const node = `<span class="node-emoji">${unlocked ? l.emoji : "🔒"}</span>${isDone ? '<span class="check">✓</span>' : ""}`;
      return `<div class="path-step ${isDone ? "done" : ""} ${current ? "current" : ""} ${unlocked ? "" : "locked"}" style="--i:${i}">
        ${unlocked ? `<a href="#/lesson/${l.id}" class="node">${node}</a>` : `<div class="node">${node}</div>`}
        <div class="step-info"><div class="step-num">שיעור ${i + 1}</div><div class="step-title">${esc(l.title)}</div>
          <div class="step-xp">+${l.xp} XP</div>${current ? `<a class="btn btn-primary btn-sm" href="#/lesson/${l.id}">התחל ▶</a>` : ""}</div>
      </div>`;
    }).join("");
    app.className = "container";
    app.innerHTML = `
      <section class="hero pop-in"><div>
        <h1>היי ${esc(p.name)}! 👋</h1>
        <p class="lead">את/ה ברמה <b>${lv.num}</b> – ${lv.emoji} ${lv.name}</p>
        <div class="level-bar"><div style="width:${lv.pct}%"></div></div>
        <p class="muted small">${lv.next !== null ? `עוד ${lv.next - xp} XP לרמה הבאה` : "הגעת לרמה הכי גבוהה! 🏆"} · ${done} מתוך ${LESSONS.length} שיעורים</p>
      </div><div class="hero-art" aria-hidden="true"><div class="orbit"><span>🐍</span><span>⭐</span><span>💻</span><span>🚀</span></div></div></section>
      <section class="path">${steps}</section>`;
  }

  const ideHtml = (id, code) => `
    <div class="ide" id="${id}">
      <div class="ide-bar"><span class="dots"><i></i><i></i><i></i></span><span class="ide-title" dir="ltr">main.py</span>
        <span class="ide-actions"><button type="button" class="btn btn-ghost btn-sm" data-act="reset">↺ איפוס</button>
        <button type="button" class="btn btn-run" data-act="run" disabled><span class="run-label">⏳ טוען פייתון…</span></button></span></div>
      <div class="ide-body"><div class="gutter" aria-hidden="true"></div>
        <textarea class="code" dir="ltr" spellcheck="false" autocapitalize="off" autocomplete="off">${esc(code)}</textarea></div>
      <div class="ide-out"><div class="out-head"><span>🖥️ פלט</span><span class="muted small">Ctrl+Enter להרצה</span></div><pre class="output" dir="ltr"></pre></div>
    </div>`;

  function viewLesson(id) {
    const p = me();
    const idx = LESSONS.findIndex((l) => l.id === id);
    if (idx < 0) { location.hash = "#/map"; return; }
    const l = LESSONS[idx];
    if (idx > 0 && !p.progress[LESSONS[idx - 1].id]) { toast("קודם צריך לסיים את השיעור הקודם 🔒", "error"); location.hash = "#/map"; return; }
    const saved = p.progress[l.id];
    const nxt = LESSONS[idx + 1];
    app.className = "container wide";
    app.innerHTML = `
      <div class="lesson-head pop-in"><a href="#/map" class="btn btn-ghost btn-sm">→ למפה</a>
        <div class="lesson-progress"><span>שיעור ${idx + 1} / ${LESSONS.length}</span><div class="mini-bar"><div style="width:${Math.floor(((idx + 1) * 100) / LESSONS.length)}%"></div></div></div>
        ${saved ? '<span class="badge badge-done">✓ הושלם</span>' : ""}</div>
      <div class="lesson-grid">
        <article class="card lesson-card slide-in">
          <h1><span class="title-emoji">${l.emoji}</span> ${esc(l.title)}</h1>
          <div class="prose">${md(l.content)}</div>
          ${l.example ? `<h3>🔬 נסו את הדוגמה</h3>${ideHtml("ex", l.example)}` : ""}
        </article>
        <aside class="challenge-col slide-in" style="animation-delay:.1s">
          <div class="card challenge"><div class="challenge-tag">🏅 אתגר · +${l.xp} XP</div>
            <div class="prose">${md(l.challenge)}</div>
            ${l.expected ? `<details class="expected"><summary>מה צריך לצאת בפלט?</summary><pre dir="ltr">${esc(l.expected)}</pre></details>` : ""}
            ${l.hint ? `<details class="hint"><summary>💡 רמז</summary><pre dir="ltr">${esc(l.hint)}</pre></details>` : ""}
          </div>
          ${ideHtml("ch", saved ? saved.code : l.starter)}
          <div class="result" id="result" hidden></div>
          <a id="next-btn" class="btn btn-primary btn-big ${saved ? "" : "hidden"}" href="${nxt ? `#/lesson/${nxt.id}` : "#/map"}">
            ${nxt ? `לשיעור הבא: ${nxt.emoji} ${esc(nxt.title)} ←` : "🏁 סיימת את כל השיעורים! למפה"}</a>
        </aside>
      </div>`;
    setupIde(document.getElementById("ex"), { initial: l.example, key: null });
    setupIde(document.getElementById("ch"), {
      initial: l.starter, key: `kod:draft:${p.id}:${l.id}`, expected: l.expected,
      onSolve(code) {
        const before = xpOf(me());
        const first = !me().progress[l.id];
        saveMe((x) => { x.progress[l.id] = { code, at: new Date().toISOString() }; });
        const after = xpOf(me());
        const lvB = levelFor(before), lvA = levelFor(after);
        let msg = first ? `כל הכבוד! 🎉 קיבלת +${after - before} XP` : "מצוין! פתרת שוב ✨";
        if (lvA.num > lvB.num) msg += ` · עלית לרמה ${lvA.num}: ${lvA.emoji} ${lvA.name}!`;
        showResult(true, msg);
        document.getElementById("next-btn").classList.remove("hidden");
        refreshTopbar();
        confetti(lvA.num > lvB.num ? 160 : 90);
      },
    });
  }

  const SNIPPETS = {
    stars: 'for i in range(1, 8):\n    print(" " * (7 - i) + "⭐" * i)\nfor i in range(6, 0, -1):\n    print(" " * (7 - i) + "⭐" * i)\n',
    guess: 'import random\nsecret = random.randint(1, 20)\ntries = 0\nwhile True:\n    g = int(input("נחשו מספר 1-20: "))\n    tries += 1\n    if g == secret:\n        print(f"ניצחת אחרי {tries} ניסיונות! 🎉")\n        break\n    print("גבוה יותר ⬆" if g < secret else "נמוך יותר ⬇")\n',
    table: 'for a in range(1, 11):\n    row = ""\n    for b in range(1, 11):\n        row += str(a * b).rjust(4)\n    print(row)\n',
    story: 'hero = input("שם של גיבור: ")\nplace = input("מקום: ")\nfood = input("אוכל אהוב: ")\nprint(f"פעם אחת {hero} הגיע/ה ל{place}.")\nprint(f"פתאום ירד גשם של {food}! 🌧️")\nprint(f"{hero} אכל/ה הכול וחי/ה באושר ועושר. הסוף.")\n',
  };
  function viewPlay() {
    const start = 'print("שלום מהמגרש! 🐍")\n';
    app.className = "container";
    app.innerHTML = `
      <section class="hero compact pop-in"><div><h1>🧪 מגרש המשחקים</h1>
        <p class="lead">כאן אפשר לכתוב כל קוד שרוצים – בלי אתגרים, בלי לחץ. נסו, שברו, תקנו!</p></div></section>
      <div class="chips">
        <button class="chip" data-snippet="stars">🎨 ציור כוכבים</button><button class="chip" data-snippet="guess">🎯 משחק ניחושים</button>
        <button class="chip" data-snippet="table">✖️ לוח הכפל</button><button class="chip" data-snippet="story">📖 סיפור מטורף</button></div>
      ${ideHtml("pg", start)}`;
    const ide = document.getElementById("pg");
    setupIde(ide, { initial: start, key: `kod:play:${store.currentId}` });
    app.querySelectorAll(".chip").forEach((c) => c.addEventListener("click", () => {
      const ta = ide.querySelector("textarea");
      ta.value = SNIPPETS[c.dataset.snippet];
      ta.dispatchEvent(new Event("input"));
      ta.focus();
    }));
  }

  // ------------------------------------------------------------ Pyodide
  let pyReady = null;
  let writeOut = () => {};
  function loadPy() {
    if (pyReady) return pyReady;
    pyReady = new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = PYODIDE_URL + "pyodide.js";
      s.onload = async () => {
        try {
          const py = await loadPyodide({ indexURL: PYODIDE_URL });
          const dec = new TextDecoder();
          const sink = { write: (buf) => { writeOut(dec.decode(buf, { stream: true })); return buf.length; } };
          py.setStdout(sink);
          py.setStderr(sink);
          py.runPython(`
import builtins, js, sys
def _kod_input(prompt=""):
    prompt = str(prompt)
    print(prompt, end="", flush=True)
    r = js.prompt(prompt or "הקלד/י תשובה:")
    r = "" if r is None else str(r)
    print(r, flush=True)
    return r
builtins.input = _kod_input

class _KodTooLong(Exception):
    pass

def _kod_run(src, limit):
    count = [0]
    def tracer(frame, event, arg):
        if event == "line":
            count[0] += 1
            if count[0] > limit:
                raise _KodTooLong()
        return tracer
    g = {"__name__": "__main__"}
    sys.settrace(tracer)
    try:
        exec(compile(src, "main.py", "exec"), g)
        return None
    except _KodTooLong:
        return "LOOP"
    except SyntaxError as e:
        return f"SyntaxError|{e.lineno}|{e.msg}"
    except BaseException as e:
        tb = e.__traceback__
        line = None
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == "main.py":
                line = tb.tb_lineno
            tb = tb.tb_next
        return f"{type(e).__name__}|{line}|{e}"
    finally:
        sys.settrace(None)
        sys.stdout.flush()
`);
          resolve(py);
        } catch (e) { reject(e); }
      };
      s.onerror = () => reject(new Error("load failed"));
      document.head.appendChild(s);
    });
    return pyReady;
  }

  const FRIENDLY = {
    SyntaxError: "שגיאת כתיב בקוד – אולי חסרה מירכאה \", סוגר ) או נקודתיים : ?",
    IndentationError: "בעיית הזחה – בדקו את הרווחים בתחילת השורות.",
    NameError: "פייתון לא מכירה את השם הזה – אולי טעות הקלדה, או שהמשתנה לא הוגדר עדיין?",
    TypeError: "ערבבתם סוגים – למשל טקסט ומספר. אולי צריך int(...) או str(...)?",
    ValueError: "ערך לא מתאים – למשל int על טקסט שהוא לא מספר.",
    ZeroDivisionError: "אי אפשר לחלק באפס! 🙃",
    IndexError: "ניסיתם לגשת למקום שלא קיים ברשימה.",
    KeyError: "המפתח הזה לא קיים במילון.",
  };
  const norm = (t) => t.replace(/\r/g, "").split("\n").map((l) => l.replace(/\s+$/, "")).join("\n").trim();

  function showResult(ok, msg) {
    const r = document.getElementById("result");
    if (!r) return;
    r.hidden = false;
    r.className = "result " + (ok ? "ok" : "bad");
    r.textContent = msg;
    r.classList.remove("pop-in"); void r.offsetWidth; r.classList.add("pop-in");
  }

  function setupIde(ide, opts) {
    const ta = ide.querySelector("textarea.code");
    const gutter = ide.querySelector(".gutter");
    const out = ide.querySelector(".output");
    const runBtn = ide.querySelector('[data-act="run"]');
    const label = runBtn.querySelector(".run-label");
    const initial = opts.initial || "";
    if (opts.key && localStorage.getItem(opts.key) !== null) ta.value = localStorage.getItem(opts.key);

    const renderGutter = () => {
      const n = ta.value.split("\n").length;
      gutter.textContent = Array.from({ length: n }, (_, i) => i + 1).join("\n");
      ta.style.height = "auto";
      ta.style.height = Math.max(ta.scrollHeight, 140) + "px";
    };
    ta.addEventListener("input", () => { renderGutter(); if (opts.key) localStorage.setItem(opts.key, ta.value); });
    renderGutter();
    const insert = (text) => { ta.setRangeText(text, ta.selectionStart, ta.selectionEnd, "end"); ta.dispatchEvent(new Event("input")); };
    ta.addEventListener("keydown", (ev) => {
      if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") { ev.preventDefault(); run(); return; }
      if (ev.key === "Tab") { ev.preventDefault(); insert("    "); return; }
      if (ev.key === "Enter") {
        ev.preventDefault();
        const before = ta.value.slice(0, ta.selectionStart);
        const line = before.slice(before.lastIndexOf("\n") + 1);
        let indent = line.match(/^\s*/)[0];
        if (/:\s*(#.*)?$/.test(line)) indent += "    ";
        insert("\n" + indent);
        return;
      }
      if (ev.key === "Backspace" && ta.selectionStart === ta.selectionEnd) {
        const before = ta.value.slice(0, ta.selectionStart);
        const lineBefore = before.slice(before.lastIndexOf("\n") + 1);
        if (/^ +$/.test(lineBefore)) {
          ev.preventDefault();
          const del = ((lineBefore.length - 1) % 4) + 1;
          ta.setRangeText("", ta.selectionStart - del, ta.selectionStart, "end");
          ta.dispatchEvent(new Event("input"));
        }
      }
    });
    ide.querySelector('[data-act="reset"]').addEventListener("click", () => {
      if (ta.value !== initial && !confirm("לחזור לקוד ההתחלתי?")) return;
      ta.value = initial;
      if (opts.key) localStorage.removeItem(opts.key);
      renderGutter();
      out.textContent = "";
      out.className = "output";
    });
    loadPy().then(() => { runBtn.disabled = false; label.textContent = "▶ הרצה"; }).catch(() => {
      label.textContent = "⚠️ אין חיבור";
      out.textContent = "לא הצלחנו לטעון את פייתון. בדקו את החיבור לאינטרנט ורעננו את הדף.";
      out.className = "output err";
    });

    let running = false;
    async function run() {
      if (running || runBtn.disabled) return;
      running = true;
      runBtn.classList.add("busy");
      label.textContent = "⚙️ רץ…";
      out.className = "output";
      out.textContent = "";
      let text = "";
      writeOut = (s) => { text += s; out.textContent = text; };
      const py = await loadPy();
      await new Promise((r) => setTimeout(r, 30));
      let err = null;
      try { err = py.globals.get("_kod_run")(ta.value, MAX_LINES); } catch (e) { err = "Error|None|" + e.message; }
      writeOut = () => {};
      running = false;
      runBtn.classList.remove("busy");
      label.textContent = "▶ הרצה";
      if (err) {
        out.classList.add("err");
        const box = document.createElement("div");
        box.className = "err-box";
        if (err === "LOOP") {
          box.innerHTML = "<b>🔁 התוכנית רצה יותר מדי זמן</b><span>אולי יש לולאה שלא נגמרת אף פעם? בדקו את התנאי של ה־while.</span>";
        } else {
          const [type, line, ...msg] = err.split("|");
          const where = line && line !== "None" ? ` (שורה ${line})` : "";
          box.innerHTML = "<b></b><span></span><code dir=\"ltr\"></code>";
          box.querySelector("b").textContent = `🐞 ${type}${where}`;
          box.querySelector("span").textContent = FRIENDLY[type] || "משהו השתבש – קראו את ההודעה ונסו לתקן.";
          box.querySelector("code").textContent = msg.join("|");
          if (line && line !== "None") {
            const lines = ta.value.split("\n"), n = +line;
            const s = lines.slice(0, n - 1).join("\n").length + (n > 1 ? 1 : 0);
            ta.focus(); ta.setSelectionRange(s, s + (lines[n - 1] || "").length);
          }
        }
        out.appendChild(box);
        ide.classList.remove("shake"); void ide.offsetWidth; ide.classList.add("shake");
        if (opts.onSolve) showResult(false, "יש שגיאה בקוד – לא נורא! תקנו ונסו שוב 💪");
        return;
      }
      if (!text) out.innerHTML = '<span class="muted">(התוכנית רצה בלי להדפיס כלום)</span>';
      if (opts.onSolve) {
        const expected = opts.expected || "";
        const ok = expected ? norm(text) === norm(expected) : norm(text).length > 0;
        if (!ok) { showResult(false, expected ? "הפלט עוד לא בדיוק מה שצריך. השוו לפלט הצפוי ונסו שוב 🔍" : "התוכנית צריכה להדפיס משהו 🙂"); return; }
        if (opts.key) localStorage.removeItem(opts.key);
        opts.onSolve(ta.value);
      }
    }
    runBtn.addEventListener("click", run);
  }

  // ------------------------------------------------------------ ניתוב
  function route() {
    const parts = location.hash.replace(/^#\/?/, "").split("/");
    if (!me() && parts[0] !== "") { location.hash = "#/"; return; }
    window.scrollTo(0, 0);
    if (parts[0] === "") { store.currentId = null; viewProfiles(); }
    else if (parts[0] === "lesson") viewLesson(+parts[1]);
    else if (parts[0] === "play") viewPlay();
    else viewMap();
    refreshTopbar();
  }
  window.addEventListener("hashchange", route);
  if (!location.hash && me()) location.hash = "#/map"; else route();
})();
