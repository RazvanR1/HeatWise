/* HeatWise dashboard card for Home Assistant. Plain web component, no build step.
 *
 *   type: custom:heatwise-card
 *   house: <entry id>       # optional, the first HeatWise house by default
 *   show_presets: true      # Schedule / Comfort / Eco / Away / Boost
 *   show_rooms: true        # one line per room
 *   show_cost: true         # heating cost today and this month
 */

const STR = {
  en: {
    loading: "Loading…", no_house: "No HeatWise house yet.", heating: "Heating", idle: "Idle", off: "Off",
    target: "Target", today: "Today", month: "This month", cost: "Heating cost", open: "Open HeatWise",
    e_house: "House", e_presets: "Show modes", e_rooms: "Show rooms", e_cost: "Show cost",
    desc: "The house, its rooms and this month's heating cost, at a glance.",
    presets: { schedule: "Schedule", comfort: "Comfort", eco: "Eco", away: "Away", boost: "Boost" },
  },
  ro: {
    loading: "Se încarcă…", no_house: "Nu există încă o casă HeatWise.", heating: "Încălzește", idle: "În repaus", off: "Oprit",
    target: "Țintă", today: "Azi", month: "Luna aceasta", cost: "Cost încălzire", open: "Deschide HeatWise",
    e_house: "Casa", e_presets: "Arată modurile", e_rooms: "Arată camerele", e_cost: "Arată costul",
    desc: "Casa, camerele și costul încălzirii din luna aceasta, dintr-o privire.",
    presets: { schedule: "Program", comfort: "Confort", eco: "Eco", away: "Plecat", boost: "Boost" },
  },
  de: {
    loading: "Wird geladen…", no_house: "Noch kein HeatWise-Haus.", heating: "Heizt", idle: "Bereit", off: "Aus",
    target: "Soll", today: "Heute", month: "Diesen Monat", cost: "Heizkosten", open: "HeatWise öffnen",
    e_house: "Haus", e_presets: "Modi zeigen", e_rooms: "Räume zeigen", e_cost: "Kosten zeigen",
    desc: "Das Haus, seine Räume und die Heizkosten dieses Monats auf einen Blick.",
    presets: { schedule: "Zeitplan", comfort: "Komfort", eco: "Eco", away: "Abwesend", boost: "Boost" },
  },
  fr: {
    loading: "Chargement…", no_house: "Pas encore de maison HeatWise.", heating: "Chauffe", idle: "En veille", off: "Arrêt",
    target: "Consigne", today: "Aujourd'hui", month: "Ce mois-ci", cost: "Coût du chauffage", open: "Ouvrir HeatWise",
    e_house: "Maison", e_presets: "Afficher les modes", e_rooms: "Afficher les pièces", e_cost: "Afficher le coût",
    desc: "La maison, ses pièces et le coût du chauffage du mois, d'un coup d'œil.",
    presets: { schedule: "Planning", comfort: "Confort", eco: "Éco", away: "Absence", boost: "Boost" },
  },
  hu: {
    loading: "Betöltés…", no_house: "Még nincs HeatWise ház.", heating: "Fűt", idle: "Készenlét", off: "Ki",
    target: "Cél", today: "Ma", month: "Ebben a hónapban", cost: "Fűtési költség", open: "HeatWise megnyitása",
    e_house: "Ház", e_presets: "Módok mutatása", e_rooms: "Szobák mutatása", e_cost: "Költség mutatása",
    desc: "A ház, a szobák és a havi fűtési költség egy pillantással.",
    presets: { schedule: "Ütemezés", comfort: "Komfort", eco: "Eco", away: "Távol", boost: "Boost" },
  },
  it: {
    loading: "Caricamento…", no_house: "Nessuna casa HeatWise.", heating: "Riscalda", idle: "In attesa", off: "Spento",
    target: "Obiettivo", today: "Oggi", month: "Questo mese", cost: "Costo riscaldamento", open: "Apri HeatWise",
    e_house: "Casa", e_presets: "Mostra modalità", e_rooms: "Mostra stanze", e_cost: "Mostra costo",
    desc: "La casa, le stanze e il costo del riscaldamento del mese, a colpo d'occhio.",
    presets: { schedule: "Programma", comfort: "Comfort", eco: "Eco", away: "Assenza", boost: "Boost" },
  },
  es: {
    loading: "Cargando…", no_house: "Aún no hay ninguna casa HeatWise.", heating: "Calentando", idle: "En espera", off: "Apagado",
    target: "Objetivo", today: "Hoy", month: "Este mes", cost: "Coste de calefacción", open: "Abrir HeatWise",
    e_house: "Casa", e_presets: "Mostrar modos", e_rooms: "Mostrar habitaciones", e_cost: "Mostrar coste",
    desc: "La casa, sus habitaciones y el coste de calefacción del mes, de un vistazo.",
    presets: { schedule: "Horario", comfort: "Confort", eco: "Eco", away: "Ausente", boost: "Boost" },
  },
  pl: {
    loading: "Ładowanie…", no_house: "Brak domu HeatWise.", heating: "Grzeje", idle: "Czuwa", off: "Wył.",
    target: "Cel", today: "Dziś", month: "Ten miesiąc", cost: "Koszt ogrzewania", open: "Otwórz HeatWise",
    e_house: "Dom", e_presets: "Pokaż tryby", e_rooms: "Pokaż pokoje", e_cost: "Pokaż koszt",
    desc: "Dom, pokoje i koszt ogrzewania w tym miesiącu w jednym miejscu.",
    presets: { schedule: "Harmonogram", comfort: "Komfort", eco: "Eko", away: "Poza domem", boost: "Boost" },
  },
  nl: {
    loading: "Laden…", no_house: "Nog geen HeatWise-huis.", heating: "Verwarmt", idle: "Stand-by", off: "Uit",
    target: "Doel", today: "Vandaag", month: "Deze maand", cost: "Verwarmingskosten", open: "HeatWise openen",
    e_house: "Huis", e_presets: "Modi tonen", e_rooms: "Kamers tonen", e_cost: "Kosten tonen",
    desc: "Het huis, de kamers en de verwarmingskosten van deze maand in één oogopslag.",
    presets: { schedule: "Schema", comfort: "Comfort", eco: "Eco", away: "Afwezig", boost: "Boost" },
  },
};

