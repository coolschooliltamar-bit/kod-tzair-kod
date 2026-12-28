/* קוד צעיר – מריץ פייתון בדפדפן (Pyodide) + עורך קוד קטן */
(() => {
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";
  const MAX_LINES = 3_000_000; // הגנה מלולאה אינסופית
  const csrf = document.querySelector('meta[name="csrf"]').content;
  const KOD = window.KOD || {};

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

  // הסברים ידידותיים לשגיאות נפוצות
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

  // ------------------------------------------------------------ editor
  function setupIde(ide) {
    const ta = ide.querySelector("textarea.code");
    const gutter = ide.querySelector(".gutter");
    const out = ide.querySelector(".output");
    const runBtn = ide.querySelector('[data-act="run"]');
    const label = runBtn.querySelector(".run-label");
    const key = "kod:" + location.pathname + ":" + ide.id;
    const initial = (ide.id === "ex" ? KOD.example : KOD.starter) || "";

    const draft = localStorage.getItem(key);
    if (draft !== null && ide.id !== "ex") ta.value = draft;

    const renderGutter = () => {
      const n = ta.value.split("\n").length;
      gutter.textContent = Array.from({ length: n }, (_, i) => i + 1).join("\n");
      gutter.scrollTop = ta.scrollTop;
      ta.style.height = "auto";
      ta.style.height = Math.max(ta.scrollHeight, 140) + "px";
    };
    ta.addEventListener("input", () => { renderGutter(); localStorage.setItem(key, ta.value); });
    ta.addEventListener("scroll", () => (gutter.scrollTop = ta.scrollTop));
    renderGutter();

    const insert = (text) => {
      const { selectionStart: s, selectionEnd: e } = ta;
      ta.setRangeText(text, s, e, "end");
      ta.dispatchEvent(new Event("input"));
    };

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
      ta.value = initial || "";
      localStorage.removeItem(key);
      renderGutter();
      out.textContent = "";
      out.className = "output";
    });

    loadPy().then(() => {
      runBtn.disabled = false;
      label.textContent = "▶ הרצה";
    }).catch(() => {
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
      await new Promise((r) => setTimeout(r, 30)); // לתת לדפדפן לצייר
      let err = null;
      try {
        err = py.globals.get("_kod_run")(ta.value, MAX_LINES);
      } catch (e) {
        err = "Error|None|" + e.message;
      }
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
          box.innerHTML = `<b>🐞 ${type}${where}</b><span></span><code dir="ltr"></code>`;
          box.querySelector("span").textContent = FRIENDLY[type] || "משהו השתבש – קראו את ההודעה ונסו לתקן.";
          box.querySelector("code").textContent = msg.join("|");
          if (line && line !== "None") flashLine(+line);
        }
        out.appendChild(box);
        ide.classList.remove("shake"); void ide.offsetWidth; ide.classList.add("shake");
        if (ide.dataset.lesson) showResult(false, "יש שגיאה בקוד – לא נורא! תקנו ונסו שוב 💪");
        return;
      }
      if (!text) out.innerHTML = '<span class="muted">(התוכנית רצה בלי להדפיס כלום)</span>';
      if (ide.dataset.lesson) check(text);
    }
    runBtn.addEventListener("click", run);

    function flashLine(n) {
      const lines = ta.value.split("\n");
      const start = lines.slice(0, n - 1).join("\n").length + (n > 1 ? 1 : 0);
      ta.focus();
      ta.setSelectionRange(start, start + (lines[n - 1] || "").length);
    }

    async function check(text) {
      const expected = ide.dataset.expected || "";
      const ok = expected ? norm(text) === norm(expected) : norm(text).length > 0;
      if (!ok) {
        showResult(false, expected ? "הפלט עוד לא בדיוק מה שצריך. השוו לפלט הצפוי ונסו שוב 🔍" : "התוכנית צריכה להדפיס משהו 🙂");
        return;
      }
      try {
        const res = await fetch(KOD.completeUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json", "X-CSRF": csrf },
          body: JSON.stringify({ code: ta.value }),
        }).then((r) => r.json());
        localStorage.removeItem(key);
        let msg = res.first ? `כל הכבוד! 🎉 קיבלת +${res.gained} XP` : "מצוין! פתרת שוב ✨";
        if (res.level_up) msg += ` · עלית לרמה ${res.level.num}: ${res.level.emoji} ${res.level.name}!`;
        showResult(true, msg);
        document.querySelectorAll("[data-xp]").forEach((el) => (el.textContent = res.xp));
        document.getElementById("next-btn")?.classList.remove("hidden");
        confetti(res.level_up ? 160 : 90);
      } catch {
        showResult(true, "פתרת! (לא הצלחנו לשמור – בדקו חיבור)");
      }
    }
  }

  function showResult(ok, msg) {
    const r = document.getElementById("result");
    if (!r) return;
    r.hidden = false;
    r.className = "result " + (ok ? "ok" : "bad");
    r.textContent = msg;
    r.classList.remove("pop-in"); void r.offsetWidth; r.classList.add("pop-in");
  }

  function confetti(n) {
    const box = document.getElementById("confetti");
    if (!box) return;
    const colors = ["#ff5fa2", "#ffd23f", "#3ec7ff", "#7c5cff", "#36e2a0", "#ff8a3d"];
    for (let i = 0; i < n; i++) {
      const p = document.createElement("i");
      p.style.left = Math.random() * 100 + "vw";
      p.style.background = colors[i % colors.length];
      p.style.animationDelay = Math.random() * 0.4 + "s";
      p.style.animationDuration = 1.8 + Math.random() * 1.6 + "s";
      p.style.setProperty("--dx", (Math.random() * 200 - 100) + "px");
      p.style.setProperty("--rot", Math.random() * 720 + "deg");
      box.appendChild(p);
      setTimeout(() => p.remove(), 4000);
    }
  }

  // ------------------------------------------------------------ playground snippets
  const SNIPPETS = {
    turtle: 'for i in range(1, 8):\n    print(" " * (7 - i) + "⭐" * i)\nfor i in range(6, 0, -1):\n    print(" " * (7 - i) + "⭐" * i)\n',
    guess: 'import random\nsecret = random.randint(1, 20)\ntries = 0\nwhile True:\n    g = int(input("נחשו מספר 1-20: "))\n    tries += 1\n    if g == secret:\n        print(f"ניצחת אחרי {tries} ניסיונות! 🎉")\n        break\n    print("גבוה יותר ⬆" if g < secret else "נמוך יותר ⬇")\n',
    table: 'for a in range(1, 11):\n    row = ""\n    for b in range(1, 11):\n        row += str(a * b).rjust(4)\n    print(row)\n',
    story: 'hero = input("שם של גיבור: ")\nplace = input("מקום: ")\nfood = input("אוכל אהוב: ")\nprint(f"פעם אחת {hero} הגיע/ה ל{place}.")\nprint(f"פתאום ירד גשם של {food}! 🌧️")\nprint(f"{hero} אכל/ה הכול וחי/ה באושר ועושר. הסוף.")\n',
  };
  document.querySelectorAll(".chip[data-snippet]").forEach((c) =>
    c.addEventListener("click", () => {
      const ta = document.querySelector("#pg textarea");
      ta.value = SNIPPETS[c.dataset.snippet];
      ta.dispatchEvent(new Event("input"));
      ta.focus();
    })
  );

  document.querySelectorAll(".ide").forEach(setupIde);
})();
