const T = {
  en: {
    tagline: 'ask the handbook in your own words',
    h1: "Ask it like you'd ask a person.",
    ph: 'what is the fine for an overdue book?',
    go: 'Ask', answer: 'The handbook says', also: 'Also close',
    nothing: 'Nothing in the handbook matches that.',
    nothing2: 'It only knows the 37 entries listed on the right. It would rather say nothing than guess.',
    numbers: 'What it scores', top1s: 'of 40 hand-written questions land on the right entry first try',
    top3s: 'right entry in the top three', entries: 'entries in the handbook',
    fine: 'Plain keyword ranking, no model download and no API. Every miss is a vocabulary gap, not a ranking one.',
    knows: 'What it knows', match: 'match',
    chips: ['when does the library close?', 'can I bring my phone to the exam?', 'how do I get an absence excused?', 'I forgot my portal password']
  },
  ar: {
    tagline: 'اسأل دليل الطالب بكلامك',
    h1: 'اسأل زي ما بتسأل حد.',
    ph: 'غرامة الكتاب المتأخر كام؟',
    go: 'اسأل', answer: 'الدليل بيقول', also: 'قريب كمان',
    nothing: 'مفيش حاجة في الدليل مطابقة للسؤال ده.',
    nothing2: 'بيعرف الـ٣٧ موضوع اللي على اليمين بس. وبيفضّل ميقولش حاجة على إنه يخمّن.',
    numbers: 'نتايج القياس', top1s: 'من ٤٠ سؤال مكتوب يوصل للموضوع الصح من أول مرة',
    top3s: 'الموضوع الصح ضمن أول تلاتة', entries: 'موضوع في الدليل',
    fine: 'ترتيب بالكلمات المفتاحية، من غير أي موديل أو API. كل غلطة سببها كلمة مش موجودة، مش ترتيب غلط.',
    knows: 'بيعرف إيه', match: 'تطابق',
    chips: ['المكتبة بتقفل امتى؟', 'أقدر أدخل الموبايل الامتحان؟', 'أعمل إيه عشان غيابي يتعذر؟', 'نسيت باسورد البوابة']
  }
};

const state = { lang: 'en', titles: [] };
const $ = (s) => document.querySelector(s);

function paint() {
  const t = T[state.lang];
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
  document.querySelectorAll('[data-i]').forEach((el) => { const v = t[el.dataset.i]; if (typeof v === 'string') el.textContent = v; });
  $('#q').placeholder = t.ph;
  $('#en').classList.toggle('on', state.lang === 'en');
  $('#ar').classList.toggle('on', state.lang === 'ar');
  $('#chips').innerHTML = t.chips.map((c) => `<button type="button">${c}</button>`).join('');
  $('#chips').querySelectorAll('button').forEach((b) => b.addEventListener('click', () => { $('#q').value = b.textContent; ask(); }));
  $('#titles').innerHTML = state.titles.map((x) => `<li>${state.lang === 'ar' && x.title_ar ? x.title_ar : x.title}</li>`).join('');
  if (last) render(last);
}

let last = null;

function render(data) {
  const t = T[state.lang];
  const found = data.hits.length > 0;
  $('#answer').hidden = !found;
  $('#also').hidden = !found || data.hits.length < 2;
  $('#none').hidden = found;
  if (!found) return;
  const top = data.hits[0];
  const ar = state.lang === 'ar';
  $('#title').textContent = ar && top.title_ar ? top.title_ar : top.title;
  $('#text').textContent = ar && top.text_ar ? top.text_ar : top.text;
  $('#conf').textContent = `${t.match} ${(top.share * 100).toFixed(0)}%`;
  $('#alist').innerHTML = data.hits.slice(1).map((h) => {
    const name = ar && h.title_ar ? h.title_ar : h.title;
    return `<li><span>${name}</span><b>${(h.share * 100).toFixed(0)}%</b></li>`;
  }).join('');
}

async function ask() {
  const q = $('#q').value.trim();
  if (!q) return;
  const res = await fetch('/api/ask', {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q })
  });
  last = await res.json();
  render(last);
}

async function meta() {
  const res = await fetch('/api/meta');
  const data = await res.json();
  state.titles = data.titles;
  $('#top1').textContent = data.results.top1_pct.toFixed(1);
  $('#top3').textContent = data.results.top3_pct.toFixed(1) + '%';
  $('#entries').textContent = data.results.entries;
  paint();
  $('#q').value = T[state.lang].chips[0];
  ask();
}

$('#en').addEventListener('click', () => { state.lang = 'en'; paint(); });
$('#ar').addEventListener('click', () => { state.lang = 'ar'; paint(); });
$('#form').addEventListener('submit', (e) => { e.preventDefault(); ask(); });

meta();
