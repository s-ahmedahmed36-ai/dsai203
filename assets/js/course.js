/* DSAI 203 — course hub renderer.
   كل حاجة في الصفحة دي بتيجي من content/course.json.
   عشان تضيف محاضرة: حط content/lectures/NN.json وضيف سطر واحد في course.json */

const AR_DIGITS = ["٠", "١", "٢", "٣", "٤", "٥", "٦", "٧", "٨", "٩"];
const toArNum = (n) => String(n).replace(/\d/g, (d) => AR_DIGITS[+d]);
const num = (n) => toArNum(n);
const pad2 = (n) => toArNum(String(n).padStart(2, "0"));

async function loadJSON(path) {
  const res = await fetch(path, { cache: "no-cache" });
  if (!res.ok) throw new Error("failed to load " + path);
  return res.json();
}

function lectureCard(lec) {
  const published = lec.status === "published";
  const intro = lec.kind === "intro";
  const el = document.createElement(published ? "a" : "div");
  el.className = "lec " + (published ? "is-open" : "is-soon");
  if (published) el.href = "lecture.html?id=" + lec.id;

  const pill = published
    ? '<span class="pill pill-open">الشرح كامل</span>'
    : '<span class="pill pill-soon">بيتكتب</span>';

  const body = published
    ? `<p>${lec.summary_ar || ""}</p>
       <div class="lec-foot"><span>${lec.meta || ""}</span>
       <span class="lec-open-link">افتح المحاضرة <span aria-hidden="true" class="arw">←</span></span></div>`
    : `<p class="soon-line">الشرح وملف الـ PDF بينزلوا هنا بنفس شكل المحاضرة الأولى.</p>`;

  el.innerHTML = `
    <div class="lec-top">
      <span class="lec-num${intro ? " lec-num-intro" : ""}">${intro ? "مقدمة" : pad2(lec.n)}</span>
      ${pill}
    </div>
    <h3>${lec.title_ar}</h3>
    ${lec.title_en ? `<div class="en">${lec.title_en}</div>` : ""}
    ${body}`;
  return el;
}

async function renderHub() {
  const course = await loadJSON("content/course.json");
  const grid = document.getElementById("lectureGrid");
  grid.innerHTML = "";
  course.lectures.forEach((lec) => grid.appendChild(lectureCard(lec)));

  const published = course.lectures.filter((l) => l.status === "published");
  let slides = 0;
  for (const lec of published) {
    if (!lec.file) continue;
    try {
      const data = await loadJSON(lec.file);
      slides += (data.stats && data.stats.slides) || 0;
    } catch (e) { /* ملف ناقص ما يكسرش الصفحة */ }
  }
  const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = v; };
  set("statReady", num(published.length));
  set("statSlides", num(slides));
  set("statPdf", num(published.filter((l) => l.pdf).length));
}

renderHub().catch((e) => {
  console.error(e);
  const grid = document.getElementById("lectureGrid");
  if (grid) grid.innerHTML = "<p>المحاضرات مش راضية تحمّل. حدّث الصفحة.</p>";
});
