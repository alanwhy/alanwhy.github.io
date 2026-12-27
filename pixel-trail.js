(() => {
  const background = document.querySelector('.pixel-trail');
  if (!background) return;
  const grid = background.querySelector('.pixel-grid').getContext('2d');
  const ctx = background.querySelector('.pixel-path').getContext('2d');
  const globe = background.querySelector('img');
  if (!ctx || !grid) return;

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const colors = ['#0c963c', '#20e75a', '#cb97fe', '#ff9cde', '#90d7ff', '#13c749'];
  const duration = 3600;
  const trail = [];
  let width, height, columns, rows, radius, endX, endY;
  let elapsed = 0;
  let frame = 0;
  let lastTime = 0;
  let pointer = null;
  let direction = 1;
  let tilt = 0;
  let x, y;

  // Sweep across the viewport, then settle in the margin beside the content.
  function flight(progress) {
    const u = 1 - (1 - progress) ** 1.45;
    const amplitude = Math.min(height * 0.32, width * 0.32);
    const arc = amplitude * Math.sin(2 * Math.PI * u) * (1 - u) ** 1.6;
    return [u * (endX + radius) - radius, endY - arc + 25 * Math.sin(5 * Math.PI * u)];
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
    if (col < 0 || col >= columns || row < 0 || row >= rows) return;
    if (trail[0]?.col === col && trail[0].row === row) return;
    trail.unshift({ col, row });
    if (trail.length > Math.ceil(Math.hypot(columns, rows) * 0.65)) trail.pop();
  }

  function tile(col, row) {
    const left = Math.round(col * width / columns);
    const top = Math.round(row * height / rows);
    const w = Math.round((col + 1) * width / columns) - left;
    const h = Math.round((row + 1) * height / rows) - top;
    return [left, top, w, h];
  }

  // The neutral tiles only change on resize or theme switch.
  function drawGrid() {
    const light = document.documentElement.dataset.theme === 'light';
    grid.clearRect(0, 0, width, height);
    grid.fillStyle = light ? '#98b0a4' : '#829dc5';
    for (let col = 0; col < columns; col++) {
      for (let row = 0; row < rows; row++) {
        const seed = Math.floor(101 * Math.abs(Math.sin(col * 12.9898 + row * 78.233) * 43758.5453 % 1));
        if (seed >= 37) continue;
        grid.globalAlpha = 0.025 + seed / 230;
        grid.fillRect(...tile(col, row));
      }
    }
  }

  function draw() {
    ctx.clearRect(0, 0, width, height);
    const painted = new Set();
    trail.forEach(({col, row}, age) => {
      ctx.globalAlpha = Math.min(1, (trail.length - age) / 6);
      for (let r = Math.max(0, row - 2); r <= Math.min(rows - 1, row + 2); r++) {
        const key = r * columns + col;
        if (painted.has(key)) continue;
        const seed = (col * 73 + r * 47 + col * r * 29) % 101;
        if (Math.abs(r - row) === 2 && seed % 3 !== 0) continue;
        if ((seed + r) % 3 === 1) continue;
        painted.add(key);
        const [left, top, w, h] = tile(col, r);
        const tint = (col * 7 + r * 5 + Math.floor(seed / 4)) % 8;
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
    });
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
    if (reduced.matches || frame) return;
    lastTime = 0;
    frame = requestAnimationFrame(tick);
  }

  function reset() {
    const finished = reduced.matches || elapsed === duration;
    cancelAnimationFrame(frame);
    frame = 0;
    width = background.clientWidth;
    height = background.clientHeight;
    radius = globe.clientWidth / 2;
    columns = Math.max(12, Math.round(width / 40));
    rows = Math.max(8, Math.round(height / (width < 600 ? 16 : 21)));
    // The tiles are pixel-aligned, so CSS resolution suffices even on Retina.
    for (const layer of [grid, ctx]) {
      layer.canvas.width = width;
      layer.canvas.height = height;
    }
    drawGrid();
    const hero = document.querySelector('.hero').getBoundingClientRect();
    const margin = width - hero.right;
    const narrow = margin < radius * 1.8;
    endX = narrow ? width * 0.79 : width - Math.min(margin / 2, width * 0.12);
    endY = Math.min(hero.bottom + window.scrollY + (narrow ? 26 : 4), height * 0.68);
    direction = 1;
    tilt = 0;
    pointer = null;
    trail.length = 0;
    elapsed = finished ? duration : 0;
    // Paint the finished trail immediately for reduced motion.
    [x, y] = flight(0);
    if (finished) {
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
    const inset = radius;
    pointer = {
      x: Math.max(inset, Math.min(width - inset, event.clientX)),
      y: Math.max(inset, Math.min(height - inset, event.clientY)),
    };
    elapsed = duration;
    start();
  }

  window.addEventListener('pointermove', follow, { passive: true });
  window.addEventListener('pointerdown', follow, { passive: true });
  reduced.addEventListener('change', reset);
  window.addEventListener('alanwhy:theme', drawGrid);
  reset();
  new ResizeObserver(() => {
    if (width !== background.clientWidth || height !== background.clientHeight) reset();
  }).observe(background);
})();
