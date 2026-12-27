(() => {
  const strip = document.querySelector('.pixel-trail');
  if (!strip) return;
  const canvas = strip.querySelector('canvas');
  const globe = strip.querySelector('img');
  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const colors = ['#0c963c', '#20e75a', '#cb97fe', '#ff9cde', '#90d7ff', '#13c749'];
  const rows = 8;
  const duration = 3200;
  const trail = [];
  let width, height, columns, radius;
  let visible = false;
  let elapsed = 0;
  let frame = 0;
  let lastTime = 0;
  let pointer = null;
  let direction = 1;
  let tilt = 0;
  let x, y;

  // Keep the same wave and resting point at different screen widths.
  function flight(progress) {
    const u = 0.75 * (1 - (1 - progress) ** 1.45);
    return [u * width - radius * (1 - progress) ** 2,
            height * (0.5 - 0.24 * Math.sin(u * 9 - 0.25))];
  }

  // Interpolate fast pointer jumps so the trail remains continuous.
  function trace(fromX, fromY) {
    const steps = Math.max(1, Math.ceil(Math.hypot(
      (x - fromX) / width * columns, (y - fromY) / height * rows
    )));
    for (let i = 1; i <= steps; i++) {
      stamp(fromX + (x - fromX) * i / steps, fromY + (y - fromY) * i / steps);
    }
  }

  function stamp(px, py) {
    const col = Math.floor(px / width * columns);
    const row = Math.floor(py / height * rows);
    if (col < 0 || col >= columns) return;
    if (trail[0]?.col === col && trail[0].row === row) return;
    trail.unshift({ col, row });
    if (trail.length > Math.ceil(columns * 0.5) + 4) trail.pop();
  }

  function draw() {
    const light = document.documentElement.dataset.theme === 'light';
    const cell = width / columns;
    const band = height / rows;
    ctx.clearRect(0, 0, width, height);
    for (let col = 0; col < columns; col++) {
      for (let row = 0; row < rows; row++) {
        const left = Math.round(col * cell);
        const top = Math.round(row * band);
        const w = Math.round((col + 1) * cell) - left;
        const h = Math.round((row + 1) * band) - top;
        // Stable speckles, so the background doesn't flicker as the globe moves.
        const seed = (col * 73 + row * 47 + col * row * 29) % 101;
        if (seed < 37) {
          ctx.fillStyle = light ? '#98b0a4' : '#829dc5';
          ctx.globalAlpha = 0.035 + seed / 185;
          ctx.fillRect(left, top, w, h);
        }
        const age = trail.findIndex(p => p.col === col &&
          Math.abs(p.row - row) <= (seed % 3 === 0 ? 2 : 1));
        if (age < 0 || (seed + row) % 3 === 1) continue;
        ctx.globalAlpha = Math.min(1, (trail.length - age) / 3);
        const tint = (col * 7 + row * 5 + Math.floor(seed / 4)) % 8;
        if (tint >= colors.length) {
          const wash = ctx.createLinearGradient(left, top, left + w * 0.4, top + h);
          wash.addColorStop(0, tint === 6 ? '#edaebe' : '#ccb7ff');
          wash.addColorStop(1, tint === 6 ? '#a4ec96' : '#ffb8ce');
          ctx.fillStyle = wash;
        } else {
          ctx.fillStyle = colors[tint];
        }
        ctx.fillRect(left, top, w, h);
      }
    }
    ctx.globalAlpha = 1;
    globe.style.transform = `translate(${x - radius}px, ${y - radius}px) rotate(${tilt}rad) scaleX(${direction})`;
  }

  function tick(now) {
    frame = 0;
    const dt = lastTime ? Math.min(100, now - lastTime) : 16;
    lastTime = now;
    const oldX = x;
    const oldY = y;
    if (pointer) {
      const ease = 1 - Math.exp(-dt / 150);
      x += (pointer.x - x) * ease;
      y += (pointer.y - y) * ease;
    } else if (elapsed < duration) {
      elapsed = Math.min(duration, elapsed + dt);
      [x, y] = flight(elapsed / duration);
    }
    const dx = x - oldX;
    const dy = y - oldY;
    if (Math.abs(dx) > 0.1) direction = Math.sign(dx);
    const angle = Math.atan2(dy, Math.abs(dx) + 1) * direction * 0.65;
    tilt += (angle - tilt) * (1 - Math.exp(-dt / 100));
    trace(oldX, oldY);
    draw();
    if (elapsed < duration || Math.hypot(dx, dy) > 0.05 || Math.abs(tilt) > 0.005) {
      frame = requestAnimationFrame(tick);
    }
  }

  function start() {
    if (!visible || reduced.matches || frame) return;
    lastTime = 0;
    frame = requestAnimationFrame(tick);
  }

  function reset() {
    cancelAnimationFrame(frame);
    frame = 0;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    radius = globe.clientWidth / 2;
    columns = Math.max(12, Math.round(width / 40));
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    direction = 1;
    tilt = 0;
    pointer = null;
    trail.length = 0;
    elapsed = reduced.matches ? duration : 0;
    // Paint the finished trail immediately for reduced motion.
    [x, y] = flight(0);
    if (reduced.matches) {
      for (let i = 1; i <= columns * 3; i++) {
        [x, y] = flight(i / (columns * 3));
        stamp(x, y);
      }
    }
    draw();
    start();
  }

  function follow(event) {
    if (reduced.matches) return;
    const rect = canvas.getBoundingClientRect();
    const inset = radius;
    pointer = {
      x: Math.max(inset, Math.min(width - inset, event.clientX - rect.left)),
      y: Math.max(inset, Math.min(height - inset, event.clientY - rect.top)),
    };
    elapsed = duration;
    start();
  }

  strip.addEventListener('pointermove', follow);
  strip.addEventListener('pointerdown', follow);
  reduced.addEventListener('change', reset);
  window.addEventListener('alanwhy:theme', draw);
  strip.hidden = false;
  reset();
  new ResizeObserver(() => {
    if (width !== canvas.clientWidth || height !== canvas.clientHeight) reset();
  }).observe(canvas);
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (visible) {
      start();
    } else {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }).observe(strip);
})();
