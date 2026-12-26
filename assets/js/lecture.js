/* DSAI 203 — lecture reader.
   بيقرا content/lectures/NN.json ويرسم المحاضرة: أجزاء، شرائح، شرح، مصطلحات، جداول، وأسئلة محلولة. */

const AR_DIGITS = ["٠", "١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩"];
const toArNum = (n) => String(n).replace(/\d/g, (d) => AR_DIGITS[+d]);
const num = (n) => toArNum(n);
const pad2 = (n) => toArNum(String(n).padStart(2, "0"));

const esc = (s) => String(s == null ? "" : s)
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;").replace(/'/g, "&#39;");

/* عزل المصطلح الإنجليزي جوه النص العربي عشان الحروف ما تتلخبطش */
const isolateParens = (s) => String(s).replace(/\(([A-Za-z][A-Za-z0-9 _.,+\-*/&'’#%]*)\)/g, "\u2066($1)\u2069");
const isolateMath = (s) => String(s).replace(/\(([0-9λA-Za-z][0-9A-Za-z λ.,;؛+\-*/−·=]*)\)/g, "\u2066($1)\u2069");
const isolateLtr = (s) => String(s).replace(/\b([A-Za-z][A-Za-z0-9_\-.]{1,}(?:\s+[A-Za-z][A-Za-z0-9_\-.]{1,}){0,3})\b/g, "\u2066$1\u2069");
const dirify = (s) => isolateLtr(isolateParens(isolateMath(String(s == null ? "" : s))));
const AR2LAT = {"٠":"0","١":"1","٢":"2","٣":"3","٤":"4","٥":"5","٦":"6","٧":"7","٨":"8","٩":"9"};
const lat = (s) => String(s || "").replace(/[٠-٩]/g, (d) => AR2LAT[d]);
let MANIFEST = {};      /* assets/img/manifest.json */
let FIGKEY = "";        /* L01 */

function rangeBounds(range) {
  const m = lat(range).match(/(\d+)\s*[–\-]\s*(\d+)/);
  if (!m) return null;
  return [Math.min(+m[1], +m[2]), Math.max(+m[1], +m[2])];
}
function figuresFor(range) {
  const b = rangeBounds(range);
  const byPage = MANIFEST[FIGKEY] || {};
  const pages = Object.keys(byPage).map(Number).sort((a, b2) => a - b2);
  const out = [];
  pages.forEach((pg) => {
    if (b && (pg < b[0] || pg > b[1])) return;
    byPage[pg].forEach((src, i) => out.push({ src, page: pg, i }));
  });
  return out;
}
function galleryHTML(range) {
  const figs = figuresFor(range);
  if (!figs.length) return "";
  return `<div class="figs">` + figs.map((f) => `
    <figure class="fig">
      <a href="${f.src}" target="_blank" rel="noopener"><img src="${f.src}" loading="lazy" alt="شكل من المحاضرة — شريحة ${num(f.page)}"></a>
      <figcaption>شريحة ${num(f.page)}</figcaption>
    </figure>`).join("") + `</div>`;
}
const prose = (s) => esc(dirify(s));

function idFromURL() {
  const p = new URLSearchParams(location.search);
  return p.get("id") || "01";
}

function renderTable(b) {
  const head = (b.head || []).map((h) => `<th>${esc(dirify(h))}</th>`).join("");
  const rows = (b.rows || []).map((r) =>
    `<tr>${r.map((c) => `<td>${prose(c)}</td>`).join("")}</tr>`).join("");
  return `<div class="table-wrap"><table class="dtable">${head ? `<thead><tr>${head}</tr></thead>` : ""}<tbody>${rows}</tbody></table></div>`;
}

function renderBlocks(blocks) {
  let out = "";
  let openTerms = false;
  const closeTerms = () => { if (openTerms) { out += "</dl>"; openTerms = false; } };

  (blocks || []).forEach((b) => {
    if (b.type === "term") {
      if (!openTerms) { out += '<dl class="terms">'; openTerms = true; }
      out += `<div class="term"><dt>${esc(b.t)}</dt><dd>${prose(b.d)}</dd></div>`;
      return;
    }
    closeTerms();

    if (b.type === "explain") {
      const rows = [["يعني إيه", b.what], ["ليه", b.why], ["مثال", b.example]];
      if (b.trap) rows.push(["الغلطة", b.trap]);
      out += `<div class="explain">` + rows.filter(([, v]) => v).map(([k, v]) =>
        `<div class="ex${k === "الغلطة" ? " ex-trap" : ""}">
           <span class="ex-k">${k}</span>
           <div class="ex-body"><p>${prose(v)}</p></div>
         </div>`).join("") + `</div>`;
    } else if (b.type === "answer") {
      const lines = String(b.text).split("\n").filter((l) => l.trim());
      out += `<div class="worked">
        <span class="label">محلول</span>
        <div class="worked-ar">${lines.map((l) => `<p>${prose(l)}</p>`).join("")}</div>
      </div>`;
    } else if (b.type === "code") {
      out += `<div class="code"><button class="copy" type="button">copy</button><pre>${esc((b.lines || []).join("\n"))}</pre></div>`;
    } else if (b.type === "note") {
      out += `<div class="note"><span class="label">خد بالك</span><p>${prose(String(b.text).replace(/^خد بالك\s*/, ""))}</p></div>`;
    } else if (b.type === "table") {
      out += renderTable(b);
    } else if (b.type === "steps") {
      out += `<ol class="steps-list">${(b.items || []).map((i) => `<li>${prose(i)}</li>`).join("")}</ol>`;
    } else if (b.type === "quote") {
      out += `<blockquote class="pull">${prose(b.text)}</blockquote>`;
    } else if (b.type === "figure") {
      const src = (MANIFEST[FIGKEY] || {})[String(b.page)] || [];
      const file = src[b.i || 0];
      if (file) out += `<figure class="fig fig-inline"><a href="${file}" target="_blank" rel="noopener"><img src="${file}" loading="lazy" alt="${esc(b.cap || "")}"></a>${b.cap ? `<figcaption>${prose(b.cap)}</figcaption>` : ""}</figure>`;
    } else if (b.type === "text") {
      out += `<p>${prose(b.text)}</p>`;
    }
  });
  closeTerms();
  return out;
}

function renderSlide(s) {
  return `
  <article class="slide" id="s${s.n}">
    <div class="slide-head">
      <span class="slide-n">${num(s.n)}</span>
      <h3>${esc(s.title_ar)}</h3>
    </div>
    <div class="slide-src">المصدر: شريحة ${num(s.n)} من ملف المحاضرة</div>
    ${renderBlocks(s.blocks)}
  </article>`;
}

function questionsHTML(q) {
  if (!q || !q.questions || !q.questions.length) return "";
  let n = 0;
  const groups = { mcq: [], blank: [], design: [], open: [] };
  q.questions.forEach((item) => {
    const t = item.type || "open";
    (groups[t] || groups.open).push(item);
  });

  const shuffleQ = (it, seed) => {
    const idx = (it.options || []).map((_, i) => i);
    let s = 0; const key = String(it.q || "") + "|" + seed;
    for (let i = 0; i < key.length; i++) s = (s * 31 + key.charCodeAt(i)) >>> 0;
    const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    for (let i = idx.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const t = idx[i]; idx[i] = idx[j]; idx[j] = t; }
    const orig = Math.max(0, String(it.answer || "A").charCodeAt(0) - 65);
    const pos = Math.max(0, idx.indexOf(orig));
    return { opts: idx.map((i) => it.options[i]), ans: String.fromCharCode(65 + pos) };
  };
  const mcqHTML = groups.mcq.map((it) => {
    n++;
    const sh = shuffleQ(it, n);
    const opts = sh.opts.map((o, i) =>
      `<li class="opt${String.fromCharCode(65 + i) === sh.ans ? " right" : ""}"><b>${String.fromCharCode(65 + i)}</b> ${prose(o)}</li>`).join("");
    return `<details class="qa qa-mcq">
      <summary><span class="qnum">${num(n)}</span>${prose(it.q)}</summary>
      <ol class="opts">${opts}</ol>
      <div class="qa-a"><span class="qa-label">الإجابة ${esc(sh.ans)}${it.why ? " — ليه" : ""}</span>${it.why ? `<p>${prose(it.why)}</p>` : ""}</div>
    </details>`;
  }).join("");

  const blankHTML = groups.blank.map((it) => {
    n++;
    return `<details class="qa qa-blank">
      <summary><span class="qnum">${num(n)}</span>${prose(it.q)}</summary>
      <div class="qa-a"><span class="qa-label">الإجابة</span><p>${prose(it.a)}</p>${it.why ? `<p class="why">${prose(it.why)}</p>` : ""}</div>
    </details>`;
  }).join("");

  const designHTML = groups.design.map((it) => {
    n++;
    return `<div class="design-q">
      <div class="design-head"><span class="qnum">${num(n)}</span><h3>${prose(it.q)}</h3>${it.marks ? `<span class="marks">${esc(it.marks)}</span>` : ""}</div>
      ${it.prompt ? `<p>${prose(it.prompt)}</p>` : ""}
      ${(it.parts || []).length ? `<ol class="design-parts">${it.parts.map((p2) => `<li>${prose(p2)}</li>`).join("")}</ol>` : ""}
      <details class="qa"><summary><span class="qnum">نموذج</span>الإجابة النموذجية</summary>
        <div class="qa-a">${(it.model || []).map((m) => `<p>${prose(m)}</p>`).join("")}</div>
      </details>
    </div>`;
  }).join("");

  const openHTML = groups.open.map((it) => {
    n++;
    return `<details class="qa">
      <summary><span class="qnum">${num(n)}</span>${prose(it.q)}</summary>
      <div class="qa-a"><span class="qa-label">الإجابة</span><p>${prose(it.a)}</p></div>
    </details>`;
  }).join("");

  const block = (title, body, hint) => body ? `<div class="q-block"><h3 class="q-sub">${title}</h3>${hint ? `<p class="q-hint">${hint}</p>` : ""}${body}</div>` : "";

  return `<section class="questions" id="questions">
    <div class="q-head">
      <span class="kicker">اختبر نفسك</span>
      <h2>أسئلة المحاضرة والإجابات</h2>
      <p>${prose(q.intro || "")}</p>
    </div>
    ${block("اختيار من متعدد", mcqHTML, "زي أسئلة بنك الأسئلة: أربع اختيارات وإجابة واحدة.")}
    ${block("أكمل الفراغ", blankHTML, "زي أسئلة الامتحان النصية.")}
    ${block("سؤال التصميم", designHTML, "زي سؤال الداشبورد في الامتحان: تصميم بأجزاء وإجابة نموذجية.")}
    ${block("أسئلة مفتوحة", openHTML, "")}
  </section>`;
}

function renderLecture(course, lec, data, qdata) {
  const idx = course.lectures.findIndex((l) => l.id === lec.id);
  const prev = course.lectures[idx - 1];
  const next = course.lectures[idx + 1];

  let toc = data.parts.map((p) => `<a href="#${p.id}"><b>${esc(p.range || "")}</b>${esc(p.title_ar)}</a>`).join("");
  if (qdata && qdata.questions && qdata.questions.length) toc += `<a href="#questions"><b>؟</b>أسئلة المحاضرة</a>`;

  const parts = data.parts.map((p) => `
    <section class="part" id="${p.id}">
      <div class="part-head">
        ${p.range ? `<span class="range">شرائح ${esc(p.range)}</span>` : ""}
        <h2>${esc(p.title_ar)}</h2>
      </div>
      ${p.summary_ar ? `<div class="part-sum"><p>${prose(p.summary_ar)}</p></div>` : ""}
      ${galleryHTML(p.range)}
      ${p.slides.map(renderSlide).join("")}
    </section>`).join("");

  const pager = (l, kind) => l ? `
    <a href="lecture.html?id=${l.id}">
      <span class="k">${kind === "prev" ? "المحاضرة السابقة" : "المحاضرة التالية"}</span>
      <span class="t">${esc(l.title_ar)}${l.status !== "published" ? " · لسه مش جاهزة" : ""}</span>
    </a>` : `<span></span>`;

  document.title = `المحاضرة ${num(data.n)}: ${data.title_ar} — DSAI 203`;

  return `
  <section class="lec-hero">
    <div class="wrap lec-hero-in">
      <div class="crumbs">
        <a href="index.html">DSAI 203</a> <span>/</span>
        <a href="index.html#lectures">المحاضرات</a> <span>/</span>
        <span>المحاضرة ${num(data.n)} من ${num(course.lectures.filter((l) => l.kind !== "intro").length)}</span>
      </div>
      <h1>${esc(data.title_ar)}</h1>
      <div class="en-title">${esc(data.title_en || "")}</div>
      <p class="lede">${esc(data.subtitle_ar || "")}</p>
      ${data.film ? `<div class="film-hero">
        <div class="film-badge">فيلم المحاضرة · شوفها الأول</div>
        <div class="film-wrap">
          <video class="film-video" controls preload="metadata" playsinline poster="${esc(data.film_poster || "")}" src="${esc(data.film)}"></video>
          <button class="film-play" type="button" aria-label="شغّل الفيلم"><span>▶</span> شغّل الفيلم</button>
        </div>
        <div class="film-foot">
          <span>المحاضرة كاملة بالصوت، فصل ورا فصل — كل فصل بيقف على رقم شفته بيتغيّر، وبعده غلطة شائعة، وبعده وقفة.</span>
          <a class="btn btn-ghost" href="${esc(data.film)}" download>نزّل الفيلم (MP4)</a>
        </div>
      </div>` : ""}
      <div class="lec-meta">
        <span>${num(data.stats.slides)} شريحة</span><span class="sep">·</span>
        <span>${num(data.stats.parts)} أجزاء</span><span class="sep">·</span>
        <span>${num(data.stats.terms)} مصطلح</span><span class="sep">·</span>
        <span>حوالي ${num(data.stats.minutes)} دقيقة قراية</span>
      </div>
      <div class="hero-actions" style="margin-top:.4rem">
        <a class="btn btn-primary" href="#${data.parts[0].id}">ابدأ القراءة <span aria-hidden="true">←</span></a>
        ${data.pdf ? `<a class="btn btn-ghost" href="${esc(data.pdf)}" download>نزّل الـ PDF</a>` : ""}
      </div>
    </div>
  </section>



  <div class="wrap">
    <section class="outcomes">
      <h2>بعد المحاضرة دي هتعرف</h2>
      <ul>${(data.outcomes || []).map((o) => `<li><span>${prose(o)}</span></li>`).join("")}</ul>
    </section>
  </div>

  <div class="wrap">
    <nav class="toc" aria-label="أجزاء المحاضرة">${toc}</nav>
    ${parts}
    ${questionsHTML(qdata)}
    <div class="lec-end">
      ${data.pdf ? `<div class="pdf-card">
        <div>
          <strong>الملف الكامل للتحميل</strong>
          <span>${num(data.stats.slides)} شريحة مشروحة، والمصطلحات، وأسئلة المحاضرة محلولة — جاهز للطبع والتلخيص عليه.</span>
        </div>
        <a class="btn btn-ink" href="${esc(data.pdf)}" download>نزّل الـ PDF</a>
      </div>` : ""}
      <div class="pager">
        ${pager(prev, "prev")}
        ${pager(next, "next")}
      </div>
    </div>
  </div>`;
}

function wireFilm() {
  document.querySelectorAll(".film-wrap").forEach((wrap) => {
    const v = wrap.querySelector("video");
    const b = wrap.querySelector(".film-play");
    if (!v || !b) return;
    b.addEventListener("click", () => { v.play(); b.classList.add("is-hidden"); });
    v.addEventListener("play", () => b.classList.add("is-hidden"));
    v.addEventListener("pause", () => { if (v.currentTime === 0) b.classList.remove("is-hidden"); });
  });
}

function wireCopyButtons() {
  document.querySelectorAll(".copy").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const pre = btn.parentElement.querySelector("pre");
      try {
        await navigator.clipboard.writeText(pre.innerText);
        btn.textContent = "copied";
        setTimeout(() => { btn.textContent = "copy"; }, 1400);
      } catch (e) { btn.textContent = "copy failed"; }
    });
  });
}

async function main() {
  const id = idFromURL();
  FIGKEY = "L" + id;
  const [manifest, course, data, qdata] = await Promise.all([
    fetch("assets/img/manifest.json", { cache: "no-cache" }).then((r) => r.json()).catch(() => ({})),
    fetch("content/course.json", { cache: "no-cache" }).then((r) => r.json()),
    fetch(`content/lectures/${id}.json`, { cache: "no-cache" }).then((r) => {
      if (!r.ok) throw new Error("no lecture " + id);
      return r.json();
    }),
    fetch(`content/questions/${id}.json`, { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).catch(() => null),
  ]);
  MANIFEST = manifest || {};
  document.getElementById("app").innerHTML = renderLecture(course, { id }, data, qdata);
  wireCopyButtons();
  wireFilm();
}

main().catch((e) => {
  console.error(e);
  document.getElementById("app").innerHTML =
    '<div class="wrap"><div class="soon"><h1>المحاضرة دي لسه مش جاهزة</h1><p>الشرح بتاعها بيتكتب دلوقتي. المحاضرات الجاهزة موجودة على <a href="index.html#lectures" style="text-decoration:underline">الصفحة الرئيسية</a>.</p></div></div>';
});
