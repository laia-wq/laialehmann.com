/** Pictures and clips in a write-up.
 *  - Clips (short muted mp4s standing in for GIFs) play only while on screen,
 *    and never on their own when the visitor asks for reduced motion: then
 *    they show their poster with controls.
 *  - Any picture or clip opens larger on click, with arrows through the
 *    others in the same write-up. Esc, the backdrop or × closes it. */

const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

let seen: IntersectionObserver | null = null;
function watch(v: HTMLVideoElement) {
  if (reduced()) { v.controls = true; v.preload = 'metadata'; return; }
  seen ??= new IntersectionObserver((es) => es.forEach((e) => {
    const el = e.target as HTMLVideoElement;
    if (e.isIntersecting) el.play().catch(() => {}); else el.pause();
  }), { threshold: 0.35 });
  seen.observe(v);
}

let box: HTMLElement | null = null;
let items: HTMLElement[] = [];
let at = 0;
let back: HTMLElement | null = null;

function show(k: number) {
  if (!box) return;
  at = (k + items.length) % items.length;
  const src = items[at];
  const stage = box.querySelector('.lb-stage') as HTMLElement;
  const img = src.querySelector('img');
  const vid = src.querySelector('video');
  stage.innerHTML = '';
  if (img) {
    const big = document.createElement('img');
    big.src = img.currentSrc || img.src; big.alt = img.alt;
    stage.append(big);
  } else if (vid) {
    const big = document.createElement('video');
    big.src = vid.querySelector('source')?.src ?? vid.currentSrc; big.poster = vid.poster;
    big.muted = true; big.loop = true; big.playsInline = true; big.controls = true;
    big.setAttribute('aria-label', vid.getAttribute('aria-label') ?? '');
    if (!reduced()) big.autoplay = true;
    stage.append(big);
  }
  const cap = src.closest('figure')?.querySelector('figcaption')?.textContent ?? '';
  (box.querySelector('.lb-cap') as HTMLElement).textContent = cap;
  (box.querySelector('.lb-count') as HTMLElement).textContent = items.length > 1 ? `${at + 1} / ${items.length}` : '';
  box.classList.toggle('lb--one', items.length < 2);
}

function close() {
  if (!box) return;
  box.remove(); box = null;
  window.removeEventListener('keydown', onKey, true);
  back?.focus({ preventScroll: true }); back = null;
}

function onKey(e: KeyboardEvent) {
  if (!box) return;
  if (e.key === 'Escape') { e.stopImmediatePropagation(); e.preventDefault(); close(); }
  else if (e.key === 'ArrowRight') { e.stopImmediatePropagation(); show(at + 1); }
  else if (e.key === 'ArrowLeft') { e.stopImmediatePropagation(); show(at - 1); }
  else if (e.key === 'Tab') {
    // keep focus inside the viewer
    const f = [...box.querySelectorAll<HTMLElement>('button:not([hidden]), video')].filter((x) => x.offsetParent);
    if (!f.length) return;
    const i = f.indexOf(document.activeElement as HTMLElement);
    const n = e.shiftKey ? (i <= 0 ? f.length - 1 : i - 1) : (i + 1) % f.length;
    e.preventDefault(); f[n].focus();
  }
}

function open(list: HTMLElement[], k: number, from: HTMLElement) {
  close();
  items = list; back = from;
  box = document.createElement('div');
  box.className = 'lb';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'Picture viewer');
  box.innerHTML = `
    <button type="button" class="lb-close" aria-label="Close">×</button>
    <button type="button" class="lb-prev" aria-label="Previous">‹</button>
    <figure class="lb-fig"><div class="lb-stage"></div><figcaption><span class="lb-cap"></span><span class="lb-count"></span></figcaption></figure>
    <button type="button" class="lb-next" aria-label="Next">›</button>`;
  box.addEventListener('click', (e) => {
    const t = e.target as HTMLElement;
    if (t.closest('.lb-close')) close();
    else if (t.closest('.lb-prev')) show(at - 1);
    else if (t.closest('.lb-next')) show(at + 1);
    else if (!t.closest('.lb-stage img, .lb-stage video')) close();
    e.stopPropagation();
  });
  document.body.append(box);
  window.addEventListener('keydown', onKey, true);
  show(k);
  (box.querySelector('.lb-close') as HTMLElement).focus({ preventScroll: true });
}

/** Wire up the pictures and clips inside a freshly rendered write-up. */
export function enhanceMedia(root: HTMLElement) {
  root.querySelectorAll<HTMLVideoElement>('video.p-clip').forEach(watch);
  const zooms = [...root.querySelectorAll<HTMLElement>('.p-zoom')];
  zooms.forEach((z, k) => z.addEventListener('click', (e) => { e.stopPropagation(); open(zooms, k, z); }));
}
