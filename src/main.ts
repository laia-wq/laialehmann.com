import '@fontsource/cormorant-garamond/latin-500.css';
import '@fontsource/cormorant-garamond/latin-500-italic.css';
import '@fontsource-variable/inter/index.css';
import '@fontsource/space-grotesk/latin-400.css';
import '@fontsource/space-grotesk/latin-500.css';
import './styles.css';
import { person, projects } from './content/projects';
import { Panel, projectBody } from './ui/panel';
import { Pages } from './ui/pages';
import { drawSignature, rewriteSignature } from './ui/signature';
import { RoomView } from './ui/room';
import { WindowView, zoomAt, loadZoomIndex, quadsFor, type WindowSpec } from './ui/windowview';

type Mode = 'scene' | '2d';

let reason = '';

function chooseMode(): Mode {
  const q = new URLSearchParams(location.search).get('mode');
  if (q === '2d') { reason = 'You asked for the simple version.'; return '2d'; }
  return 'scene';
}

const app = document.getElementById('app')!;

function renderIndex(): string {
  return `
    <section class="index" aria-labelledby="index-title">
      <header class="index-head">
        <h1 id="index-title" class="index-name">${person.name}</h1>
        <p class="index-role">${person.role}</p>
        <p class="index-intro">${person.intro}</p>
      </header>
      <ol class="index-list">
        ${projects.map((p) => `<li class="index-item"><article>${projectBody(p, 3)}</article></li>`).join('')}
      </ol>
    </section>`;
}

function boot2D() {
  document.documentElement.dataset.mode = '2d';
  const note = reason
    ? `<p class="mode-note">Showing the simple version. ${reason}<a href="?">Show the canal scene</a></p>`
    : '';
  app.innerHTML = `<main id="content">${note}${renderIndex()}</main>`;
}


/** Rooms in the canal scene and the projects each one holds (rooms open later). */
const ROOMS: { room: string; where: string; ids: string[] }[] = [
  { room: 'Squirrels & Seeds', where: 'the corner shop', ids: ['squirrels-and-seeds'] },
  { room: 'Lilies', where: 'the greenhouse, the blue-shuttered house', ids: ['lily-and-rain', 'lily-and-fire'] },
  { room: 'API & WatIf', where: 'upstairs, the corner shop', ids: ['watif'] },
  { room: 'Pipe-exploring robots', where: 'the blue house', ids: ['pipe-swarm'] },
  { room: 'The workshop', where: 'the tall brick house', ids: ['brita-robot'] },
  { room: 'Design teams', where: 'the tall brick house', ids: ['wrl', 'warg', 'medtechresolve'] },
  { room: 'Community', where: 'the bakery', ids: ['community', 'wusa'] },
  { room: 'Where it all started', where: 'the houseboat', ids: ['forest-loss', 'physics-engine', 'signwise'] },
];

const escHtml = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

function updatedLabel() {
  const d = new Date(__BUILD_DATE__);
  return `${String(d.getMonth() + 1).padStart(2, '0')}/${String(d.getFullYear()).slice(2)}`;
}

const ICONS = {
  // a lit arched window: what the projects are
  projects: '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M9 27V14a7 7 0 0 1 14 0v13z" fill="#ffc77a" opacity="0.9"/><path d="M9 27V14a7 7 0 0 1 14 0v13zM16 7v20M9 17h14" fill="none" stroke="#e7cc9c" stroke-width="1.6" stroke-linejoin="round"/></svg>',
  // an old cameo portrait in an oval frame: who I am
  profile: '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="12" r="5" fill="none" stroke="#e7cc9c" stroke-width="1.7"/><path d="M7 27c1-5.2 4.6-8 9-8s8 2.8 9 8" fill="none" stroke="#e7cc9c" stroke-width="1.7" stroke-linecap="round"/></svg>',
  // a street lantern, glowing or dark
  lights: '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="13.5" r="10" fill="var(--halo, #ffd08a)" opacity="0.14"/><path d="M16 5.5a7.5 7.5 0 0 0-4.4 13.6c.8.6 1.2 1.4 1.2 2.4v.5h6.4v-.5c0-1 .4-1.8 1.2-2.4A7.5 7.5 0 0 0 16 5.5z" fill="var(--bulb, #ffd08a)" stroke="#e7cc9c" stroke-width="1.4" stroke-linejoin="round"/><path d="M13 25h6M14 28h4" stroke="#e7cc9c" stroke-width="1.6" stroke-linecap="round"/></svg>',
};