const PRESETS = ["schedule", "comfort", "eco", "away", "boost"];
const PRESET_ICONS = {
  schedule: "mdi:calendar-clock", comfort: "mdi:sofa-outline", eco: "mdi:leaf", away: "mdi:account-arrow-right-outline", boost: "mdi:rocket-launch-outline",
};
const KIND_ICONS = { ac: "mdi:air-conditioner", trv: "mdi:radiator", mixed: "mdi:radiator" };

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const num = (v) => {
  const n = parseFloat(v);
  return Number.isFinite(n) ? n : null;
};
const fmtT = (v) => (v === null || v === undefined ? "–" : `${Number(v).toFixed(1)}°`);

/* Every card on the page asks HeatWise once a minute at most. */
let shared = null;
async function loadHouses(hass, force = false) {
  if (!force && shared && Date.now() - shared.at < 60000) return shared.promise;
  const promise = hass.callWS({ type: "heatwise/status" }).then((r) => r.houses || []);
  shared = { at: Date.now(), promise };
  promise.catch(() => { shared = null; });
  return promise;
}

const langOf = (house, hass) =>
  ((house?.language && house.language !== "auto" ? house.language : hass?.language) || "en").slice(0, 2);

class HeatWiseCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._pending = {};
    this._sig = "";
    this.shadowRoot.addEventListener("click", (ev) => this._onClick(ev));
  }

  static getConfigElement() {
    return document.createElement("heatwise-card-editor");
  }

  static getStubConfig() {
    return { show_presets: true, show_rooms: true, show_cost: true };
  }

  setConfig(config) {
    this._config = { show_presets: true, show_rooms: true, show_cost: true, ...(config || {}) };
    this._sig = "";
    this._render();
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._load();
    this._render();
  }

  connectedCallback() {
    this._timer = setInterval(() => this._load(), 60000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
  }

  getCardSize() {
    const rooms = this._house?.zones?.filter((z) => z.kind !== "house").length || 0;
    return 3 + (this._config?.show_presets ? 1 : 0) + (this._config?.show_rooms ? rooms : 0) + (this._config?.show_cost ? 1 : 0);
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  async _load(force = false) {
    if (!this._hass) return;
    try {
      this._houses = await loadHouses(this._hass, force);
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._sig = "";
    this._render();
  }

  get _house() {
    const all = this._houses || [];
    return all.find((h) => h.entry_id === this._config?.house || h.name === this._config?.house) || all[0] || null;
  }

  get _t() {
    return STR[langOf(this._house, this._hass)] || STR.en;
  }

  _st(id) {
    return id ? this._hass?.states?.[id] : undefined;
  }

  _onClick(ev) {
    const el = ev.target.closest("[data-act]");
    if (!el) return;
    ev.stopPropagation();
    const { act, entity, value } = el.dataset;
    if (act === "preset") this._hass.callService("climate", "set_preset_mode", { entity_id: entity, preset_mode: value });
    else if (act === "temp") this._nudge(entity, parseFloat(value));
    else if (act === "more") this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: entity }, bubbles: true, composed: true }));
    else if (act === "open") {
      history.pushState(null, "", "/heatwise");
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    }
  }

  _nudge(entity, direction) {
    const a = this._st(entity)?.attributes || {};
    const f = this._hass?.config?.unit_system?.temperature === "°F";
    const min = num(a.min_temp) ?? (f ? 41 : 5);
    const max = num(a.max_temp) ?? (f ? 86 : 30);
    const step = num(a.target_temp_step) || (f ? 1 : 0.5);
    const base = this._pending[entity]?.value ?? num(a.temperature) ?? num(a.current_temperature) ?? (min + max) / 2;
    const raw = Math.round((base + Math.sign(direction) * step) / step) * step;
    const value = Math.min(max, Math.max(min, Number(raw.toFixed(2))));
    clearTimeout(this._pending[entity]?.timer);
    const timer = setTimeout(() => {
      delete this._pending[entity];
      this._hass.callService("climate", "set_temperature", { entity_id: entity, temperature: value });
    }, 700);
    this._pending[entity] = { value, timer };
    this._sig = "";
    this._render();
  }

  _signature() {
    const h = this._house;
    if (!h) return `none-${this._error}-${!!this._houses}`;
    const ids = [...h.zones.map((z) => z.climate), h.entities?.decision, h.periods?.heating_cost?.today, h.periods?.heating_cost?.month];
    return ids.map((id) => this._st(id)?.last_updated || "").join("|") + JSON.stringify(this._config);
  }

  _render() {
    if (!this._hass || !this._config) return;
    const sig = this._signature();
    if (sig === this._sig) return;
    this._sig = sig;
    const t = this._t;
    const h = this._house;
    let body;
    if (this._error) body = `<div class="empty">${esc(this._error)}</div>`;
    else if (!this._houses) body = `<div class="empty">${t.loading}</div>`;
    else if (!h) body = `<div class="empty">${esc(t.no_house)}</div>`;
    else body = this._renderHouse(h);
    this.shadowRoot.innerHTML = `<style>${CSS}</style><ha-card>${body}</ha-card>`;
  }

  _renderHouse(h) {
    const t = this._t;
    const c = this._config;
    const house = h.zones.find((z) => z.kind === "house");
    const rooms = h.zones.filter((z) => z.kind !== "house");
    const st = this._st(house?.climate);
    const a = st?.attributes || {};
    const heating = a.hvac_action === "heating";
    const decision = this._st(h.entities?.decision);
    const text = decision?.state && !["unknown", "unavailable"].includes(decision.state) ? decision.state : a.explanation || "";
    const target = this._pending[house?.climate]?.value ?? num(a.temperature);
    const badge = !st || st.state === "off"
      ? `<span class="badge">${t.off}</span>`
      : heating ? `<span class="badge heat"><ha-icon icon="mdi:fire"></ha-icon>${t.heating}</span>` : `<span class="badge">${t.idle}</span>`;

    const presets = c.show_presets && house
      ? `<div class="seg">${PRESETS.map((p) => `<button class="${a.preset_mode === p ? "active" : ""}" data-act="preset" data-entity="${house.climate}" data-value="${p}" title="${esc(t.presets[p])}"><ha-icon icon="${PRESET_ICONS[p]}"></ha-icon><span>${esc(t.presets[p])}</span></button>`).join("")}</div>`
      : "";

    const roomRows = c.show_rooms && rooms.length
      ? `<div class="rooms">${rooms.map((z) => {
          const ra = this._st(z.climate)?.attributes || {};
          const on = this._st(z.climate)?.state !== "off";
          const hot = ra.hvac_action === "heating";
          return `<button class="room" data-act="more" data-entity="${z.climate}">
            <ha-icon class="${hot ? "hot" : ""}" icon="${hot ? "mdi:fire" : KIND_ICONS[z.kind] || "mdi:radiator"}"></ha-icon>
            <span class="rname">${esc(z.name)}</span>
            <span class="rtemp">${fmtT(num(ra.current_temperature))}</span>
            <span class="rtarget">${on ? `→ ${fmtT(num(ra.temperature))}` : esc(t.off)}</span>
          </button>`;
        }).join("")}</div>`
      : "";

    let cost = "";
    if (c.show_cost) {
      const val = (id) => {
        const s = this._st(id);
        if (!s || ["unknown", "unavailable"].includes(s.state)) return null;
        return `${num(s.state)?.toFixed(2) ?? "–"} ${esc(s.attributes.unit_of_measurement || "")}`;
      };
      const today = val(h.periods?.heating_cost?.today);
      const month = val(h.periods?.heating_cost?.month);
      if (today || month) {
        cost = `<div class="cost"><ha-icon icon="mdi:cash"></ha-icon><span class="clabel">${t.cost}</span>
          ${today ? `<span class="cval"><small>${t.today}</small>${today}</span>` : ""}
          ${month ? `<span class="cval"><small>${t.month}</small><b>${month}</b></span>` : ""}</div>`;
      }
    }

    return `<div class="top ${heating ? "heating" : ""}">
        <button class="name" data-act="open" title="${esc(t.open)}"><ha-icon icon="mdi:home-thermometer"></ha-icon><span>${esc(house?.name || h.name)}</span></button>
        ${badge}
      </div>
      <div class="main">
        <button class="now" data-act="more" data-entity="${house?.climate || ""}">${fmtT(num(a.current_temperature))}</button>
        ${house ? `<div class="stepper">
          <button data-act="temp" data-entity="${house.climate}" data-value="-1" aria-label="-"><ha-icon icon="mdi:minus"></ha-icon></button>
          <div class="target"><span class="label">${t.target}</span><span class="val">${fmtT(target)}</span></div>
          <button data-act="temp" data-entity="${house.climate}" data-value="1" aria-label="+"><ha-icon icon="mdi:plus"></ha-icon></button>
        </div>` : ""}
      </div>
      ${text ? `<div class="decision">${esc(text)}</div>` : ""}
      ${presets}${roomRows}${cost}`;
  }
}

