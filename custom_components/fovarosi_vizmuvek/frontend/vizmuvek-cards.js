/**
 * Vízminőség kártyák a „Fővárosi Vízművek vízminőség” integrációhoz.
 * Külső függőség nélkül; az integráció automatikusan betölti.
 */
const VERSION = "1.0.0";
const DOMAIN = "fovarosi_vizmuvek";
const DEFAULT_ACCENT = [37, 125, 224];

/* ---------- Szótár ---------- */

const PARAMS = {
  kemenyseg: {
    name: "Összes keménység", short: "Keménység", icon: "mdi:water-opacity",
    desc: "Az oldott kalcium- és magnéziumsók mennyisége. Egészségügyi szempontból nem káros, de a keményebb víz erősebben vízkövesít.",
  },
  nitrat: {
    name: "Nitrát", short: "Nitrát", icon: "mdi:sprout",
    desc: "A nitrogén egyik oldott formája, jellemzően műtrágyázásból és szennyvízből kerülhet a vízbázisba.",
  },
  nitrit: {
    name: "Nitrit", short: "Nitrit", icon: "mdi:leaf",
    desc: "Ammóniumból vagy nitrátból keletkező nitrogénforma.",
  },
  ammonium: {
    name: "Ammónium", short: "Ammónium", icon: "mdi:molecule",
    desc: "Természetes eredetű is lehet, de szennyeződést is jelezhet.",
  },
  klor: {
    name: "Szabad aktív klór", short: "Aktív klór", icon: "mdi:shield-check",
    desc: "A fertőtlenítésből visszamaradó klór, amely a csőhálózatban is védi a vizet.",
  },
  olom: {
    name: "Ólom", short: "Ólom", icon: "mdi:pipe",
    desc: "Főként régi ólomcsövekből oldódhat ki, ezért az épület belső hálózata is befolyásolja. A határérték 2036-tól 5 µg/l.",
  },
  arzen: {
    name: "Arzén", short: "Arzén", icon: "mdi:flask",
    desc: "Többnyire földtani eredetű, a kőzetekből oldódik ki.",
  },
  kalcium: {
    name: "Kalcium", short: "Kalcium", icon: "mdi:bone",
    desc: "Ásványi anyag, a vízkeménység egyik összetevője.",
  },
  magnezium: {
    name: "Magnézium", short: "Magnézium", icon: "mdi:diamond-stone",
    desc: "Ásványi anyag, a vízkeménység másik összetevője.",
  },
  vezetokepesseg: {
    name: "Vezetőképesség (20 °C)", short: "Vezetőképesség", icon: "mdi:flash",
    desc: "Az összes oldott ásványi anyag mennyiségére utal.",
  },
};
const PARAM_KEYS = Object.keys(PARAMS);

const CATEGORIES = [
  { key: "nagyon_lagy", name: "Nagyon lágy", from: 0, to: 40 },
  { key: "lagy", name: "Lágy", from: 40, to: 80 },
  { key: "kozepesen_kemeny", name: "Közepesen kemény", from: 80, to: 180 },
  { key: "kemeny", name: "Kemény", from: 180, to: 300 },
  { key: "nagyon_kemeny", name: "Nagyon kemény", from: 300, to: 350 },
];
const HARDNESS_MAX = 350;

// Szorzók mg/l CaO-ról
const HARDNESS_UNITS = {
  cao: { label: "mg/l CaO", name: "Kalcium-oxid", factor: 1, digits: 0 },
  nk: { label: "nk°", name: "Német keménységi fok", factor: 0.1, digits: 1 },
  fh: { label: "fk°", name: "Francia keménységi fok", factor: 0.17848, digits: 1 },
  mmol: { label: "mmol/l", name: "Millimol literenként", factor: 0.017832, digits: 2 },
};

/* Sematikus térkép: [oszlop, sor, rövid felirat]. A Duna a 2. és 3. oszlop között folyik. */
const TILES = {
  dunabogdany: [1, 0, "Dunabog."], kisoroszi: [2, 0, "Kisoroszi"],
  pocsmegyer: [1, 1, "Pócsm."], szigetmonostor: [2, 1, "Szigetm."],
  budapest_iii_kerulet: [2, 2], budapest_iv_kerulet: [3, 2], budapest_xv_kerulet: [4, 2],
  budapest_ii_kerulet: [2, 3], budapest_xiii_kerulet: [3, 3], budapest_xiv_kerulet: [4, 3], budapest_xvi_kerulet: [5, 3],
  budakeszi: [0, 4, "Budakeszi"], budapest_xii_kerulet: [1, 4], budapest_i_kerulet: [2, 4],
  budapest_v_kerulet: [3, 4], budapest_vi_kerulet: [4, 4], budapest_vii_kerulet: [5, 4],
  biatorbagy: [0, 5, "Biatorb."], budaors: [1, 5, "Budaörs"], budapest_xi_kerulet: [2, 5],
  budapest_ix_kerulet: [3, 5], budapest_viii_kerulet: [4, 5], budapest_x_kerulet: [5, 5], budapest_xvii_kerulet: [6, 5],
  budapest_xxii_kerulet: [2, 6], budapest_xxi_kerulet: [3, 6], budapest_xx_kerulet: [4, 6],
  budapest_xix_kerulet: [5, 6], budapest_xviii_kerulet: [6, 6],
  halasztelek: [3, 7, "Halászt."], budapest_xxiii_kerulet: [4, 7],
  szazhalombatta: [2, 8, "Százhal."], tokol: [3, 8, "Tököl"], szigetszentmiklos: [4, 8, "Szigetszt."],
};

/* ---------- Segédfüggvények ---------- */

