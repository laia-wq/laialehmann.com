/** The project gallery under the street: cards in staggered columns of
 *  different widths, each column drifting at its own speed as you scroll,
 *  and every card rising into place the first time it comes into view. */

const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

export function mountGallery(host: HTMLElement) {
  const items = [...host.querySelectorAll<HTMLElement>('.gitem')];
  // the cards with pictures go first, so they land in the wider columns
  items.sort((a, b) => Number(b.dataset.h) - Number(a.dataset.h));
  const OFFSET = [0, 150, 60];       // where each column starts
  const SPEED = [0, -0.1, 0.07];     // how much faster/slower than the page each column moves
  let cols: HTMLElement[] = [];

  const layout = () => {
    const n = innerWidth < 640 ? 1 : innerWidth < 1000 ? 2 : 3;
    if (n === cols.length) return;
    host.innerHTML = '';
    host.dataset.cols = String(n);
    cols = Array.from({ length: n }, (_, i) => {
      const c = document.createElement('div');
      c.className = 'gcol';
      c.style.paddingTop = n > 1 ? `${OFFSET[i]}px` : '0';
      host.appendChild(c);
      return c;
    });
    // each card goes into the column that is shortest so far
    const h = cols.map((_, i) => (n > 1 ? OFFSET[i] : 0));
    items.forEach((el) => {
      const i = h.indexOf(Math.min(...h));
      cols[i].appendChild(el);
      h[i] += Number(el.dataset.h) + 24;
    });
    drift();
  };

  const drift = () => {
    if (cols.length < 2 || reduce()) { cols.forEach((c) => (c.style.transform = '')); return; }
    const top = host.getBoundingClientRect().top;
    cols.forEach((c, i) => (c.style.transform = `translate3d(0, ${((top - innerHeight) * SPEED[i]).toFixed(1)}px, 0)`));
  };

  // rise into place on first sight
  if (!reduce() && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px' });
    items.forEach((el) => { el.classList.add('will-rise'); io.observe(el); });
  }

  layout();
  addEventListener('resize', layout);
  return { drift };
}