const CSS = `
  :host { --hw-heat: var(--state-climate-heat-color, #ff8a3d); --hw-soft: color-mix(in srgb, var(--primary-text-color) 6%, transparent); }
  ha-card { padding: 14px 16px; display: flex; flex-direction: column; gap: 10px; }
  ha-icon { --mdc-icon-size: 18px; flex: none; }
  button { font: inherit; color: inherit; background: none; border: none; padding: 0; cursor: pointer; text-align: left; }
  .empty { color: var(--secondary-text-color); padding: 8px 0; }
  .top { display: flex; align-items: center; gap: 8px; }
  .name { display: flex; align-items: center; gap: 8px; font-size: 16px; font-weight: 500; min-width: 0; }
  .name span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .name ha-icon { color: var(--hw-heat); --mdc-icon-size: 22px; }
  .badge { margin-left: auto; display: inline-flex; align-items: center; gap: 4px; padding: 2px 9px; border-radius: 999px;
    font-size: 12px; background: var(--hw-soft); color: var(--secondary-text-color); white-space: nowrap; }
  .badge ha-icon { --mdc-icon-size: 14px; }
  .badge.heat { background: color-mix(in srgb, var(--hw-heat) 18%, transparent); color: var(--hw-heat); }
  .main { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  .now { font-size: 40px; font-weight: 300; line-height: 1; letter-spacing: -.02em; }
  .heating + .main .now { color: var(--hw-heat); }
  .stepper { display: inline-flex; align-items: center; gap: 2px; padding: 3px; border-radius: 999px; background: var(--hw-soft); }
  .stepper button { width: 32px; height: 32px; border-radius: 50%; display: grid; place-items: center;
    background: var(--ha-card-background, var(--card-background-color)); }
  .stepper button:hover { color: var(--primary-color); }
  .target { display: flex; flex-direction: column; align-items: center; min-width: 54px; }
  .target .label { font-size: 10px; text-transform: uppercase; letter-spacing: .08em; color: var(--secondary-text-color); }
  .target .val { font-size: 16px; font-weight: 500; }
  .decision { font-size: 13px; color: var(--secondary-text-color); line-height: 1.35; }
  .seg { display: flex; gap: 2px; padding: 3px; border-radius: 12px; background: var(--hw-soft); }
  .seg button { flex: 1; min-width: 0; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 6px 2px;
    border-radius: 9px; font-size: 11.5px; color: var(--secondary-text-color); }
  .seg button span { max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .seg button.active { background: var(--primary-color); color: var(--text-primary-color, #fff); }
  .rooms { display: flex; flex-direction: column; border-top: 1px solid var(--divider-color); }
  .room { display: flex; align-items: center; gap: 10px; padding: 8px 2px; border-bottom: 1px solid var(--divider-color); }
  .room ha-icon { color: var(--secondary-text-color); }
  .room ha-icon.hot { color: var(--hw-heat); }
  .rname { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .rtemp { font-weight: 500; }
  .rtarget { color: var(--secondary-text-color); font-size: 13px; min-width: 52px; text-align: right; }
  .cost { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; font-size: 13px; }
  .cost ha-icon { color: var(--secondary-text-color); }
  .clabel { flex: 1; color: var(--secondary-text-color); }
  .cval { display: flex; flex-direction: column; align-items: flex-end; }
  .cval small { font-size: 10px; text-transform: uppercase; letter-spacing: .06em; color: var(--secondary-text-color); }
`;

