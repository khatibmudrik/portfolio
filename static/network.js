const canvas = document.getElementById("network");
const ctx = canvas.getContext("2d");
let w, h, dots;

function resize() {
  w = canvas.width = innerWidth;
  h = canvas.height = innerHeight;
  const count = Math.min(80, Math.floor((w * h) / 18000));
  dots = Array.from({ length: count }, () => ({
    x: Math.random() * w,
    y: Math.random() * h,
    vx: (Math.random() - 0.5) * 0.4,
    vy: (Math.random() - 0.5) * 0.4,
  }));
}

function draw() {
  ctx.clearRect(0, 0, w, h);
  for (const d of dots) {
    d.x += d.vx;
    d.y += d.vy;
    if (d.x < 0 || d.x > w) d.vx *= -1;
    if (d.y < 0 || d.y > h) d.vy *= -1;
    ctx.beginPath();
    ctx.arc(d.x, d.y, 1.8, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(34, 211, 238, 0.8)";
    ctx.fill();
  }
  for (let i = 0; i < dots.length; i++) {
    for (let j = i + 1; j < dots.length; j++) {
      const dist = Math.hypot(dots[i].x - dots[j].x, dots[i].y - dots[j].y);
      if (dist < 140) {
        ctx.strokeStyle = `rgba(34, 211, 238, ${0.18 * (1 - dist / 140)})`;
        ctx.beginPath();
        ctx.moveTo(dots[i].x, dots[i].y);
        ctx.lineTo(dots[j].x, dots[j].y);
        ctx.stroke();
      }
    }
  }
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    requestAnimationFrame(draw);
  }
}

addEventListener("resize", resize);
resize();
draw();