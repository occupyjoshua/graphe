/* ==========================================================================
   Graphe Web — Minimalist Interactions (Screenshot Tabs, Word Study, Ctrl+K)
   ========================================================================== */

(() => {
  "use strict";

  const SHOTS = {
    linen: {
      src: "assets/screenshots/hero-light.png",
      desc: "John 1:1 in Archival Linen with the Greek inspector open on logos (G3056).",
      alt: "Graphe reading John 1:1 in Archival Linen with Greek word study open on logos (G3056)"
    },
    hebrew: {
      src: "assets/screenshots/workbench-hebrew.png",
      desc: "Original workspace: English, Hebrew Old Testament, and word study side by side.",
      alt: "Three-pane Original workspace showing BSB, Westminster Leningrad Codex Hebrew RTL, and Strong's H7225"
    },
    exegesis: {
      src: "assets/screenshots/workbench-exegesis.png",
      desc: "Exegesis workspace: Scripture, Greek word study, and historical commentaries side by side.",
      alt: "Three-pane Exegesis workspace showing BSB, Greek word study, and historical commentaries"
    },
    palette: {
      src: "assets/screenshots/command-palette.png",
      desc: "Command palette (Ctrl+K): jump to any passage, search the Bible, or look up Greek and Hebrew words.",
      alt: "Graphe Ctrl+K command palette overlay"
    },
    picker: {
      src: "assets/screenshots/book-picker.png",
      desc: "Book and chapter picker (Ctrl+G) grouped by canonical section with type-ahead filtering.",
      alt: "Graphe Ctrl+G book and chapter picker overlay"
    }
  };

  const WORDS = {
    G746: {
      strongs: "G746",
      lang: "grc",
      lemma: "ἀρχή",
      translit: "archē · beginning",
      total: 56,
      def: "Beginning, origin, first cause, or rule. Opens John 1:1, echoing Genesis 1:1 in the Septuagint.",
      bars: [["the beginning", 25], ["rulers", 5], ["beginning", 5], ["rule", 2]]
    },
    G3056: {
      strongs: "G3056",
      lang: "grc",
      lemma: "λόγος",
      translit: "logos · word",
      total: 331,
      def: "Of that by which the inward thought is expressed: a word, saying, discourse, or reasoned account.",
      bars: [["word", 130], ["words", 51], ["message", 30], ["account", 10]]
    },
    G2316: {
      strongs: "G2316",
      lang: "grc",
      lemma: "θεός",
      translit: "theos · God",
      total: 1319,
      def: "God, the supreme Deity. Appears twice in John 1:1: first with the article, then qualitatively.",
      bars: [["God", 1126], ["God's", 86], ["God [is]", 8], ["gods", 7]]
    },
    G129: {
      strongs: "G129",
      lang: "grc",
      lemma: "αἷμα",
      translit: "haima · blood",
      total: 97,
      def: "Blood; in the New Testament, also sacrificial blood as expiation. Graphe itself is written in the Blood programming language.",
      bars: [["blood", 82], ["the blood", 6], ["from bleeding", 2], ["bleeding", 2]]
    },
    G629: {
      strongs: "G629",
      lang: "grc",
      lemma: "ἀπολύτρωσις",
      translit: "apolutrōsis · redemption",
      total: 10,
      def: "A releasing effected by payment of ransom; deliverance from bondage and the penalty of sin.",
      bars: [["redemption", 9], ["release", 1]]
    },
    G859: {
      strongs: "G859",
      lang: "grc",
      lemma: "ἄφεσις",
      translit: "aphesis · forgiveness",
      total: 17,
      def: "Release from bondage or imprisonment; forgiveness or pardon of sins as letting them go.",
      bars: [["forgiveness", 15], ["freedom", 1], ["release", 1]]
    },
    G5485: {
      strongs: "G5485",
      lang: "grc",
      lemma: "χάρις",
      translit: "charis · grace",
      total: 155,
      def: "Unmerited favor, goodwill, or loving-kindness bestowed freely by God.",
      bars: [["grace", 129], ["favor", 8], ["thanks", 7], ["credit", 3]]
    },
    H7225: {
      strongs: "H7225",
      lang: "he",
      lemma: "רֵאשִׁית",
      translit: "re.shit · beginning",
      total: 51,
      def: "First, beginning, best, or chief part. Opens Genesis 1:1 and names firstfruits across the Torah.",
      bars: [["firstfruits", 7], ["best", 3], ["at the beginning", 3], ["the beginning", 2]]
    },
    H1254: {
      strongs: "H1254",
      lang: "he",
      lemma: "בָּרָא",
      translit: "ba.ra · to create",
      total: 55,
      def: "To shape, fashion, or create. In the Qal stem, used exclusively with God as its subject.",
      bars: [["created", 9], ["create", 5], ["He created", 2], ["they were created", 2]]
    },
    H430: {
      strongs: "H430",
      lang: "he",
      lemma: "אֱלֹהִים",
      translit: "e.lo.him · God",
      total: 2600,
      def: "God (plural of majesty with singular verbs when referring to the God of Israel).",
      bars: [["God", 1068], ["your God", 474], ["our God", 177], ["gods", 129]]
    },
    H8064: {
      strongs: "H8064",
      lang: "he",
      lemma: "שָׁמַיִם",
      translit: "sha.ma.yim · heavens",
      total: 421,
      def: "Heaven, heavens, or sky: the visible expanse above the earth and the dwelling place of God.",
      bars: [["heaven", 119], ["heavens", 81], ["the air", 41], ["the heavens", 41]]
    },
    H776: {
      strongs: "H776",
      lang: "he",
      lemma: "אֶ֫רֶץ",
      translit: "e.rets · earth",
      total: 2504,
      def: "Earth, land, territory, or ground. Paired with shamayim in Genesis 1:1 for the created cosmos.",
      bars: [["land", 639], ["the land", 500], ["earth", 273], ["the earth", 205]]
    }
  };

  const PASSAGES = {
    john1: {
      ref: "John 1:1 · BSB · Nestle 1904 Greek NT. Select an underlined word.",
      defaultWord: "G3056",
      tokens: [
        { t: "In the " },
        { w: "beginning", s: "G746" },
        { t: " was the " },
        { w: "Word", s: "G3056" },
        { t: ", and the " },
        { w: "Word", s: "G3056" },
        { t: " was with " },
        { w: "God", s: "G2316" },
        { t: ", and the " },
        { w: "Word", s: "G3056" },
        { t: " was " },
        { w: "God", s: "G2316" },
        { t: "." }
      ]
    },
    gen1: {
      ref: "Genesis 1:1 · BSB · Westminster Leningrad Codex (RTL). Select an underlined word.",
      defaultWord: "H7225",
      tokens: [
        { t: "In the " },
        { w: "beginning", s: "H7225" },
        { t: " " },
        { w: "God", s: "H430" },
        { t: " " },
        { w: "created", s: "H1254" },
        { t: " the " },
        { w: "heavens", s: "H8064" },
        { t: " and the " },
        { w: "earth", s: "H776" },
        { t: "." }
      ]
    },
    eph1: {
      ref: "Ephesians 1:7 · BSB · Nestle 1904 Greek NT. Select an underlined word.",
      defaultWord: "G629",
      tokens: [
        { t: "In Him we have " },
        { w: "redemption", s: "G629" },
        { t: " through His " },
        { w: "blood", s: "G129" },
        { t: ", the " },
        { w: "forgiveness", s: "G859" },
        { t: " of our trespasses, according to the riches of His " },
        { w: "grace", s: "G5485" },
        { t: "." }
      ]
    }
  };

  // Screenshot tabs
  const shotTabs = document.querySelectorAll("[data-shot]");
  const shotImg = document.getElementById("shot-img");
  const shotDesc = document.getElementById("shot-desc");
  const shotTrigger = document.getElementById("shot-trigger");
  let currentShot = SHOTS.linen;

  function selectShot(key) {
    const shot = SHOTS[key];
    if (!shot) return;
    currentShot = shot;
    shotTabs.forEach((b) => b.setAttribute("aria-selected", String(b.dataset.shot === key)));
    if (shotImg) {
      shotImg.src = shot.src;
      shotImg.alt = shot.alt;
    }
    if (shotDesc) shotDesc.textContent = shot.desc;
  }

  shotTabs.forEach((b) => b.addEventListener("click", () => selectShot(b.dataset.shot)));

  // Word study
  const passageTabs = document.querySelectorAll("[data-passage]");
  const verseText = document.getElementById("verse-text");
  const verseRef = document.getElementById("verse-ref");
  const lexLemma = document.getElementById("lex-lemma");
  const lexTranslit = document.getElementById("lex-translit");
  const lexMeta = document.getElementById("lex-meta");
  const lexDef = document.getElementById("lex-def");
  const lexBars = document.getElementById("lex-bars");

  function renderPassage(key, wordId) {
    const p = PASSAGES[key];
    if (!p) return;
    passageTabs.forEach((b) => b.setAttribute("aria-selected", String(b.dataset.passage === key)));
    if (verseRef) verseRef.textContent = p.ref;
    if (verseText) {
      verseText.innerHTML = "";
      p.tokens.forEach((tok) => {
        if (tok.t) {
          verseText.appendChild(document.createTextNode(tok.t));
        } else {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.dataset.strongs = tok.s;
          btn.textContent = tok.w;
          btn.addEventListener("click", () => {
            selectWord(tok.s);
            if (tok.s === "G129") {
              const inBlood = document.documentElement.classList.contains("blood-mode");
              setBloodMode(!inBlood);
            }
          });
          verseText.appendChild(btn);
        }
      });
    }
    selectWord(wordId || p.defaultWord);
  }

  function selectWord(id) {
    const w = WORDS[id];
    if (!w) return;
    verseText?.querySelectorAll("button[data-strongs]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.strongs === id));
    });
    if (lexLemma) {
      lexLemma.textContent = w.lemma;
      lexLemma.lang = w.lang;
      lexLemma.dir = w.lang === "he" ? "rtl" : "ltr";
    }
    if (lexTranslit) lexTranslit.textContent = w.translit;
    if (lexMeta) lexMeta.textContent = `${w.strongs} · ${w.total.toLocaleString()}×`;
    if (lexDef) lexDef.textContent = w.def;
    if (lexBars) {
      lexBars.innerHTML = "";
      const maxVal = Math.max(...w.bars.map((b) => b[1]), 1);
      w.bars.forEach(([gloss, count]) => {
        const pct = Math.max(4, Math.round((count / maxVal) * 100));
        const li = document.createElement("li");
        li.className = "freq-row";
        li.innerHTML = `
          <span class="freq-label">${gloss}</span>
          <span class="freq-track"><span class="freq-fill" style="width:${pct}%"></span></span>
          <span class="freq-num">${count.toLocaleString()}</span>
        `;
        lexBars.appendChild(li);
      });
    }
  }

  passageTabs.forEach((b) => b.addEventListener("click", () => renderPassage(b.dataset.passage)));
  renderPassage("john1", "G3056");

  // Lightbox
  const viewer = document.getElementById("viewer");
  const viewerImg = document.getElementById("viewer-img");
  const viewerCaption = document.getElementById("viewer-caption");

  shotTrigger?.addEventListener("click", () => {
    if (!viewer || !viewerImg) return;
    viewerImg.src = currentShot.src;
    viewerImg.alt = currentShot.alt;
    if (viewerCaption) viewerCaption.textContent = currentShot.desc;
    viewer.showModal();
  });

  document.querySelectorAll("[data-close-dialog]").forEach((b) => {
    b.addEventListener("click", () => b.closest("dialog")?.close());
  });
  viewer?.addEventListener("click", (ev) => {
    if (ev.target === viewer) viewer.close();
  });

  // Ctrl+K Palette + Written in Blood Easter egg
  const bloodReset = document.getElementById("blood-reset");
  function setBloodMode(enabled) {
    document.documentElement.classList.toggle("blood-mode", enabled);
    if (bloodReset) bloodReset.hidden = !enabled;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", enabled ? "#140d0f" : "#f7f3eb");
    if (currentShot === SHOTS.linen && shotImg) {
      shotImg.src = enabled ? "assets/screenshots/hero-dark.png" : SHOTS.linen.src;
    }
  }
  bloodReset?.addEventListener("click", () => setBloodMode(false));

  const RELEASE_TAG = "v0.2.0";
  const RELEASE_BASE = `https://github.com/occupyjoshua/graphe/releases/download/${RELEASE_TAG}`;
  const IS_MAC = /Mac|iPhone|iPad|iPod/i.test(navigator.platform || navigator.userAgent || "");
  const IS_WIN = /Win/i.test(navigator.platform || navigator.userAgent || "");
  const IS_LIN = /Linux/i.test(navigator.platform || navigator.userAgent || "") && !/Android/i.test(navigator.userAgent || "");

  // Adapt Ctrl -> Cmd labels for macOS visitors
  if (IS_MAC) {
    document.querySelectorAll("[data-mod-key]").forEach((el) => {
      el.textContent = `Cmd+${el.dataset.modKey}`;
    });
  }

  // Emphasize the matching OS download button while keeping all three visible
  const dlWin = document.getElementById("dl-win");
  const dlMac = document.getElementById("dl-mac");
  const dlLin = document.getElementById("dl-lin");
  const heroDl = document.getElementById("hero-download");
  const heroDlLbl = document.getElementById("hero-download-label");
  if (IS_MAC && dlMac && dlWin) {
    dlWin.className = "btn-blood-outline";
    dlMac.className = "btn-parchment";
    if (heroDlLbl) heroDlLbl.textContent = `Download for macOS (${RELEASE_TAG})`;
  } else if (IS_LIN && dlLin && dlWin) {
    dlWin.className = "btn-blood-outline";
    dlLin.className = "btn-parchment";
    if (heroDlLbl) heroDlLbl.textContent = `Download for Linux (${RELEASE_TAG})`;
  } else if (IS_WIN && heroDlLbl) {
    heroDlLbl.textContent = `Download for Windows (${RELEASE_TAG})`;
  }
  if (heroDl) {
    heroDl.href = "#download";
  }

  const COMMANDS = [
    { label: "Quick guide: 4 shortcuts", tag: "Guide", keys: "guide tutorial shortcuts help keyboard", run: () => document.getElementById("guide")?.scrollIntoView({ behavior: "smooth" }) },
    { label: "View: Archival Linen", tag: "Preview", keys: "linen light john study", run: () => { selectShot("linen"); document.querySelector(".showcase")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "View: Hebrew RTL Original Workspace", tag: "Preview", keys: "hebrew rtl wlc original genesis", run: () => { selectShot("hebrew"); document.querySelector(".showcase")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "View: Exegesis & Commentaries", tag: "Preview", keys: "exegesis calvin chrysostom fathers", run: () => { selectShot("exegesis"); document.querySelector(".showcase")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "View: Command Palette (Ctrl+K)", tag: "Preview", keys: "command palette search", run: () => { selectShot("palette"); document.querySelector(".showcase")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "View: Book Picker (Ctrl+G)", tag: "Preview", keys: "book picker chapters", run: () => { selectShot("picker"); document.querySelector(".showcase")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "Greek: λόγος (G3056)", tag: "Strong's", keys: "g3056 logos word greek", run: () => { renderPassage("john1", "G3056"); document.getElementById("details")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "Hebrew: רֵאשִׁית (H7225)", tag: "Strong's", keys: "h7225 reshit beginning hebrew", run: () => { renderPassage("gen1", "H7225"); document.getElementById("details")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: `Download Graphe ${RELEASE_TAG}`, tag: "Release", keys: "download windows macos mac dmg linux zip tar", run: () => document.getElementById("download")?.scrollIntoView({ behavior: "smooth" }) },
    { label: "Written in Blood (G129 αἷμα)", tag: "Easter egg", keys: "written in blood g129 haima theme", hiddenUnlessQueried: true, run: () => { setBloodMode(true); renderPassage("eph1", "G129"); document.getElementById("details")?.scrollIntoView({ behavior: "smooth" }); } },
    { label: "Return to Archival Linen", tag: "Theme", keys: "linen light reset theme", hiddenUnlessBlood: true, run: () => setBloodMode(false) }
  ];

  const palette = document.getElementById("palette");
  const paletteInput = document.getElementById("palette-input");
  const paletteList = document.getElementById("palette-list");
  const paletteCount = document.getElementById("palette-count");
  let filtered = [];
  let activeIdx = 0;

  function renderPalette(query) {
    if (!paletteList) return;
    const q = query.trim().toLowerCase();
    const inBlood = document.documentElement.classList.contains("blood-mode");
    filtered = COMMANDS.filter((c) => {
      if (c.hiddenUnlessBlood && !inBlood) return false;
      if (c.hiddenUnlessQueried && !q) return false;
      if (!q) return true;
      return c.label.toLowerCase().includes(q) || c.keys.includes(q) || c.tag.toLowerCase().includes(q);
    });
    activeIdx = 0;
    paletteList.innerHTML = "";
    filtered.forEach((cmd, i) => {
      const li = document.createElement("li");
      li.setAttribute("role", "option");
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "palette-item";
      btn.setAttribute("aria-selected", String(i === activeIdx));
      btn.innerHTML = `<strong>${cmd.label}</strong><span class="palette-tag">${cmd.tag}</span>`;
      btn.addEventListener("click", () => runCmd(i));
      btn.addEventListener("mouseenter", () => moveSelection(i));
      li.appendChild(btn);
      paletteList.appendChild(li);
    });
    if (paletteCount) paletteCount.textContent = `${filtered.length} ${filtered.length === 1 ? "match" : "matches"}`;
  }

  function moveSelection(idx) {
    if (!paletteList || !filtered.length) return;
    activeIdx = (idx + filtered.length) % filtered.length;
    paletteList.querySelectorAll(".palette-item").forEach((el, i) => {
      el.setAttribute("aria-selected", String(i === activeIdx));
      if (i === activeIdx) el.scrollIntoView({ block: "nearest" });
    });
  }

  function runCmd(idx) {
    const cmd = filtered[idx];
    if (!cmd) return;
    palette?.close();
    cmd.run();
  }

  function openPalette() {
    if (!palette || !paletteInput) return;
    paletteInput.value = "";
    renderPalette("");
    palette.showModal();
    paletteInput.focus();
  }

  document.querySelectorAll("[data-open-palette]").forEach((b) => b.addEventListener("click", openPalette));
  paletteInput?.addEventListener("input", () => renderPalette(paletteInput.value));
  paletteInput?.addEventListener("keydown", (ev) => {
    if (ev.key === "ArrowDown") { ev.preventDefault(); moveSelection(activeIdx + 1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); moveSelection(activeIdx - 1); }
    else if (ev.key === "Enter") { ev.preventDefault(); runCmd(activeIdx); }
  });
  palette?.addEventListener("click", (ev) => { if (ev.target === palette) palette.close(); });
  document.addEventListener("keydown", (ev) => {
    const tag = document.activeElement?.tagName;
    const typing = tag === "INPUT" || tag === "TEXTAREA";
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === "k") {
      ev.preventDefault();
      if (palette?.open) palette.close();
      else openPalette();
    } else if (!typing && ev.key === "/" && !palette?.open && !viewer?.open) {
      ev.preventDefault();
      openPalette();
    }
  });
})();
