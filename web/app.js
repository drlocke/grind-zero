// Board, key and version selection for the flasher. versions.json and the manifests are written by build_site.py.
const $ = (id) => document.getElementById(id);
const NOTES = {
  supermini: "Switch the battery off or unplug it before you connect USB: on this board the cell is connected to the same line as USB. " +
    "Two tested SuperMini HW-747 could not be found by a GaggiMate display.",
};
// where the keys T (tare) and P (timer, power; under the bean) are soldered: standard, swapped
const KEYS = {
  board_c: ["T on J7 (PWR), bean on J6 (TARE), as in the build guide", "T on J6 (TARE), bean on J7 (PWR), as printed on the board"],
  supermini: ["T on GPIO4, bean on GPIO3", "T on GPIO3, bean on GPIO4"],
};
KEYS.xiao = KEYS.supermini;
const board = () => document.querySelector("input[name=board]:checked").value;
const swapped = () => document.querySelector("input[name=keys]:checked").value;
let versions = [];

function update() {
  const v = versions.find((x) => x.version === $("version").value);
  const b = board(), build = b + swapped();
  [$("keys-guide").textContent, $("keys-swapped").textContent] = KEYS[b];
  $("board-note").textContent = NOTES[b] ?? "";
  $("board-note").hidden = !NOTES[b];
  $("oled").textContent = v ? v.version : "-.-.-";
  const note = $("version-note"), manual = $("manual");
  note.replaceChildren(); manual.replaceChildren();
  const ok = Boolean(v && v.boards.includes(build));
  $("go").disabled = !ok;
  if (!v) return;
  if (v.beta) note.append(Object.assign(document.createElement("b"), { textContent: "Beta. " }),
    "Not yet confirmed on a real scale. ");
  if (!ok) { note.append(v.boards.includes(b) ? "This version does not exist with swapped keys. Choose a newer one." : "This version does not exist for the chosen board."); return; }
  note.append(`Released ${v.date}. `, link("What is new", v.link));
  $("install").setAttribute("manifest", `firmware/${v.version}/${build}/manifest.json`);
  manual.append("Without a browser: download ", code(`grind-zero-${v.version}-${build}.zip`), " from ", link("the release", v.link), " and use the esptool command in FLASH.txt.");
}
const code = (text) => Object.assign(document.createElement("code"), { textContent: text });
const link = (text, href) => Object.assign(document.createElement("a"), { textContent: text, href });

async function load() {
  const select = $("version");
  try {
    const r = await fetch("versions.json", { cache: "no-cache" });
    if (!r.ok) throw new Error(r.status);
    versions = await r.json();
  } catch {
    select.replaceChildren(new Option("Not available"));
    $("version-note").textContent = "The list of versions could not be loaded. Reload the page.";
    return;
  }
  if (!versions.length) {
    select.replaceChildren(new Option("No version yet"));
    $("version-note").textContent = "There is no release yet.";
    return;
  }
  // default: the newest finished version, or the newest beta while there is no finished one
  const latest = versions.find((v) => !v.beta) ?? versions[0];
  select.replaceChildren(...versions.map((v) =>
    new Option(`${v.version}${v === latest ? " (latest)" : ""}${v.beta ? " – beta" : ""}`, v.version, v === latest, v === latest)));
  select.disabled = false;
  update();
}
$("form").addEventListener("change", update);
$("form").addEventListener("submit", (e) => e.preventDefault());
load();
