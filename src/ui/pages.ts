import { person, projects, statusLabel, type Project } from '../content/projects';
import { projectBody } from './panel';
import { enhanceMedia } from './media';
import { WINDOWS, type WindowSpec } from './windowview';

/** Full-page sections over the street: #projects, #projects/<id>, #profile.
 *  The street stays behind them; closing (or the browser's back button)
 *  returns to it. */

const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

export interface Group { room: string; where: string; ids: string[] }

const windowFor = (id: string): WindowSpec | null => WINDOWS.find((w) => w.panes.some((p) => p.project === id)) ?? null;

export class Pages {
  readonly el: HTMLElement;
  private body: HTMLElement;
  private returnFocus: HTMLElement | null = null;
  /** asked to look in at a project's window on the street */
  onLook: (w: WindowSpec) => void = () => {};
  onChange: (open: boolean) => void = () => {};

  constructor(host: HTMLElement, private groups: Group[], private links: string) {
    this.el = document.createElement('section');
    this.el.className = 'page';
    this.el.setAttribute('role', 'dialog');
    this.el.setAttribute('aria-modal', 'true');
    this.el.hidden = true;
    this.el.innerHTML = `
      <header class="page-bar">
        <a class="page-home" href="#">← the street</a>
        <nav class="page-tabs" aria-label="Sections">
          <a href="#projects" data-tab="projects">Projects</a>
          <a href="#profile" data-tab="profile">Profile</a>
        </nav>
      </header>
      <div class="page-body"></div>`;
    this.body = this.el.querySelector('.page-body')!;
    host.appendChild(this.el);
    this.el.addEventListener('click', (e) => {
      const look = (e.target as HTMLElement).closest('[data-look]') as HTMLElement | null;
      if (look) {
        const w = WINDOWS.find((x) => x.id === look.dataset.look);
        if (w) { history.replaceState(null, '', location.pathname + location.search); this.hide(); this.onLook(w); }
      }
    });
    addEventListener('hashchange', () => this.route());
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Escape' || this.el.hidden) return;
      const h = location.hash;
      location.hash = h.startsWith('#projects/') ? '#projects' : '';
    });
    this.route();
  }

  get isOpen() { return !this.el.hidden; }

  private route() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (h === 'projects') this.show(() => this.renderList(), 'projects');
    else if (h.startsWith('projects/')) {
      const p = projects.find((x) => x.id === h.slice(9));
      if (p) this.show(() => this.renderProject(p), 'projects');
      else location.hash = '#projects';
    } else if (h === 'profile') this.show(() => this.renderProfile(), 'profile');
    else this.hide();
  }

  private show(render: () => void, tab: string) {
    const wasOpen = this.isOpen;
    if (!wasOpen) this.returnFocus = document.activeElement as HTMLElement | null;
    render();
    this.el.querySelectorAll<HTMLElement>('[data-tab]').forEach((a) => a.setAttribute('aria-current', String(a.dataset.tab === tab)));
    this.el.hidden = false;
    this.el.scrollTop = 0;
    requestAnimationFrame(() => {
      this.el.classList.add('is-open');
      (this.body.querySelector('[data-focus]') as HTMLElement | null)?.focus({ preventScroll: true });
    });
    if (!wasOpen) this.onChange(true);
  }

  hide() {
    if (!this.isOpen) return;
    this.el.classList.remove('is-open');
    const done = () => { if (!this.el.classList.contains('is-open')) this.el.hidden = true; };
    matchMedia('(prefers-reduced-motion: reduce)').matches ? done() : setTimeout(done, 320);
    this.returnFocus?.focus?.({ preventScroll: true });
    this.returnFocus = null;
    this.onChange(false);
  }

  private card(p: Project) {
    const stack = (p.stack ?? []).slice(0, 4).map((s) => `<li>${esc(s)}</li>`).join('');
    const cover = p.cover?.src ?? `./projects/covers/${p.id}.webp`;
    return `<li><a class="pcard" href="#projects/${esc(p.id)}">
      <span class="pcard-cover"><img src="${esc(cover)}" alt="" loading="lazy" decoding="async"></span>
      <span class="pcard-status pcard-status--${p.status}">${esc(statusLabel[p.status])}</span>
      <strong class="pcard-title">${esc(p.title)}</strong>
      <span class="pcard-summary">${esc(p.summary)}</span>
      ${stack ? `<ul class="pcard-stack">${stack}</ul>` : ''}
      <span class="pcard-more" aria-hidden="true">Read →</span>
    </a></li>`;
  }

  private renderList() {
    const seen = new Set<string>();
    const groups = this.groups.map((g) => ({ ...g, ps: g.ids.map((id) => projects.find((p) => p.id === id)).filter((p): p is Project => !!p) }));
    groups.forEach((g) => g.ps.forEach((p) => seen.add(p.id)));
    const rest = projects.filter((p) => !seen.has(p.id));
    if (rest.length) groups.push({ room: 'Elsewhere on the street', where: '', ids: [], ps: rest });
    this.body.innerHTML = `
      <div class="page-wrap">
        <header class="page-head">
          <h2 class="page-title" tabindex="-1" data-focus>${projects.length} projects</h2>
        </header>
        <ul class="pgrid pgrid-all">${groups.flatMap((g) => g.ps).map((p) => this.card(p)).join('')}</ul>
      </div>`;
  }

  private renderProject(p: Project) {
    const i = projects.indexOf(p);
    const prev = projects[(i - 1 + projects.length) % projects.length];
    const next = projects[(i + 1) % projects.length];
    const w = windowFor(p.id);
    this.body.innerHTML = `
      <article class="page-wrap page-article" aria-labelledby="p-title-${esc(p.id)}">
        <nav class="article-top">
          <a class="article-back" href="#projects">← All projects</a>
          ${w ? `<button type="button" class="article-look" data-look="${esc(w.id)}">Look in its window</button>` : ''}
        </nav>
        <div class="article-body">${projectBody(p, 2)}</div>
        <nav class="article-nav" aria-label="More projects">
          <a href="#projects/${esc(prev.id)}"><span>Previous</span>${esc(prev.title)}</a>
          <a href="#projects/${esc(next.id)}"><span>Next</span>${esc(next.title)}</a>
        </nav>
      </article>`;
    (this.body.querySelector('.p-title') as HTMLElement | null)?.setAttribute('data-focus', '');
    enhanceMedia(this.body);
  }

  private renderProfile() {
    const facts: [string, string][] = [
      ['Studying', 'Honours Systems Design Engineering<br><span>University of Waterloo · 2026–2031</span>'],
      ['Awards', person.scholarships.map(esc).join('<br>')],
      ['Speaks', person.spoken.map(esc).join('<br>')],
      ['Builds with', person.languages.map((l) => `<span class="chip">${esc(l)}</span>`).join('')],
    ];
    const built = projects.filter((p) => p.status === 'shipped').length;
    const teams = projects.filter((p) => p.status === 'team').length;
    this.body.innerHTML = `
      <div class="page-wrap profile">
        <figure class="profile-photo">
          <img src="./profile/photo.jpg" alt="${esc(person.name)}" width="615" height="912" decoding="async">
        </figure>
        <div class="profile-text">
          <h2 class="page-title" tabindex="-1" data-focus>About me</h2>
          <p class="profile-intro">Moving around my entire childhood, I learned to quickly adapt and that the best outcomes always come with some risk and novelty. This is why I love building things, there's always something new to try.</p>
          <ul class="profile-counts">
            <li><strong>${projects.length}</strong><span>projects on the street</span></li>
            <li><strong>${built}</strong><span>built and shipped</span></li>
            <li><strong>${teams}</strong><span>design teams</span></li>
          </ul>
          <dl class="profile-facts">${facts.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
          <p class="profile-contact">Contact me, I love questions</p>
          <div class="profile-links">${this.links}</div>
          <a class="profile-cta" href="#projects">See the projects →</a>
        </div>
      </div>`;
  }
}
