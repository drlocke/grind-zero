// Everything on the page that moves: film, display, layers, colours. The flasher itself is app.js and does not need this file.
const $ = (id) => document.getElementById(id);
const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
const inView = (el, f, margin = "0px") => new IntersectionObserver((e) => f(e[e.length - 1].isIntersecting), { rootMargin: margin }).observe(el);

// ---- film: plays while it is visible, unless somebody stopped it
{
  const film = $("film"), button = $("film-toggle");
  let wanted = !still;
  const label = () => { button.textContent = film.paused ? "Play film" : "Pause film"; };
  film.addEventListener("play", label); film.addEventListener("pause", label);
  button.addEventListener("click", () => { wanted = film.paused; wanted ? film.play() : film.pause(); });
  inView(film, (on) => { if (on && wanted) film.play().catch(() => {}); else film.pause(); });
}

// ---- display: frames of the firmware (firmware/host/record.cpp), drawn dot by dot
const SCENES = [
  ["shot", "Shot", "Cup on, the machine tares. The timer starts with the first drops, and at the end the scale sums up the shot. Shown three times as fast."],
  ["boot", "Start", "The bean rolls the name onto the display. The scale is ready right after it."],
  ["beans", "Dose", "Dose mode: weigh the beans in the cup, lift it off, and the scale keeps the dose and shows what to aim for."],
  ["timer", "Timer", "Tap the bean to start and stop the timer by hand."],
  ["menu", "Menu", "Hold both keys for the menu. T goes on, the bean changes."],
  ["sleep", "Sleep", "Hold the bean to switch off. The picture collapses like on an old television."],
];
{
  const canvas = $("screen"), g = canvas.getContext("2d"), P = canvas.width / 128;
  let clips = null, scene = 0, frame = -1, start = 0, held = null, visible = false, stopped = still;
  const draw = (b) => {
    g.fillStyle = "#020303"; g.fillRect(0, 0, canvas.width, canvas.height);
    for (const on of [0, 1]) {
      g.fillStyle = on ? "#dff1ff" : "#0c0e11"; g.beginPath();
      for (let y = 0; y < 32; y++) for (let x = 0; x < 128; x++) if (((b[x + (y >> 3) * 128] >> (y & 7)) & 1) === on) g.rect(x * P, y * P, P - 1, P - 1);
      g.fill();
    }
  };
  const unpack = ({ t, f }) => {
    const raw = Uint8Array.from(atob(f), (c) => c.charCodeAt(0)), frames = [];
    for (let i = 0; i < t.length - 1; i++) { const b = raw.slice(i * 512, i * 512 + 512); if (i) for (let k = 0; k < 512; k++) b[k] ^= frames[i - 1][k]; frames.push(b); }
    return { t, frames };
  };
  const show = (n) => {
    scene = (n + SCENES.length) % SCENES.length; frame = -1; start = performance.now(); if (held !== null) held = 0;
    [...$("scenes").children].forEach((b, i) => b.setAttribute("aria-pressed", i === scene));
    $("scene-text").textContent = SCENES[scene][2];
    if (held !== null) paint(0);
  };
  const paint = (ms) => {
    const { t, frames } = clips[SCENES[scene][0]]; let i = Math.max(frame, 0);
    while (i < frames.length - 1 && t[i + 1] <= ms) i++;
    if (i !== frame) draw(frames[frame = i]);
    $("flow").style.transform = `scaleX(${Math.min(1, ms / t[t.length - 1])})`;
    return ms >= t[t.length - 1];
  };
  const tick = (now) => {
    if (!visible || held !== null) return;
    if (paint(now - start)) show(scene + 1);
    requestAnimationFrame(tick);
  };
  const resume = () => { if (held === null) return; start = performance.now() - held; held = null; requestAnimationFrame(tick); };
  const hold = () => { if (held === null) held = performance.now() - start; };
  SCENES.forEach(([, name], i) => {
    const b = Object.assign(document.createElement("button"), { type: "button", textContent: name });
    b.addEventListener("click", () => { if (!clips) return; show(i); stopped = false; resume(); });
    $("scenes").append(b);
  });
  $("key-t").addEventListener("click", () => clips && show(scene + 1));
  $("key-bean").addEventListener("click", () => { if (!clips) return; stopped = held === null; stopped ? hold() : resume(); });
  held = 0;
  inView(canvas, async (on) => {
    visible = on;
    if (on && !clips) {
      const data = await (await fetch("media/display.json")).json();
      clips = Object.fromEntries(Object.entries(data).map(([k, v]) => [k, unpack(v)]));
      show(0);
    }
    if (!clips) return;
    if (visible && !stopped) resume(); else hold();
  }, "200px");
}

// ---- layers: the pictures are parallel views, so moving them up is exactly what lifting the parts would look like
{
  const stage = $("stage"), section = $("inside"), imgs = [...stage.querySelectorAll("img")], items = [...$("layers").children];
  const VIEW = 128, SIN = Math.sin(58 * Math.PI / 180);          // height of a picture in mm and the camera angle, see render_models.py
  const place = (e) => imgs.forEach((im) => { im.style.transform = `translateY(${-e * im.dataset.up * SIN / VIEW * 100}%)`; });
  const ease = (x) => x * x * (3 - 2 * x);
  if (still) place(1);
  else {
    let queued = false;
    const update = () => {
      queued = false;
      const r = section.getBoundingClientRect(), k = -r.top / (r.height - innerHeight);
      place(ease(Math.min(1, Math.max(0, (k - 0.05) / 0.55))));
    };
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(update); } }, { passive: true });
    addEventListener("resize", update); update();
  }
  const pick = (n) => {
    stage.classList.toggle("pick", Boolean(n));
    [...imgs, ...items].forEach((x) => x.classList.toggle("on", x.dataset.n === n));
  };
  items.forEach((li) => { li.addEventListener("pointerenter", () => pick(li.dataset.n)); li.addEventListener("pointerleave", () => pick(null)); });
}

// ---- colours
{
  const SCHEMES = [["copper", "Black and copper", "#161617", "#111112", "#d07a45"], ["stealth", "Stealth", "#161718", "#101112", "#f4f2ec"], ["espresso", "Espresso and crema", "#211a17", "#452a1d", "#f2d6a4"],
    ["white", "Barista white", "#f4f1ea", "#141516", "#f6f3ec"], ["green", "Racing green", "#1b1e1d", "#123f30", "#f3ead4"], ["blue", "Workshop blue", "#2f3338", "#24557a", "#f7f7f5"]];
  const shots = $("shots");
  let current = shots.querySelector("img"), asked = "copper";
  for (const [id, name, shell, bezel, text] of SCHEMES) {
    const l = document.createElement("label"), input = Object.assign(document.createElement("input"), { type: "radio", name: "scheme", value: id, checked: id === "copper" });
    const chip = Object.assign(document.createElement("span"), { className: "chip" }), strip = document.createElement("i");
    chip.style.background = shell; strip.style.background = bezel; strip.style.setProperty("--c", text); chip.append(strip);
    l.append(input, chip, name); $("swatches").append(l);
    input.addEventListener("change", async () => {
      asked = id;
      const next = Object.assign(new Image(), { src: `media/scheme_${id}.webp`, alt: `Scale in the colours ${name.toLowerCase()}`, width: 1200, height: 930 });
      await next.decode().catch(() => {});
      if (asked !== id) return;
      next.style.opacity = 0; shots.append(next); next.getBoundingClientRect();
      const old = current; current = next; next.style.opacity = 1; old.style.opacity = 0; setTimeout(() => old.remove(), 700);
    });
  }
}
