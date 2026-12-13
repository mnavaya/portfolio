/* Ask about Morgan. Answers are pre-written and matched in the browser. */
(function () {
  var KB = window.MORGAN_KB;
  if (!KB) return;

  var BLOCK_WORDS = [
    "visa", "visas", "h1b", "opt", "cpt", "ead", "citizen", "citizens", "citizenship",
    "salary", "salaries", "wage", "wages", "paycheck", "compensation", "sponsor",
    "sponsors", "sponsorship", "sponsored", "immigration", "immigrant", "pay"
  ];
  var BLOCK_PHRASES = [
    "green card", "work authorization", "work authorisation", "authorized to work",
    "authorised to work", "work permit", "pay range", "how much do you make",
    "how much does morgan make", "how much do you earn", "expected salary"
  ];

  function normalize(s) {
    var t = String(s || "").toLowerCase();
    t = t.replace(/[’‘]/g, "'").replace(/[éèêë]/g, "e").replace(/[áàâä]/g, "a");
    t = t.replace(/(\d)\.(\d)/g, "$1#$2");
    t = t.replace(/'/g, "");
    t = t.replace(/[^a-z0-9#+%]+/g, " ");
    t = t.replace(/#/g, ".");
    t = t.replace(/\s+/g, " ").trim();
    t = t.replace(/h\s*1\s*b/g, "h1b");
    return t;
  }

  function tokensOf(norm) {
    if (!norm) return [];
    return norm.split(" ").filter(Boolean);
  }

  function levenshtein(a, b) {
    if (a === b) return 0;
    if (Math.abs(a.length - b.length) > 2) return 3;
    var prev = new Array(b.length + 1);
    var cur = new Array(b.length + 1);
    var i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur[0] = i;
      for (j = 1; j <= b.length; j++) {
        var cost = a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1;
        cur[j] = Math.min(cur[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost);
      }
      var swap = prev;
      prev = cur;
      cur = swap;
    }
    return prev[b.length];
  }

  function fuzzy(token, term) {
    if (token.length < 5 || term.length < 5) return false;
    var d = levenshtein(token, term);
    if (d === 0) return false;
    return d <= (token.length >= 8 ? 2 : 1);
  }

  function hasBounded(padded, phrase) {
    return padded.indexOf(" " + phrase + " ") !== -1;
  }

  function isBlocked(norm) {
    var padded = " " + norm + " ";
    var i;
    for (i = 0; i < BLOCK_WORDS.length; i++) {
      if (hasBounded(padded, BLOCK_WORDS[i])) return true;
    }
    for (i = 0; i < BLOCK_PHRASES.length; i++) {
      if (hasBounded(padded, BLOCK_PHRASES[i])) return true;
    }
    return false;
  }

  KB.entries.forEach(function (entry) {
    entry._phrases = (entry.phrases || []).map(normalize).filter(Boolean);
    entry._terms = (entry.terms || []).map(normalize).filter(Boolean);
  });

  function scoreEntry(norm, tokens, entry) {
    var padded = " " + norm + " ";
    var weight = 0;
    var hits = 0;
    var longest = 0;
    entry._phrases.forEach(function (phrase) {
      if (phrase && hasBounded(padded, phrase)) {
        hits += 1;
        weight += 6 + phrase.length;
        if (phrase.length > longest) longest = phrase.length;
      }
    });
    entry._terms.forEach(function (term) {
      if (!term) return;
      if (term.indexOf(" ") !== -1) {
        if (hasBounded(padded, term)) { hits += 1; weight += 10 + term.length; if (term.length > longest) longest = term.length; }
        return;
      }
      var exact = false;
      var close = false;
      for (var i = 0; i < tokens.length; i++) {
        if (tokens[i] === term) exact = true;
        else if (fuzzy(tokens[i], term)) close = true;
      }
      if (exact) { hits += 1; weight += 10; }
      else if (close) { hits += 1; weight += 7; }
    });
    return { weight: weight, hits: hits, longest: longest };
  }

  function match(question) {
    var norm = normalize(question);
    if (!norm || isBlocked(norm)) {
      return { id: "fallback", html: KB.fallback, fallback: true };
    }
    var tokens = tokensOf(norm);
    var best = null;
    var bestScore = null;
    KB.entries.forEach(function (entry) {
      var s = scoreEntry(norm, tokens, entry);
      if (!bestScore || s.weight > bestScore.weight ||
          (s.weight === bestScore.weight && s.hits > bestScore.hits) ||
          (s.weight === bestScore.weight && s.hits === bestScore.hits && s.longest > bestScore.longest)) {
        best = entry;
        bestScore = s;
      }
    });
    if (!best || bestScore.weight < 7) {
      return { id: "fallback", html: KB.fallback, fallback: true };
    }
    return { id: best.id, html: best.answer, fallback: false, next: best.next || KB.starters };
  }

  window.morganMatch = match;
  if (typeof document === "undefined") return;

  var root = document.createElement("div");
  root.className = "qa";
  root.innerHTML =
    '<button class="qa-toggle" type="button" aria-expanded="false" aria-controls="qa-panel" aria-label="Ask about Morgan">' +
      '<span class="qa-toggle-full">Ask about Morgan</span><span class="qa-toggle-short">Ask</span></button>' +
    '<div class="qa-panel" id="qa-panel" role="dialog" aria-modal="true" aria-labelledby="qa-title" hidden>' +
      '<header class="qa-head"><div><strong id="qa-title">Ask about Morgan</strong>' +
      '<span>Answers written by Morgan</span></div>' +
      '<button class="qa-close" type="button" aria-label="Close chat">×</button></header>' +
      '<div class="qa-log" aria-live="polite"></div>' +
      '<div class="qa-chips"></div>' +
      '<form class="qa-form"><label class="sr" for="qa-input">Your question</label>' +
      '<input id="qa-input" type="text" autocomplete="off" placeholder="Ask a question…" maxlength="200">' +
      '<button type="submit">Send</button></form></div>';
  document.body.appendChild(root);

  var toggle = root.querySelector(".qa-toggle");
  var panel = root.querySelector(".qa-panel");
  var log = root.querySelector(".qa-log");
  var chips = root.querySelector(".qa-chips");
  var form = root.querySelector(".qa-form");
  var input = root.querySelector("#qa-input");
  var closeBtn = root.querySelector(".qa-close");
  var started = false;

  function add(text, who, html) {
    var m = document.createElement("div");
    m.className = "qa-msg qa-" + who;
    if (html) m.innerHTML = text;
    else m.textContent = text;
    log.appendChild(m);
    log.scrollTop = log.scrollHeight;
    return m;
  }

  function setChips(list) {
    chips.innerHTML = "";
    (list || []).forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = c;
      b.addEventListener("click", function () { ask(c); });
      chips.appendChild(b);
    });
  }

  function ask(q) {
    q = (q || "").trim();
    if (!q) return;
    add(q, "user", false);
    var result = match(q);
    add(result.html, "bot", true);
    setChips(result.fallback ? KB.starters : (result.next || KB.starters));
  }

  function open() {
    panel.hidden = false;
    toggle.setAttribute("aria-expanded", "true");
    root.classList.add("is-open");
    if (window.matchMedia("(max-width: 760px)").matches) document.body.style.overflow = "hidden";
    if (!started) {
      started = true;
      add(KB.greeting, "bot", false);
      setChips(KB.starters);
    }
    setTimeout(function () { input.focus(); }, 30);
  }

  function close() {
    panel.hidden = true;
    toggle.setAttribute("aria-expanded", "false");
    root.classList.remove("is-open");
    document.body.style.overflow = "";
    toggle.focus();
  }

  toggle.addEventListener("click", function () { panel.hidden ? open() : close(); });
  closeBtn.addEventListener("click", close);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) close();
  });
  panel.addEventListener("keydown", function (e) {
    if (e.key !== "Tab") return;
    var nodes = panel.querySelectorAll("button, input, a[href]");
    var list = [];
    for (var i = 0; i < nodes.length; i++) {
      if (!nodes[i].closest("[hidden]") && nodes[i].offsetParent !== null) list.push(nodes[i]);
    }
    if (!list.length) return;
    var first = list[0];
    var last = list[list.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var value = input.value;
    input.value = "";
    ask(value);
  });
  log.addEventListener("click", function (e) {
    var a = e.target.closest("a");
    if (!a) return;
    var href = a.getAttribute("href") || "";
    if (href.charAt(0) === "#" && window.matchMedia("(max-width: 760px)").matches) close();
  });
})();