/* Visual editor: pick the house and what to show. */
class HeatWiseCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = config || {};
    this._render();
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) loadHouses(hass).then((houses) => { this._houses = houses; this._render(); }).catch(() => {});
    if (this._form) this._form.hass = hass;
  }

  _render() {
    if (!this._hass || !this._config) return;
    const t = STR[langOf(this._houses?.[0], this._hass)] || STR.en;
    const houses = this._houses || [];
    const schema = [
      ...(houses.length > 1
        ? [{ name: "house", selector: { select: { mode: "dropdown", options: houses.map((h) => ({ value: h.entry_id, label: h.name })) } } }]
        : []),
      { name: "show_presets", selector: { boolean: {} } },
      { name: "show_rooms", selector: { boolean: {} } },
      { name: "show_cost", selector: { boolean: {} } },
    ];
    const labels = { house: t.e_house, show_presets: t.e_presets, show_rooms: t.e_rooms, show_cost: t.e_cost };
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) => labels[s.name] || s.name;
      this._form.addEventListener("value-changed", (ev) => {
        this._config = ev.detail.value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.computeLabel = (s) => labels[s.name] || s.name;
    this._form.hass = this._hass;
    this._form.schema = schema;
    this._form.data = { show_presets: true, show_rooms: true, show_cost: true, ...this._config };
  }
}

if (!customElements.get("heatwise-card")) customElements.define("heatwise-card", HeatWiseCard);
if (!customElements.get("heatwise-card-editor")) customElements.define("heatwise-card-editor", HeatWiseCardEditor);

window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "heatwise-card")) {
  const lang = (navigator.language || "en").slice(0, 2);
  window.customCards.push({
    type: "heatwise-card",
    name: "HeatWise",
    description: (STR[lang] || STR.en).desc,
    preview: true,
    documentationURL: "https://github.com/RazvanR1/HeatWise#dashboard-card",
  });
}