const esc = (text) =>
  String(text ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

const num = (value, digits) =>
  value.toLocaleString("hu-HU", digits === undefined
    ? { maximumFractionDigits: 3 }
    : { minimumFractionDigits: digits, maximumFractionDigits: digits });

const date = (iso) =>
  new Date(iso.length === 10 ? `${iso}T12:00:00` : iso)
    .toLocaleDateString("hu-HU", { year: "numeric", month: "short", day: "numeric" });

const mix = (a, b, t) => a.map((channel, i) => Math.round(channel + (b[i] - channel) * t));
const css = (rgb) => `rgb(${rgb.join(",")})`;
const luminance = (rgb) => {
  const [r, g, b] = rgb.map((c) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
/** Fehér vagy majdnem fekete, amelyik az adott háttéren jobban olvasható. */
const inkOn = (rgb) => {
  const l = luminance(rgb);
  return 1.05 / (l + 0.05) >= (l + 0.05) / 0.053 ? "#fff" : "#0b0b0b";
};

const categoryOf = (area) => CATEGORIES.find((c) => c.key === area.hardness_category);

/* ---------- Közös adatforrás ---------- */

const store = {
  data: null,
  cards: new Set(),
  connection: null,

  attach(hass) {
    if (this.connection === hass.connection) return;
    this.connection = hass.connection;
    this.connection.addEventListener("ready", () => this.subscribe());
    this.subscribe();
  },

  async subscribe() {
    clearTimeout(this.timer);
    try {
      await this.connection.subscribeMessage(
        (data) => this.publish(data),
        { type: `${DOMAIN}/subscribe` },
        { resubscribe: false },
      );
    } catch (err) {
      // A Home Assistant indulásakor a parancs még hiányozhat.
      if (!this.data) this.publish({ status: "unavailable" });
      this.timer = setTimeout(() => this.subscribe(), 5000);
    }
  },

  publish(data) {
    this.data = data;
    this.cards.forEach((card) => card.dataChanged());
  },
};

/* ---------- Közös stílus ---------- */

const STYLE = `
:host { display: block; height: 100%; container-type: inline-size; }
* { box-sizing: border-box; }
ha-card {
  height: 100%; padding: 16px; display: flex; flex-direction: column; gap: 14px;
  color: var(--primary-text-color); overflow: hidden; position: relative;
  --ink: var(--primary-text-color); --ink2: var(--secondary-text-color);
  --line: var(--divider-color); --track: color-mix(in srgb, var(--accent) 20%, transparent);
  --good: #0aac23; --bad: #dc3c3d;
}
ha-card.melyviz {
  background: radial-gradient(120% 90% at 100% 0%, var(--accent) 0%, transparent 60%), linear-gradient(170deg, var(--deep1), var(--deep2));
  border: none; --ink: #fff; --ink2: rgba(255,255,255,.76); --line: rgba(255,255,255,.18);
  --track: rgba(255,255,255,.2); --good: #6fe083; --bad: #ff9c9c; color: #fff;
}
ha-card.pasztell { background: color-mix(in srgb, var(--accent) 11%, var(--ha-card-background, var(--card-background-color, #fff))); border-color: transparent; }
ha-card.uveg { background: color-mix(in srgb, var(--ha-card-background, var(--card-background-color, #fff)) 55%, transparent); backdrop-filter: blur(14px); -webkit-backdrop-filter: blur(14px); }
ha-card.atlatszo { background: none; border: none; box-shadow: none; padding: 4px; }
button, select { font: inherit; color: inherit; }
button { background: none; border: 0; padding: 0; text-align: inherit; cursor: pointer; }
button:focus-visible, select:focus-visible, a:focus-visible, g:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 6px; }
.melyviz button:focus-visible, .melyviz select:focus-visible { outline-color: #fff; }
header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px 12px; }
h2 { margin: 0; font-size: 1.15rem; line-height: 1.3; font-weight: 500; min-width: 0; }
h2 small { display: block; font-size: .85rem; font-weight: 400; color: var(--ink2); }
.pick { position: relative; max-width: 100%; }
.pick select {
  appearance: none; -webkit-appearance: none; max-width: 100%; min-height: 36px; padding: 6px 32px 6px 12px;
  border: 1px solid var(--line); border-radius: 10px; background: color-mix(in srgb, var(--accent) 8%, transparent); text-overflow: ellipsis;
}
.melyviz .pick select { background: rgba(255,255,255,.12); }
.pick option, .pick optgroup { color: #191919; background: #fff; }
.pick ha-icon { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); pointer-events: none; --mdc-icon-size: 18px; color: var(--ink2); }
footer { margin-top: auto; font-size: .75rem; line-height: 1.4; color: var(--ink2); }
footer a { color: inherit; }
.warn { display: flex; gap: 6px; align-items: center; margin-bottom: 4px; }
.warn ha-icon, .state ha-icon { --mdc-icon-size: 16px; flex: none; }
.msg { display: flex; gap: 12px; align-items: center; color: var(--ink2); line-height: 1.45; }
.msg ha-icon { color: var(--accent); --mdc-icon-size: 28px; flex: none; }
.state { display: inline-flex; gap: 6px; align-items: center; font-size: .85rem; color: var(--ink2); }
.ok ha-icon { color: var(--good); } .nok ha-icon { color: var(--bad); }
.meter { display: block; height: 6px; border-radius: 3px; background: var(--track); overflow: hidden; }
.meter i { display: block; height: 100%; min-width: 3px; border-radius: 3px; background: var(--fill); }
.meter.over i { background: var(--bad); }
.unit { font-size: .8em; color: var(--ink2); font-weight: 400; }

.hero { display: flex; align-items: center; gap: 18px; }
.hero svg { width: 78px; flex: none; }
.hero .big { font-size: 2.6rem; line-height: 1.05; font-weight: 600; }
.hero .big .unit { font-size: 1rem; }
.hero .label, .hero .cat { color: var(--ink2); }
.hero .cat b { color: var(--ink); font-weight: 500; }
.wave { animation: wave 5s linear infinite; }
.static .wave { animation: none; }
@keyframes wave { to { transform: translateX(-100px); } }
@media (prefers-reduced-motion: reduce) { .wave { animation: none; } }
.tiles { display: grid; gap: 10px; grid-template-columns: repeat(var(--cols), minmax(0, 1fr)); }
@container (max-width: 400px) { .tiles.many { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.tile { display: flex; flex-direction: column; gap: 5px; padding: 11px 12px; border-radius: 12px; background: color-mix(in srgb, var(--accent) 9%, transparent); min-width: 0; }
.melyviz .tile { background: rgba(255,255,255,.1); }
.tile .n { font-size: .85rem; color: var(--ink2); display: flex; align-items: center; gap: 5px; min-width: 0; }
.tile .n span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tile .n ha-icon { --mdc-icon-size: 16px; flex: none; }
.tile .v { font-size: 1.25rem; font-weight: 600; line-height: 1.2; }
.tile .s { font-size: .75rem; color: var(--ink2); line-height: 1.3; }

.gauge { display: block; width: 100%; max-width: 360px; margin: 0 auto; }
.gauge text { fill: var(--ink2); font-size: 11px; }
.gauge .g-num { fill: var(--ink); font-size: 42px; font-weight: 600; }
.gauge .g-cat { fill: var(--ink); font-size: 15px; font-weight: 500; }
.scale { padding-top: 6px; }
.scale .bar { display: flex; gap: 2px; height: 14px; position: relative; }
.scale .bar span { display: block; height: 100%; }
.scale .bar span:first-child { border-radius: 7px 0 0 7px; } .scale .bar span:nth-child(5) { border-radius: 0 7px 7px 0; }
.scale .pin { position: absolute; top: -4px; width: 22px; height: 22px; margin-left: -11px; border-radius: 50%; background: var(--ink); border: 4px solid var(--surface); }
.scale .ticks { position: relative; height: 18px; margin-top: 6px; font-size: .75rem; color: var(--ink2); }
.scale .ticks span { position: absolute; transform: translateX(-50%); }
.scale .top { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
.scale .top b { font-size: 2rem; font-weight: 600; line-height: 1; }
.conv { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px 14px; margin: 0; }
.conv div { border-top: 1px solid var(--line); padding-top: 8px; }
.conv dt { font-size: .75rem; color: var(--ink2); } .conv dd { margin: 2px 0 0; font-weight: 500; }
.tip { margin: 0; font-size: .875rem; line-height: 1.5; color: var(--ink2); }

.rows { display: flex; flex-direction: column; }
.row { border-top: 1px solid var(--line); }
.row:first-child { border-top: 0; }
.row > button { width: 100%; display: grid; grid-template-columns: 24px minmax(0, 1fr) auto; gap: 4px 12px; align-items: center; padding: 10px 0; }
.row ha-icon { color: var(--fill); --mdc-icon-size: 20px; }
.row .val { font-weight: 600; white-space: nowrap; font-variant-numeric: tabular-nums; }
.row .meter, .row .lim { grid-column: 2 / -1; }
.row .lim { font-size: .75rem; color: var(--ink2); display: flex; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
.row .lim .bad { color: var(--bad); }
.row .more { padding: 0 0 12px 36px; font-size: .875rem; line-height: 1.5; color: var(--ink2); }
.row .more button { display: block; margin-top: 6px; color: var(--ink); text-decoration: underline; text-underline-offset: 3px; }
.compact .row > button { padding: 6px 0; }

.bars { position: relative; display: grid; grid-template-columns: max-content minmax(0, 1fr); gap: 0 10px; }
.bars .bl { grid-column: 1; font-size: .85rem; line-height: 26px; color: var(--ink2); white-space: nowrap; }
.bars .bt { grid-column: 2; display: flex; align-items: center; gap: 6px; height: 26px; width: 100%; }
.bars .bt i { display: block; height: 14px; border-radius: 0 4px 4px 0; background: var(--soft); min-width: 2px; flex: none; }
.bars .bt em { font-style: normal; font-size: .8rem; font-variant-numeric: tabular-nums; color: var(--ink2); white-space: nowrap; position: relative; z-index: 1; text-shadow: 0 0 3px var(--surface), 0 0 3px var(--surface), 0 0 5px var(--surface), 0 0 5px var(--surface); }
.tema .bars .bt em { background: var(--surface); padding: 0 3px; margin-left: -3px; }
.bars .hot { color: var(--ink); font-weight: 600; } .bars .hot i { background: var(--fill); } .bars .hot em { color: var(--ink); }
.bars button:hover i { filter: brightness(1.12); }
.bars .dim i { opacity: .55; }
.ref { grid-column: 2; position: relative; height: 18px; font-size: .75rem; color: var(--ink2); }
.ref span { position: absolute; white-space: nowrap; bottom: 2px; }
.refline { position: absolute; top: 0; bottom: 0; width: 0; border-left: 1.5px dashed var(--ink2); pointer-events: none; }
.reflayer { grid-column: 2; grid-row: 2 / var(--end); position: relative; pointer-events: none; }

.map { display: block; width: 100%; max-width: 520px; margin: 0 auto; }
.map g { cursor: pointer; }
.map text { text-anchor: middle; pointer-events: none; }
.map .t1 { font-size: 16px; font-weight: 600; } .map .t1.long { font-size: 11px; font-weight: 500; } .map .t2 { font-size: 11px; }
.map g:hover rect { filter: brightness(1.08); }
.map .river { fill: none; stroke: color-mix(in srgb, var(--accent) 26%, transparent); stroke-width: 13; stroke-linecap: round; }
.legend { display: flex; align-items: center; gap: 8px; font-size: .75rem; color: var(--ink2); }
.legend i { flex: 1; height: 8px; border-radius: 4px; }
.detail { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 4px 12px; padding: 10px 12px; border-radius: 12px; background: color-mix(in srgb, var(--accent) 9%, transparent); }
.melyviz .detail { background: rgba(255,255,255,.1); }
.detail b { font-weight: 600; }
.others { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: .85rem; }

.mini { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.mini .ico { width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; background: var(--track); color: var(--fill); flex: none; }
.mini .txt { flex: 1 1 165px; min-width: 0; line-height: 1.35; }
.mini .txt b { display: block; font-weight: 500; } .mini .txt span { font-size: .85rem; color: var(--ink2); }
.chips { display: flex; gap: 6px 14px; flex-wrap: wrap; }
.chips button { line-height: 1.25; } .chips small { display: block; font-size: .75rem; color: var(--ink2); }
.chips b { font-weight: 600; white-space: nowrap; }
ha-card.mini-card { padding: 12px 16px; gap: 8px; justify-content: center; }
.compact { gap: 10px; }
.compact .tile { padding: 8px 10px; gap: 3px; } .compact .tile .v { font-size: 1.05rem; } .compact .hero svg { width: 54px; } .compact .hero .big { font-size: 1.9rem; }
`;

/* ---------- Alaposztály ---------- */

const COMMON_DEFAULTS = {
  title: "", show_title: true, area: "auto", area_picker: true, sync: false,
  style: "tema", accent: DEFAULT_ACCENT, compact: false, show_footer: true, hardness_unit: "nk",
};

class VizCard extends HTMLElement {
  static defaults = {};
  static heading = "Vízminőség";

  static fullDefaults() {
    return { ...COMMON_DEFAULTS, ...this.defaults };
  }

  static getStubConfig() {
    return {};
  }

  static getConfigElement() {
    const editor = document.createElement("vizmuvek-card-editor");
    editor.cardClass = this;
    return editor;
  }

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card lang="hu"></ha-card>`;
    this.card = this.shadowRoot.querySelector("ha-card");
    this.card.addEventListener("click", (ev) => this.onClick(ev));
    this.card.addEventListener("change", (ev) => this.onChange(ev));
    this.card.addEventListener("keydown", (ev) => {
      if ((ev.key === "Enter" || ev.key === " ") && ev.target.closest("g[data-area]")) {
        ev.preventDefault();
        this.onClick(ev);
      }
    });
    this.onSync = (ev) => {
      if (this.config?.sync && ev.detail.source !== this) this.selectArea(ev.detail.area, false);
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Hiányzó beállítás");
    const list = (value, name) => {
      if (value !== undefined && !Array.isArray(value)) throw new Error(`A(z) „${name}” mezőnek listának kell lennie`);
    };
    list(config.parameters, "parameters");
    list(config.areas, "areas");
    const unknown = [...(config.parameters ?? []), ...(config.parameter ? [config.parameter] : [])]
      .find((key) => !PARAMS[key]);
    if (unknown) throw new Error(`Ismeretlen paraméter: ${unknown}`);
    this.config = { ...this.constructor.fullDefaults(), ...config };
    if (!HARDNESS_UNITS[this.config.hardness_unit]) throw new Error("Ismeretlen keménységi mértékegység");
    this.areaId = null;
    this.parameter = this.config.parameter;
    this.render();
  }

  set hass(hass) {
    const dark = hass.themes?.darkMode;
    const changed = !this._hass || dark !== this._dark;
    this._hass = hass;
    this._dark = dark;
    store.attach(hass);
    if (changed) this.render();
  }

  connectedCallback() {
    store.cards.add(this);
    window.addEventListener("vizmuvek-terulet", this.onSync);
    this.render();
  }

  disconnectedCallback() {
    store.cards.delete(this);
    window.removeEventListener("vizmuvek-terulet", this.onSync);
  }

  dataChanged() {
    this.render();
  }

  getCardSize() {
    return 5;
  }

  /* ----- Adatelérés ----- */

  get area() {
    const { areas, selected } = store.data;
    const id = this.areaId ?? (this.config.area === "auto" ? selected[0] ?? areas[0].id : this.config.area);
    return areas.find((area) => area.id === id);
  }

  /** Egy érték megjelenítésre kész alakja; null, ha az oldal nem közli. */
  read(area, key) {
    const item = area.values[key];
    if (!item) return null;
    const info = store.data.parameters[key];
    const unit = key === "kemenyseg" ? HARDNESS_UNITS[this.config.hardness_unit] : null;
    const show = (value) => (unit ? num(value * unit.factor, unit.digits) : num(value));
    const over = info.limit !== null && item.value > info.limit;
    const under = info.minimum !== null && item.value < info.minimum && !item.below;
    return {
      value: item.value, below: item.below, limit: info.limit, minimum: info.minimum,
      number: `${item.below ? "< " : ""}${show(item.value)}`,
      unit: unit ? unit.label : info.unit,
      limitText: info.limit === null ? null
        : info.minimum !== null ? `${show(info.minimum)}–${show(info.limit)}` : show(info.limit),
      ratio: info.limit === null ? null : item.value / info.limit,
      fails: over || under,
    };
  }

  format(key, value) {
    if (key === "kemenyseg") {
      const unit = HARDNESS_UNITS[this.config.hardness_unit];
      return num(value * unit.factor, unit.digits);
    }
    return num(value, value >= 100 || Number.isInteger(value) ? 0 : 1);
  }

  /** Egyszínű skála 0…1 között; sötét háttéren a kis értékek sötétednek. */
  ramp(t) {
    const accent = this.accent;
    const [low, high] = this.dark
      ? [mix(accent, [10, 20, 40], 0.45), mix(accent, [255, 255, 255], 0.62)]
      : [mix(accent, [255, 255, 255], 0.76), mix(accent, [8, 20, 48], 0.5)];
    return t < 0.5 ? mix(low, accent, t * 2) : mix(accent, high, (t - 0.5) * 2);
  }

  get dark() {
    return this.config.style === "melyviz" || Boolean(this._dark);
  }

  get accent() {
    const value = this.config.accent;
    return Array.isArray(value) && value.length === 3 ? value.map(Number) : DEFAULT_ACCENT;
  }

  /* ----- Események ----- */

  selectArea(id, announce = true) {
    if (!store.data?.areas?.some((area) => area.id === id)) return;
    this.areaId = id;
    this.render();
    if (announce && this.config.sync) {
      window.dispatchEvent(new CustomEvent("vizmuvek-terulet", { detail: { area: id, source: this } }));
    }
  }

  moreInfo(key) {
    const entityId = store.data.entities[this.area?.id]?.[key];
    if (!entityId) return false;
    this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId } }));
    return true;
  }

  onClick(ev) {
    const target = ev.target.closest("[data-area],[data-info]");
    if (!target) return;
    if (target.dataset.area) this.selectArea(target.dataset.area);
    else this.moreInfo(target.dataset.info);
  }

  onChange(ev) {
    if (ev.target.dataset.pick === "area") this.selectArea(ev.target.value);
    if (ev.target.dataset.pick === "parameter") {
      this.parameter = ev.target.value;
      this.render();
    }
  }

  /* ----- Megjelenítés ----- */

  render() {
    if (!this.config || !this._hass || !this.isConnected) return;
    const { style, compact, animate } = this.config;
    const accent = this.accent;
    this.card.className = [style, compact && "compact", animate === false && "static", this.constructor.cardClass]
      .filter(Boolean).join(" ");
    const vars = {
      "--accent": css(accent),
      "--fill": css(this.dark ? mix(accent, [255, 255, 255], style === "melyviz" ? 0.6 : 0.2) : accent),
      "--soft": css(this.dark ? mix(accent, [30, 34, 42], 0.45) : mix(accent, [255, 255, 255], 0.5)),
      "--deep1": css(mix(accent, [6, 22, 48], 0.62)),
      "--deep2": css(mix(accent, [4, 14, 32], 0.84)),
      "--surface": style === "melyviz" ? css(mix(accent, [4, 14, 32], 0.7)) : "var(--ha-card-background, var(--card-background-color, #fff))",
    };
    if (style === "melyviz") vars["--soft"] = "rgba(255,255,255,.34)";
    Object.entries(vars).forEach(([name, value]) => this.card.style.setProperty(name, value));

    const focus = this.shadowRoot.activeElement?.dataset;
    this.card.innerHTML = this.content();
    if (focus) {
      const same = Object.entries(focus).map(([k, v]) => `[data-${k}="${CSS.escape(v)}"]`).join("");
      if (same) this.card.querySelector(same)?.focus();
    }
  }

  content() {
    const message = (icon, text) => `<div class="msg"><ha-icon icon="${icon}"></ha-icon><span>${text}</span></div>`;
    const data = store.data;
    if (!data) return message("mdi:water-sync", "Vízminőségi adatok betöltése…");
    if (data.status === "not_configured") {
      return message("mdi:water-plus", "Előbb add hozzá a „Fővárosi Vízművek vízminőség” integrációt: Beállítások → Eszközök és szolgáltatások → Integráció hozzáadása.");
    }
    if (data.status !== "ok") {
      return message("mdi:water-off", "A vízminőségi adatok most nem érhetők el. A kártya magától frissül, amint az integráció elindul.");
    }
    if (!this.area) return message("mdi:map-marker-question", `Ismeretlen terület: ${esc(this.config.area)}. Válassz másikat a kártya szerkesztőjében.`);
    return `${this.header()}${this.body(this.area)}${this.footer()}`;
  }

  header(extra = "") {
    const { show_title, title, area_picker } = this.config;
    const picker = area_picker ? this.areaPicker() : "";
    if (!show_title && !picker && !extra) return "";
    const heading = title || this.constructor.heading;
    return `<header>${show_title
      ? `<h2>${esc(heading)}${area_picker ? "" : `<small>${esc(this.area.name)}</small>`}</h2>` : ""}${extra}${picker}</header>`;
  }

  areaPicker() {
    const group = (label, kind) => {
      const items = store.data.areas.filter((area) => area.kind === kind);
      return items.length ? `<optgroup label="${label}">${items.map((area) =>
        `<option value="${esc(area.id)}" ${area === this.area ? "selected" : ""}>${esc(area.name)}</option>`).join("")}</optgroup>` : "";
    };
    return `<span class="pick"><select data-pick="area" aria-label="Szolgáltatási terület">${group("Budapesti kerületek", "kerulet")}${group("Települések", "telepules")}</select><ha-icon icon="mdi:chevron-down"></ha-icon></span>`;
  }

  parameterPicker() {
    return `<span class="pick"><select data-pick="parameter" aria-label="Paraméter">${PARAM_KEYS.map((key) =>
      `<option value="${key}" ${key === this.parameter ? "selected" : ""}>${esc(PARAMS[key].name)}</option>`).join("")}</select><ha-icon icon="mdi:chevron-down"></ha-icon></span>`;
  }

  footer() {
    if (!this.config.show_footer) return "";
    const { details, stale, fetched_at, source_url } = store.data;
    const warning = stale
      ? `<div class="warn"><ha-icon icon="mdi:cloud-alert"></ha-icon><span>A vizmuvek.hu most nem érhető el, az adatok ekkoriak: ${date(fetched_at)}</span></div>` : "";
    const period = details.period_from
      ? `Időszaki átlag: ${date(details.period_from)} – ${date(details.period_to)}` : `Lekérdezve: ${date(fetched_at)}`;
    return `<footer>${warning}${period}<br>Forrás: <a href="${esc(details.pdf_url ?? source_url)}" target="_blank" rel="noreferrer">Fővárosi Vízművek</a></footer>`;
  }

  meter(item) {
    if (item.ratio === null) return "";
    return `<span class="meter ${item.fails ? "over" : ""}"><i style="width:${Math.min(100, item.ratio * 100)}%"></i></span>`;
  }

  limitNote(item) {
    if (item.below) return "Kimutatási határ alatt";
    if (item.limit === null) return "Határérték nélkül";
    if (item.fails) return "Határértéken kívül";
    if (item.minimum !== null) return "Előírt tartományban";
    return `A határérték ${num(Math.max(1, Math.round(item.ratio * 100)))}%-a`;
  }

  status(area) {
    const items = PARAM_KEYS.map((key) => this.read(area, key)).filter((item) => item && item.limit !== null);
    const bad = items.filter((item) => item.fails).length;
    return bad
      ? `<span class="state nok"><ha-icon icon="mdi:alert-circle"></ha-icon>${bad} érték határértéken kívül</span>`
      : `<span class="state ok"><ha-icon icon="mdi:check-circle"></ha-icon>Mind a ${items.length} határértékes paraméter megfelel</span>`;
  }

  hardness(area, unitKey) {
    const unit = HARDNESS_UNITS[unitKey];
    return { number: num(area.values.kemenyseg.value * unit.factor, unit.digits), unit: unit.label };
  }
}

/* ---------- 1. Áttekintés ---------- */

class OverviewCard extends VizCard {
  static heading = "Vízminőség";
  static defaults = {
    parameters: ["nitrat", "nitrit", "ammonium", "klor", "olom", "arzen"],
    columns: 3, show_hero: true, show_status: true, show_meter: true, show_icons: true, animate: true,
  };

  getCardSize() { return 7; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  body(area) {
    const { parameters, columns, show_hero, show_status, show_meter, show_icons } = this.config;
    const tiles = parameters.map((key) => {
      const item = this.read(area, key);
      if (!item) return "";
      return `<button class="tile" data-info="${key}" title="${esc(PARAMS[key].desc)}">
        <span class="n">${show_icons ? `<ha-icon icon="${PARAMS[key].icon}"></ha-icon>` : ""}<span>${esc(PARAMS[key].short)}</span></span>
        <span class="v">${item.number} <span class="unit">${esc(item.unit)}</span></span>
        ${show_meter ? this.meter(item) : ""}<span class="s">${this.limitNote(item)}</span></button>`;
    }).join("");
    return `${show_hero && area.values.kemenyseg ? this.hero(area) : ""}
      ${tiles ? `<div class="tiles ${columns > 2 ? "many" : ""}" style="--cols:${Number(columns) || 3}">${tiles}</div>` : ""}
      ${show_status ? this.status(area) : ""}`;
  }

  hero(area) {
    const value = this.read(area, "kemenyseg");
    const other = this.hardness(area, this.config.hardness_unit === "cao" ? "nk" : "cao");
    const category = categoryOf(area);
    const level = 122 - Math.min(1, value.value / HARDNESS_MAX) * 104;
    const wave = (y, shift) => `M${-shift} ${y} ${"q12.5 -7 25 0 t25 0 t25 0 t25 0 ".repeat(3)} V140 H${-shift} Z`;
    return `<button class="hero" data-info="kemenyseg">
      <svg viewBox="0 0 100 130" aria-hidden="true"><defs><clipPath id="d"><path d="M50 5C50 5 9 57 9 85a41 41 0 0 0 82 0C91 57 50 5 50 5Z"/></clipPath></defs>
        <g clip-path="url(#d)"><rect width="100" height="130" fill="var(--track)"/>
          <path class="wave" style="animation-duration:8s" d="${wave(level - 3, 30)}" fill="var(--fill)" opacity=".45"/>
          <path class="wave" d="${wave(level, 0)}" fill="var(--fill)"/></g>
        <path d="M28 82c0 13 8 22 18 25" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="5" stroke-linecap="round"/></svg>
      <span><span class="label">Vízkeménység</span><br><span class="big">${value.number} <span class="unit">${value.unit}</span></span><br>
        <span class="cat"><b>${category.name}</b>, <span style="white-space:nowrap">${other.number} ${other.unit}</span></span></span></button>`;
  }
}

/* ---------- 2. Vízkeménység ---------- */

const HARDNESS_TIPS = {
  nagyon_lagy: "Alig képződik vízkő, a mosó- és mosogatószerből a legkisebb adag is elég.",
  lagy: "Kevés vízkő képződik, a mosószerből a lágy vízre megadott adag elég.",
  kozepesen_kemeny: "Mérsékelt vízkőképződés. A mosogatógép vízlágyítóját és a mosószer adagját erre az értékre érdemes állítani.",
  kemeny: "Erősebb vízkőképződés. A vízforralót és a kávéfőzőt gyakrabban kell vízkőteleníteni, a mosogatógépben magasabb sófokozat kell.",
  nagyon_kemeny: "Erős vízkőképződés, a háztartási gépeket rendszeresen kell vízkőteleníteni.",
};

class HardnessCard extends VizCard {
  static heading = "Vízkeménység";
  static defaults = { layout: "iv", show_conversions: true, show_tip: true };

  getCardSize() { return 6; }
  getGridOptions() { return { columns: 6, min_columns: 6 }; }

  body(area) {
    if (!area.values.kemenyseg) return `<p class="tip">Ehhez a területhez nincs keménységi adat.</p>`;
    const category = categoryOf(area);
    const conversions = Object.entries(HARDNESS_UNITS).map(([key, unit]) => {
      const { number } = this.hardness(area, key);
      return `<div><dt>${unit.name}</dt><dd>${number} ${unit.label}</dd></div>`;
    }).join("");
    return `<button data-info="kemenyseg" aria-label="Vízkeménység: ${this.read(area, "kemenyseg").number} ${this.read(area, "kemenyseg").unit}, ${category.name}">
      ${this.config.layout === "sav" ? this.scale(area, category) : this.gauge(area, category)}</button>
      ${this.config.show_tip ? `<p class="tip">${HARDNESS_TIPS[category.key]}</p>` : ""}
      ${this.config.show_conversions ? `<dl class="conv">${conversions}</dl>` : ""}`;
  }

  color(index) {
    return css(this.ramp(0.12 + index * 0.21));
  }

  tick(value) {
    const unit = HARDNESS_UNITS[this.config.hardness_unit];
    return num(value * unit.factor, unit.digits === 2 ? 1 : 0);
  }

  gauge(area, category) {
    const [cx, cy, r] = [170, 160, 122];
    const angle = (value) => Math.PI * (1 - Math.min(value, HARDNESS_MAX) / HARDNESS_MAX);
    const point = (value, radius, shift = 0) => {
      const a = angle(value) + shift;
      return `${(cx + radius * Math.cos(a)).toFixed(1)} ${(cy - radius * Math.sin(a)).toFixed(1)}`;
    };
    const gap = 0.009;
    const arcs = CATEGORIES.map((c, i) => `<path d="M${point(c.from, r, i ? -gap : 0)} A${r} ${r} 0 0 1 ${point(c.to, r, i < 4 ? gap : 0)}"
      fill="none" stroke="${this.color(i)}" stroke-width="22"><title>${c.name}</title></path>`).join("");
    const ticks = CATEGORIES.slice(1).map((c) => {
      const [x, y] = point(c.from, r + 23).split(" ");
      return `<text x="${x}" y="${Number(y) + 4}" text-anchor="middle">${this.tick(c.from)}</text>`;
    }).join("");
    const value = this.read(area, "kemenyseg");
    const [px, py] = point(value.value, r).split(" ");
    return `<svg class="gauge" viewBox="0 0 340 182" aria-hidden="true">${arcs}${ticks}
      <circle cx="${px}" cy="${py}" r="15" fill="var(--ink)" stroke="var(--surface)" stroke-width="4"/>
      <text class="g-num" x="${cx}" y="122" text-anchor="middle">${value.number}</text>
      <text x="${cx}" y="141" text-anchor="middle" style="font-size:13px">${value.unit}</text>
      <text class="g-cat" x="${cx}" y="168" text-anchor="middle">${category.name}</text></svg>`;
  }

  scale(area, category) {
    const value = this.read(area, "kemenyseg");
    const at = (v) => (Math.min(v, HARDNESS_MAX) / HARDNESS_MAX) * 100;
    return `<div class="scale"><div class="top"><b>${value.number} <span class="unit" style="font-size:1rem">${value.unit}</span></b><span>${category.name}</span></div>
      <div class="bar">${CATEGORIES.map((c, i) => `<span title="${c.name}" style="flex:${c.to - c.from};background:${this.color(i)}"></span>`).join("")}
        <i class="pin" style="left:${at(value.value)}%"></i></div>
      <div class="ticks">${CATEGORIES.slice(1).map((c) => `<span style="left:${at(c.from)}%">${this.tick(c.from)}</span>`).join("")}</div></div>`;
  }
}

/* ---------- 3. Részletes paraméterlista ---------- */

class ParametersCard extends VizCard {
  static heading = "Vízminőségi paraméterek";
  static defaults = { parameters: PARAM_KEYS, show_meter: true, show_limits: true, show_icons: true };

  getCardSize() { return 9; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  body(area) {
    const { parameters, show_meter, show_limits, show_icons } = this.config;
    return `<div class="rows">${parameters.map((key) => {
      const item = this.read(area, key);
      if (!item) return "";
      const open = this.open === key;
      const hasEntity = store.data.entities[area.id]?.[key];
      return `<div class="row"><button data-toggle="${key}" aria-expanded="${open}">
        ${show_icons ? `<ha-icon icon="${PARAMS[key].icon}"></ha-icon>` : "<span></span>"}
        <span>${esc(PARAMS[key].name)}</span>
        <span class="val">${item.number} <span class="unit">${esc(item.unit)}</span></span>
        ${show_meter ? this.meter(item) : ""}
        ${show_limits ? `<span class="lim"><span class="${item.fails ? "bad" : ""}">${this.limitNote(item)}</span>${item.limitText ? `<span>Határérték: ${item.limitText} ${esc(item.unit)}</span>` : ""}</span>` : ""}
        </button>${open ? `<div class="more">${esc(PARAMS[key].desc)}${hasEntity ? `<button data-info="${key}">Előzmények megnyitása</button>` : ""}</div>` : ""}</div>`;
    }).join("")}</div>`;
  }

  onClick(ev) {
    const toggle = ev.target.closest("[data-toggle]");
    if (toggle) {
      this.open = this.open === toggle.dataset.toggle ? null : toggle.dataset.toggle;
      this.render();
    } else super.onClick(ev);
  }
}

/* ---------- 4. Összehasonlítás ---------- */

class CompareCard extends VizCard {
  static heading = "Területek összehasonlítása";
  static defaults = {
    parameter: "kemenyseg", parameter_picker: true, area_picker: false, areas: [],
    sort: "csokkeno", max_items: 12, show_average: true, show_limit: false,
  };

  getCardSize() { return 8; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  header() {
    const { parameter_picker, show_title, title } = this.config;
    const name = PARAMS[this.parameter].name;
    if (!show_title && !parameter_picker && !this.config.area_picker) return "";
    return `<header>${show_title ? `<h2>${esc(title || this.constructor.heading)}<small>${parameter_picker ? "Kiemelve: " + esc(this.area.name) : esc(name)}</small></h2>` : ""}
      ${parameter_picker ? this.parameterPicker() : ""}${this.config.area_picker ? this.areaPicker() : ""}</header>`;
  }

  body(current) {
    const key = this.parameter;
    const { areas: wanted, sort, max_items, show_average, show_limit } = this.config;
    const all = store.data.areas
      .filter((area) => area.values[key] && (!wanted.length || wanted.includes(area.id) || area === current))
      .map((area) => ({ area, item: this.read(area, key) }));
    if (!all.length) return `<p class="tip">Ehhez a paraméterhez nincs adat.</p>`;
    const weight = ({ item }) => item.value - (item.below ? 1e-6 : 0);
    if (sort === "csokkeno") all.sort((a, b) => weight(b) - weight(a));
    if (sort === "novekvo") all.sort((a, b) => weight(a) - weight(b));

    const max = Math.max(1, Number(max_items) || all.length);
    let shown = all.slice(0, max);
    if (!shown.some(({ area }) => area === current)) {
      const own = all.find(({ area }) => area === current);
      if (own) shown = [...all.slice(0, Math.max(0, max - 1)), own];
    }
    const { limit, unit } = all[0].item;
    const top = Math.max(...all.map(({ item }) => item.value), show_limit && limit ? limit : 0);
    // A sáv végén a számnak is maradjon hely.
    const width = (value) => `calc((100% - 3.8rem) * ${value / top})`;
    const average = all.every(({ item }) => !item.below) && all.length > 1
      ? all.reduce((sum, { item }) => sum + item.value, 0) / all.length : null;
    const refs = [];
    if (show_average && average !== null) refs.push([average, `Átlag: ${this.format(key, average)}`]);
    if (show_limit && limit !== null) refs.push([limit, `Határérték: ${this.format(key, limit)}`]);
    const refRow = refs.map(([value, label]) =>
      `<span style="${value / top > 0.6 ? `right:calc(100% - ${width(value).slice(5, -1)})` : `left:${width(value)}`}">${label}</span>`);
    // Két vonalnál külön sorba kerülnek a feliratok, hogy ne fedjék egymást.
    const heads = refRow.map((html) => `<div class="ref">${html}</div>`).join("");
    const rows = shown.map(({ area, item }) => {
      const cls = `${area === current ? "hot" : ""} ${item.below ? "dim" : ""}`;
      const label = `${area.name}: ${item.number} ${item.unit}`;
      return `<span class="bl ${cls}">${esc(area.short)}</span>
        <button class="bt ${cls}" data-area="${esc(area.id)}" title="${esc(label)}" aria-label="${esc(label)}"><i style="width:${width(item.value)}"></i><em>${item.number}</em></button>`;
    }).join("");
    const first = heads ? refs.length + 1 : 1;
    const lines = refs.length ? `<div class="reflayer" style="grid-row:${first} / span ${shown.length}">${refs.map(([value]) =>
      `<span class="refline" style="left:${width(value)}"></span>`).join("")}</div>` : "";
    const placed = this.place(heads, rows, lines, refs.length);
    const note = shown.length < all.length ? ` ${shown.length} látható a(z) ${all.length} területből.` : "";
    return `<div class="bars">${placed}</div><p class="tip" style="font-size:.75rem">Mértékegység: ${esc(unit)}.${note}</p>`;
  }

  /** A sorok rácspozíciója kézzel megadva, hogy a vonalak rájuk kerülhessenek. */
  place(heads, rows, lines, offset) {
    const box = document.createElement("div");
    box.innerHTML = heads + rows;
    let row = 0;
    [...box.children].forEach((el) => {
      if (el.classList.contains("ref") || el.classList.contains("bl")) row += 1;
      el.style.gridRow = String(row);
    });
    return box.innerHTML + lines;
  }
}

/* ---------- 5. Sematikus térkép ---------- */

class MapCard extends VizCard {
  static heading = "Vízminőségi térkép";
  static defaults = { parameter: "kemenyseg", parameter_picker: true, area_picker: false, show_values: true, show_settlements: true };

  getCardSize() { return 10; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  header() {
    const { parameter_picker, show_title, title, area_picker } = this.config;
    if (!show_title && !parameter_picker && !area_picker) return "";
    return `<header>${show_title ? `<h2>${esc(title || this.constructor.heading)}${parameter_picker ? "" : `<small>${esc(PARAMS[this.parameter].name)}</small>`}</h2>` : ""}
      ${parameter_picker ? this.parameterPicker() : ""}${area_picker ? this.areaPicker() : ""}</header>`;
  }

  body(current) {
    const key = this.parameter;
    const { show_values, show_settlements } = this.config;
    const areas = store.data.areas.filter((area) => show_settlements || area.kind === "kerulet");
    const values = areas.map((area) => this.read(area, key)).filter(Boolean);
    if (!values.length) return `<p class="tip">Ehhez a paraméterhez nincs adat.</p>`;
    const min = values.reduce((a, b) => (b.value < a.value ? b : a));
    const max = values.reduce((a, b) => (b.value > a.value ? b : a));
    const span = max.value - min.value;

    const [size, gap, river] = [58, 4, 22];
    const placed = areas.filter((area) => TILES[area.id]);
    const cols = placed.map((area) => TILES[area.id][0]);
    const rowsUsed = placed.map((area) => TILES[area.id][1]);
    const [c0, r0, r1] = [Math.min(...cols), Math.min(...rowsUsed), Math.max(...rowsUsed)];
    const x = (col) => (col - c0) * (size + gap) + (col > 2 ? river : 0) + 3;
    const y = (row) => (row - r0) * (size + gap) + 3;
    const w = x(Math.max(...cols)) + size + 3;
    const h = y(r1) + size + 3;
    const rx = x(3) - river / 2 - gap / 2;
    let path = `M${rx} -10`;
    for (let i = 0; i <= Math.ceil(h / 60); i += 1) path += ` q${i % 2 ? -7 : 7} 30 0 60`;

    const tiles = placed.map((area) => {
      const item = this.read(area, key);
      const [col, row, label] = TILES[area.id];
      const rgb = item ? this.ramp(span ? (item.value - min.value) / span : 0.35) : this.dark ? [70, 74, 80] : [226, 228, 231];
      const ink = inkOn(rgb);
      const [px, py] = [x(col), y(row)];
      const text = label ?? area.short.replace(" kerület", "").replace(".", "");
      const isCurrent = area === current;
      return `<g role="button" tabindex="0" data-area="${esc(area.id)}" aria-pressed="${isCurrent}" aria-label="${esc(area.name)}: ${item ? `${item.number} ${esc(item.unit)}` : "nincs adat"}">
        <title>${esc(area.name)}: ${item ? `${item.number} ${esc(item.unit)}` : "nincs adat"}</title>
        <rect x="${px}" y="${py}" width="${size}" height="${size}" rx="11" fill="${css(rgb)}" ${isCurrent ? 'stroke="var(--ink)" stroke-width="3.5"' : ""}/>
        <text class="t1 ${label ? "long" : ""}" x="${px + size / 2}" y="${py + (show_values ? 27 : 34)}" fill="${ink}">${esc(text)}</text>
        ${show_values && item ? `<text class="t2" x="${px + size / 2}" y="${py + 43}" fill="${ink}">${item.number}</text>` : ""}</g>`;
    }).join("");

    const others = areas.filter((area) => !TILES[area.id]);
    const gradient = [0, 0.25, 0.5, 0.75, 1].map((t) => css(this.ramp(t))).join(",");
    const item = this.read(current, key);
    return `<svg class="map" viewBox="0 0 ${w} ${h}" role="group" aria-label="Sematikus térkép"><path class="river" d="${path}"/>${tiles}</svg>
      ${others.length ? `<div class="others">${others.map((area) => `<button data-area="${esc(area.id)}">${esc(area.name)}: ${this.read(area, key)?.number ?? "–"}</button>`).join("")}</div>` : ""}
      ${span ? `<div class="legend"><span>${min.number}</span><i style="background:linear-gradient(90deg,${gradient})"></i><span>${max.number} ${esc(max.unit)}</span></div>`
        : `<div class="legend">Minden területen azonos: ${max.number} ${esc(max.unit)}</div>`}
      <button class="detail" data-info="${key}"><span>${esc(current.name)}</span><b>${item ? `${item.number} ${esc(item.unit)}` : "Nincs adat"}</b></button>`;
  }
}

/* ---------- 6. Mini ---------- */

class MiniCard extends VizCard {
  static heading = "Vízminőség";
  static cardClass = "mini-card";
  static defaults = { parameters: ["nitrat", "olom"], area_picker: false, show_title: false, show_footer: false };

  getCardSize() { return 1; }
  getGridOptions() { return { columns: 12, min_columns: 6 }; }

  body(area) {
    const hardness = area.values.kemenyseg && this.read(area, "kemenyseg");
    const chips = this.config.parameters.map((key) => {
      const item = this.read(area, key);
      return item ? `<button data-info="${key}"><small>${esc(PARAMS[key].short)}</small><b>${item.number} <span class="unit">${esc(item.unit)}</span></b></button>` : "";
    }).join("");
    return `<div class="mini"><span class="ico"><ha-icon icon="mdi:water"></ha-icon></span>
      <button class="txt" data-info="kemenyseg"><b>${esc(area.name)}</b><span>${hardness ? `${categoryOf(area).name} víz, ${hardness.number} ${hardness.unit}` : "Vízminőség"}</span></button>
      ${chips ? `<div class="chips">${chips}</div>` : ""}</div>`;
  }
}

/* ---------- Szerkesztő ---------- */

const option = (value, label) => ({ value, label });
const dropdown = (options, extra = {}) => ({ select: { mode: "dropdown", options, ...extra } });
const parameterOptions = PARAM_KEYS.map((key) => option(key, PARAMS[key].name));

const LABELS = {
  title: "Cím", show_title: "Cím megjelenítése", area: "Kerület vagy település",
  area_picker: "Területválasztó a kártyán", sync: "Összehangolás a többi kártyával",
  style: "Stílus", accent: "Kiemelőszín", compact: "Tömör elrendezés", show_footer: "Időszak és forrás",
  hardness_unit: "Keménység mértékegysége", parameters: "Megjelenített paraméterek", columns: "Oszlopok száma",
  show_hero: "Vízcsepp a keménységgel", show_status: "Összesített megfelelőség", show_meter: "Határérték-sávok",
  show_icons: "Ikonok", animate: "Hullámzó víz", layout: "Elrendezés", show_conversions: "Átváltás más mértékegységekre",
  show_tip: "Háztartási tanács", show_limits: "Határértékek", parameter: "Paraméter",
  parameter_picker: "Paraméterválasztó a kártyán", areas: "Összehasonlított területek", sort: "Sorrend",
  max_items: "Legfeljebb ennyi terület", show_average: "Átlag vonala", show_limit: "Határérték vonala",
  show_values: "Értékek a térképen", show_settlements: "Budapest környéki települések",
  look: "Megjelenés", content: "Tartalom",
};
const HELPERS = {
  sync: "Ha itt másik területet választasz, a többi összehangolt kártya is átvált rá.",
  areas: "Üresen hagyva az összes terület szerepel.",
  parameters: "A kiválasztás sorrendjében jelennek meg.",
};

const flag = (name) => ({ name, selector: { boolean: {} } });
const FIELDS = {
  parameters: { name: "parameters", selector: dropdown(parameterOptions, { multiple: true }) },
  parameter: { name: "parameter", selector: dropdown(parameterOptions) },
  columns: { name: "columns", selector: { number: { min: 1, max: 5, mode: "slider" } } },
  max_items: { name: "max_items", selector: { number: { min: 3, max: 40, mode: "slider" } } },
  layout: { name: "layout", selector: dropdown([option("iv", "Félköríves műszer"), option("sav", "Vízszintes sáv")]) },
  sort: { name: "sort", selector: dropdown([option("csokkeno", "Legnagyobb elöl"), option("novekvo", "Legkisebb elöl"), option("terulet", "Kerületek sorrendjében")]) },
};

class CardEditor extends HTMLElement {
  setConfig(config) {
    this.config = config;
    this.update();
  }

  set hass(hass) {
    this._hass = hass;
    store.attach(hass);
    this.update();
  }

  connectedCallback() {
    store.cards.add(this);
    this.update();
  }

  disconnectedCallback() {
    store.cards.delete(this);
  }

  dataChanged() {
    this.schemaCache = null;
    this.update();
  }

  get defaults() {
    return this.cardClass.fullDefaults();
  }

  schema() {
    const areas = (store.data?.areas ?? []).map((area) => option(area.id, area.name));
    const own = Object.keys(this.cardClass.defaults).filter((key) => !(key in COMMON_DEFAULTS));
    const fields = own.map((key) => key === "areas"
      ? { name: "areas", selector: dropdown(areas, { multiple: true }) } : FIELDS[key] ?? flag(key));
    const isFlag = (field) => "boolean" in field.selector;
    const grid = (items) => ({ type: "grid", name: "", schema: items });
    return [
      { name: "area", selector: dropdown([option("auto", "Az integrációban elsőként kiválasztott"), ...areas]) },
      ...fields.filter((field) => !isFlag(field)),
      { name: "hardness_unit", selector: dropdown(Object.entries(HARDNESS_UNITS).map(([key, unit]) => option(key, `${unit.label} (${unit.name.toLowerCase()})`))) },
      {
        type: "expandable", name: "", title: "Tartalom", icon: "mdi:format-list-checks",
        schema: [grid([...fields.filter(isFlag), flag("area_picker"), flag("sync"), flag("show_footer")])],
      },
      {
        type: "expandable", name: "", title: "Megjelenés", icon: "mdi:palette",
        schema: [
          { name: "title", selector: { text: {} } },
          grid([
            { name: "style", selector: dropdown([
              option("tema", "Home Assistant téma"), option("melyviz", "Mélyvíz"), option("pasztell", "Pasztell"),
              option("uveg", "Üveg"), option("atlatszo", "Átlátszó"),
            ]) },
            { name: "accent", selector: { color_rgb: {} } },
            flag("show_title"), flag("compact"),
          ]),
        ],
      },
    ];
  }

  update() {
    if (!this._hass || !this.config || !this.cardClass) return;
    if (!this.form) {
      this.form = document.createElement("ha-form");
      this.form.computeLabel = (field) => LABELS[field.name] ?? field.title ?? "";
      this.form.computeHelper = (field) => HELPERS[field.name];
      this.form.addEventListener("value-changed", (ev) => this.changed(ev));
      this.append(this.form);
    }
    this.schemaCache ??= this.schema();
    this.form.hass = this._hass;
    this.form.schema = this.schemaCache;
    this.form.data = { ...this.defaults, ...this.config };
  }

  changed(ev) {
    ev.stopPropagation();
    // Az alapértelmezettel egyező mezők kimaradnak, így a YAML rövid marad.
    const config = Object.fromEntries(Object.entries(ev.detail.value).filter(([key, value]) =>
      !(key in this.defaults) || (value !== undefined && JSON.stringify(value) !== JSON.stringify(this.defaults[key]))));
    this.dispatchEvent(new CustomEvent("config-changed", { bubbles: true, composed: true, detail: { config } }));
  }
}

/* ---------- Regisztráció ---------- */

const CARDS = [
  ["vizmuvek-attekintes-card", OverviewCard, "Vízminőség: áttekintés", "Vízcsepp a keménységgel és csempék a fő paraméterekhez"],
  ["vizmuvek-kemenyseg-card", HardnessCard, "Vízminőség: vízkeménység", "Műszer vagy sáv, besorolással és átváltással"],
  ["vizmuvek-parameterek-card", ParametersCard, "Vízminőség: paraméterek", "Részletes lista határértékekkel és magyarázattal"],
  ["vizmuvek-osszehasonlitas-card", CompareCard, "Vízminőség: összehasonlítás", "Kerületek és települések rangsora egy paraméter szerint"],
  ["vizmuvek-terkep-card", MapCard, "Vízminőség: térkép", "Budapest és környéke sematikus, színezett térképen"],
  ["vizmuvek-mini-card", MiniCard, "Vízminőség: mini", "Egysoros összefoglaló"],
];

if (!customElements.get("vizmuvek-card-editor")) {
  customElements.define("vizmuvek-card-editor", CardEditor);
  window.customCards = window.customCards || [];
  CARDS.forEach(([type, cls, name, description]) => {
    customElements.define(type, cls);
    window.customCards.push({ type, name, description, preview: true });
  });
  console.info(`%c Vízminőség kártyák ${VERSION} `, "background:#257de0;color:#fff;border-radius:4px");
}