async function copyText(t: string) {
  try { await navigator.clipboard.writeText(t); return true; } catch { /* fall through */ }
  const ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  let ok = false; try { ok = document.execCommand('copy'); } catch { ok = false; }
  ta.remove(); return ok;
}
document.addEventListener('click', async (e) => {
  const b = (e.target as HTMLElement).closest('.copy-email') as HTMLButtonElement | null;
  if (!b) return;
  e.preventDefault(); e.stopPropagation();
  const ok = await copyText(b.dataset.email || '');
  const tip = b.querySelector('.copy-tip') as HTMLElement;
  tip.textContent = ok ? 'Copied' : (b.dataset.email || '');
  b.classList.add('is-copied');
  clearTimeout(Number(b.dataset.t || 0));
  b.dataset.t = String(window.setTimeout(() => { b.classList.remove('is-copied'); tip.textContent = ''; }, 1800));
});

async function bootScene() {
  document.documentElement.dataset.mode = 'scene';
  // email copies the address (no mail app opens); the others open in a new tab
  const links = person.contact.map((l) => l.href.startsWith('mailto:')
    ? `<button type="button" class="copy-email" data-email="${escHtml(l.href.slice(7))}" aria-label="Copy email address">${escHtml(l.label)}<span class="copy-tip" role="status" aria-live="polite"></span></button>`
    : `<a href="${escHtml(l.href)}" target="_blank" rel="noopener">${escHtml(l.label)}</a>`).join('');
  app.innerHTML = `
    <header class="canal-top">
      <div class="sig-block">
        <div class="sig" role="img" aria-label="${escHtml(person.name)}"><svg class="sig-canvas" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"></svg></div>
        <p class="sig-sub">${escHtml(person.tagLeft)} · university of waterloo</p>
      </div>
      <nav class="top-links" aria-label="Contact">${links}</nav>
    </header>
    <main id="content" tabindex="-1">
      <h1 class="visually-hidden">${escHtml(person.name)}, ${escHtml(person.role)}</h1>
      <div class="canal-stage" id="stage"></div>
      <div class="invite">
        <p class="invite-line">${escHtml(person.invite)}</p>
      </div>
      <nav class="dock" aria-label="Sections">
        <button type="button" data-open="projects">${ICONS.projects}<span>projects</span></button>
        <button type="button" data-open="about">${ICONS.profile}<span>profile</span></button>
        <button type="button" class="lights" aria-pressed="true">${ICONS.lights}<span>lights</span></button>
      </nav>
      <p class="updated">last updated ${updatedLabel()}</p>
      <p class="canal-label" aria-hidden="true"></p>
      <p class="live visually-hidden" aria-live="polite"></p>
    </main>`;
  const stage = document.getElementById('stage')!;
  const label = app.querySelector('.canal-label') as HTMLElement;
  const live = app.querySelector('.live') as HTMLElement;
  const panel = new Panel(app.querySelector('main')!);
  panel.onClose = () => panel.close();

  const pages = new Pages(app.querySelector('main')!, ROOMS, links);
  app.querySelectorAll<HTMLButtonElement>('[data-open]').forEach((b) => b.addEventListener('click', () => {
    location.hash = b.dataset.open === 'about' ? '#profile' : '#projects';
  }));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && panel.isOpen) panel.close(); });

  const sigCanvas = app.querySelector('.sig-canvas') as SVGSVGElement;
  const firstVisit = (() => { try { return localStorage.getItem('canal-lights-seen') !== '1'; } catch { return true; } })();
  const sigWidth = () => Math.min(320, Math.max(190, innerWidth * 0.2));
  drawSignature(sigCanvas, { color: '#efe3cf', animate: firstVisit && !matchMedia('(prefers-reduced-motion: reduce)').matches, width: sigWidth() });
  addEventListener('resize', () => drawSignature(sigCanvas, { color: '#efe3cf', animate: false, width: sigWidth() }));
  // hovering the name writes it out again (it isn't a link: clicking does nothing)
  (sigCanvas.closest('.sig') as HTMLElement | null)?.addEventListener('pointerenter', () => rewriteSignature(sigCanvas, { color: '#efe3cf', width: sigWidth() }));
  const { CanalScene } = await import('./canal/scene');
  stage.addEventListener('pointermove', (e) => { label.style.transform = `translate(${e.clientX + 14}px, ${e.clientY + 12}px)`; });
  // windows you can look into: found by where the pointer is on the street image
  const zoomQuads = loadZoomIndex();
  const streetUV = (x: number, y: number) => {
    const c = stage.querySelector('.canal-canvas') as HTMLElement | null;
    if (!c) return null;
    const r = c.getBoundingClientRect();
    return [(x - r.left) / r.width, (y - r.top) / r.height] as const;
  };
  let pointed: WindowSpec | null = null;
  stage.addEventListener('pointermove', (e) => {
    if (windowView.isOpen) return;
    const uv = streetUV(e.clientX, e.clientY);
    const z = uv ? zoomAt(uv[0], uv[1]) : null;
    if (z === pointed) return;
    pointed = z;
    if (z) { WindowView.prefetch(z.id); label.textContent = z.label; label.classList.add('is-on'); }
    else label.classList.remove('is-on');      // only while over a window you can open
    stage.style.cursor = z ? 'pointer' : '';
  });
  stage.addEventListener('pointerleave', () => { pointed = null; label.classList.remove('is-on'); stage.style.cursor = ''; });
  const openZoom = (win: WindowSpec) => {
    label.classList.remove('is-on');
    app.classList.add('is-looking');
    const canvas = stage.querySelector('.canal-canvas') as HTMLElement;
    windowView.open(win, canvas.getBoundingClientRect()).catch(() => { app.classList.remove('is-looking'); windowView.close(); location.hash = '#projects'; });
    live.textContent = win.panes.length > 1 ? `${win.label}. Pick a window.` : `Looking in at ${win.label}.`;
  };
  // a click on a window opens its zoom before the street's own click sees it
  stage.addEventListener('click', (e) => {
    if (windowView.isOpen) return;
    const uv = streetUV(e.clientX, e.clientY);
    const z = uv ? zoomAt(uv[0], uv[1]) : null;
    if (z) { e.stopPropagation(); e.preventDefault(); openZoom(z); }
  }, true);
  const scene = new CanalScene(stage, {
    onLayout() {    },
  });
  const roomView = new RoomView(app);
  const windowView = new WindowView(app, stage);
  windowView.onClose = () => app.classList.remove('is-looking');
  // the close-up covers the street once it has arrived: stop drawing the street
  // underneath, which keeps scrolling the write-up smooth
  new MutationObserver(() => syncPaused())
    .observe(windowView.el, { attributes: true, attributeFilter: ['class'] });
  windowView.streetView = (v) => scene.setView(v);
  // a full page covers the street: hide its chrome and stop drawing it
  // the page's own open/closed signal (isOpen stays true while it fades out, which left the street paused)
  let paging = pages.isOpen;
  const syncPaused = () => { scene.paused = paging || windowView.el.classList.contains('is-there'); };
  pages.onChange = (open) => { paging = open; app.classList.toggle('is-paging', open); syncPaused(); };
  pages.onLook = (w) => setTimeout(() => openZoom(w), 330);
  if (pages.isOpen) { app.classList.add('is-paging'); syncPaused(); }
  // fetch the window's zoom frames once the street has settled, so a click moves at once
  const idle = (cb: () => void) => ('requestIdleCallback' in window ? (window as any).requestIdleCallback(cb, { timeout: 8000 }) : setTimeout(cb, 4000));
  setTimeout(() => idle(() => WindowView.prefetch('shop')), 3500);
  roomView.onClose = () => app.classList.remove('is-entering');
  const lightsBtn = app.querySelector('.lights') as HTMLButtonElement;
  lightsBtn.addEventListener('click', () => {
    const on = !scene.lightsOn;
    scene.setLights(on);
    lightsBtn.setAttribute('aria-pressed', String(on));
    live.textContent = on ? 'Lights on.' : 'Lights off.';
  });
  await scene.ready;
  // the boat's glass isn't in the rendered glass mask, so its window shapes are always added
  scene.setHighlights((await zoomQuads).flat(), quadsFor('firsts'));
  if (new URLSearchParams(location.search).has('debug')) (window as unknown as { __scene: unknown }).__scene = scene;
}

if (chooseMode() === 'scene') bootScene().catch((err) => { console.error(err); reason = `The scene hit an error: ${String(err?.message ?? err)}`; boot2D(); });
else boot2D();
