/* HeatWise sidebar panel for Home Assistant. Plain web component, no build step. */

const STR = {
  en: {
    title: "HeatWise",
    controlling: "In control",
    observing: "Observing only",
    observing_hint: "HeatWise shows what it would do and sends no commands.",
    take_control: "Let HeatWise control",
    confirm_control: "Tap again: HeatWise will drive the boiler, valves and ACs",
    stop_control: "Observe only",
    source: "Heat source",
    boiler: "Boiler",
    ac: "Air conditioner",
    home: "Someone home",
    nobody: "Nobody home",
    target: "Target",
    now: "Now",
    outdoor: "Outdoor",
    boiler_target: "Main thermostat",
    burner_today: "Burner today",
    usage: "Consumption and cost",
    today: "Today",
    yesterday: "Yesterday",
    month: "This month",
    year: "This year",
    gas_row: "Gas",
    gas_heating: "Gas for heating",
    hot_water: "Hot water (gas)",
    meter: "Gas meter index",
    meter_save: "Save",
    meter_hint: "Read the meter and type the index: it corrects the gas estimate right away.",
    meter_saved: "Saved. The gas estimate is corrected from this reading.",
    meter_bad: "Type the index as a number, e.g. 312.456",
    ac_power: "AC electricity",
    total: "Total heating",
    estimate_note: "Gas is estimated from the burner time and the plug power, and corrected at every meter reading. Hot water is counted apart from version 0.7. Counting starts when HeatWise is installed.",
    burning: "burning now",
    cop: "AC efficiency (COP)",
    cost: "Cost of 1 kWh of heat",
    gas: "gas",
    use_ac: "Heat with ACs",
    on: "On",
    off: "Off",
    heating: "Heating",
    idle: "Idle",
    stopped: "Off",
    manual_until: "Manual until",
    zones: "Rooms",
    chart: "Last 24 hours",
    room_temp: "House temperature",
    target_line: "HeatWise target",
    burner_on: "Burner on",
    no_house: "No HeatWise house yet. Add it from Settings → Devices & services → Add integration → HeatWise.",
    loading: "Loading…",
    no_history: "History appears after HeatWise has run for a while.",
    valve: "Valve",
    runs: "Runs",
    runs_hint: "Every run of the boiler and of the air conditioners. Pauses shorter than 10 minutes count as one run. Filter by period, device and purpose; the last row adds up what is shown. Sorted by time the runs are grouped by day (tap a day to open it); sorted by any other column all days are listed together. Tap a run with several starts to see each.",
    run_start: "From – to",
    run_time: "Burned",
    run_device: "Device",
    run_for: "For",
    run_use: "Use",
    run_cost: "Cost",
    run_heating: "Heating",
    run_hot_water: "Hot water",
    run_mixed: "Heating + hot water",
    run_cycles: "starts",
    run_details: "Tap for each start",
    run_all: "All",
    run_period: "Period",
    run_p_all: "Everything",
    run_p_7: "Last 7 days",
    run_p_30: "Last 30 days",
    run_total: "Total",
    run_none: "No runs for this filter.",
    run_more: "Show more",
    run_count: "runs",
    run_now: "running",
    no_runs: "Runs appear here from version 0.9.2.",
    presets: { schedule: "Schedule", comfort: "Comfort", eco: "Eco", away: "Away", boost: "Boost" },
  },
  ro: {
    title: "HeatWise",
    controlling: "Controlează",
    observing: "Doar observă",
    observing_hint: "HeatWise arată ce ar face și nu trimite nicio comandă.",
    take_control: "Lasă HeatWise să controleze",
    confirm_control: "Apasă din nou: HeatWise va comanda centrala, capetele și AC-urile",
    stop_control: "Doar observă",
    source: "Sursa de căldură",
    boiler: "Centrala",
    ac: "Aer condiționat",
    home: "E cineva acasă",
    nobody: "Nu e nimeni acasă",
    target: "Țintă",
    now: "Acum",
    outdoor: "Afară",
    boiler_target: "Termostatul principal",
    burner_today: "Arzător azi",
    usage: "Consum și cost",
    today: "Azi",
    yesterday: "Ieri",
    month: "Luna aceasta",
    year: "Anul acesta",
    gas_row: "Gaz",
    gas_heating: "Gaz pentru încălzire",
    hot_water: "Apă caldă (gaz)",
    meter: "Index contor gaz",
    meter_save: "Salvează",
    meter_hint: "Citește contorul și scrie indexul: corectează imediat estimarea gazului.",
    meter_saved: "Salvat. Estimarea gazului se corectează de la această citire.",
    meter_bad: "Scrie indexul ca număr, de ex. 312,456",
    ac_power: "Curent AC",
    total: "Total încălzire",
    estimate_note: "Gazul e estimat din timpul și puterea arzătorului și corectat la fiecare citire a contorului. Apa caldă e numărată separat de la versiunea 0.7. Numărătoarea începe de la instalarea HeatWise.",
    burning: "arde acum",
    cop: "Eficiența AC (COP)",
    cost: "Cost 1 kWh căldură",
    gas: "gaz",
    use_ac: "Încălzire cu AC",
    on: "Pornit",
    off: "Oprit",
    heating: "Încălzește",
    idle: "În așteptare",
    stopped: "Oprit",
    manual_until: "Manual până la",
    zones: "Camere",
    chart: "Ultimele 24 de ore",
    room_temp: "Temperatura casei",
    target_line: "Ținta HeatWise",
    burner_on: "Arzător pornit",
    no_house: "Nu există încă o casă HeatWise. Adaug-o din Setări → Dispozitive și servicii → Adaugă integrare → HeatWise.",
    loading: "Se încarcă…",
    no_history: "Istoricul apare după ce HeatWise rulează o vreme.",
    valve: "Cap termostatic",
    runs: "Porniri",
    runs_hint: "Fiecare pornire a centralei și a climelor. Pauzele mai scurte de 10 minute se numără la aceeași pornire. Filtrează după perioadă, aparat și scop; ultimul rând adună ce e afișat. Sortate după oră, pornirile sunt grupate pe zile (atinge o zi ca s-o deschizi); sortate după orice altă coloană, apar toate zilele împreună. Atinge o pornire cu mai multe aprinderi ca să le vezi.",
    run_start: "De la – până la",
    run_time: "A ars",
    run_device: "Aparat",
    run_for: "Pentru",
    run_use: "Consum",
    run_cost: "Cost",
    run_heating: "Încălzire",
    run_hot_water: "Apă caldă",
    run_mixed: "Încălzire + apă caldă",
    run_cycles: "porniri",
    run_details: "Atinge pentru fiecare pornire",
    run_all: "Toate",
    run_period: "Perioada",
    run_p_all: "Tot",
    run_p_7: "Ultimele 7 zile",
    run_p_30: "Ultimele 30 de zile",
    run_total: "Total",
    run_none: "Nicio pornire pentru filtrul ales.",
    run_more: "Arată mai multe",
    run_count: "porniri",
    run_now: "merge acum",
    no_runs: "Pornirile apar aici de la versiunea 0.9.2.",
    presets: { schedule: "Program", comfort: "Confort", eco: "Eco", away: "Plecat", boost: "Boost" },
  },
};

const ICONS = { house: "mdi:home-thermometer", ac: "mdi:air-conditioner", trv: "mdi:radiator", mixed: "mdi:radiator" };
const PRESETS = ["schedule", "comfort", "eco", "away", "boost"];

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const num = (v) => {
  const n = parseFloat(v);
  return Number.isFinite(n) ? n : null;
};

const fmtT = (v, digits = 1) => (v === null || v === undefined ? "–" : `${Number(v).toFixed(digits)}°`);

class HeatWisePanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._houses = null;
    this._idx = 0;
    this._history = null;
    this._confirm = null;
    this._pending = {};
    this._sig = "";
    this._raf = null;
    this.shadowRoot.addEventListener("click", (ev) => this._onClick(ev));
    this.shadowRoot.addEventListener("change", (ev) => {
      const el = ev.target.closest("select[data-act]");
      if (!el) return;
      const map = { "run-period": "_runPeriod", "run-device": "_runDevice", "run-kind": "_runKind" };
      if (map[el.dataset.act]) {
        this[map[el.dataset.act]] = el.value;
        this._runLimit = 30;
        this._schedule(true);
      }
    });
    this.shadowRoot.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" && ev.target?.id === "meter") this._saveMeter(ev.target.dataset.entity);
    });
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._load();
    this._schedule();
  }

  set narrow(v) {
    this._narrow = v;
    this._schedule(true);
  }

  set panel(_p) {}

  connectedCallback() {
    this._timer = setInterval(() => this._load(), 60000);
    this._htimer = setInterval(() => this._loadHistory(), 300000);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    clearInterval(this._htimer);
  }

  get _t() {
    const lang = (this._house?.language || this._hass?.language || "en").slice(0, 2);
    return STR[lang] || STR.en;
  }

  get _house() {
    return this._houses?.[this._idx] || null;
  }

  _st(id) {
    return id ? this._hass?.states?.[id] : undefined;
  }

  async _load() {
    if (!this._hass) return;
    try {
      const res = await this._hass.callWS({ type: "heatwise/status" });
      this._houses = res.houses || [];
      if (this._idx >= this._houses.length) this._idx = 0;
      this._error = null;
    } catch (err) {
      this._error = err?.message || String(err);
    }
    this._schedule(true);
    if (!this._history) this._loadHistory();
  }

  async _loadHistory() {
    const h = this._house;
    if (!h || !this._hass) return;
    const house = h.zones.find((z) => z.kind === "house");
    const ids = [house?.climate, h.entities.boiler_target, h.outdoor, h.entities.burner_running].filter(Boolean);
    try {
      const start = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
      const res = await this._hass.callWS({
        type: "history/history_during_period",
        start_time: start,
        entity_ids: ids,
        minimal_response: false,
        no_attributes: false,
        significant_changes_only: false,
      });
      this._history = { res, ids: { house: house?.climate, target: h.entities.boiler_target, outdoor: h.outdoor, burner: h.entities.burner_running } };
    } catch (_e) {
      this._history = { res: {}, ids: {} };
    }
    this._schedule(true);
  }

  _schedule(force = false) {
    if (force) this._sig = "";
    if (this._raf) return;
    this._raf = requestAnimationFrame(() => {
      this._raf = null;
      this._render();
    });
  }

  _signature() {
    const h = this._house;
    if (!h) return `none-${this._error}-${!!this._houses}`;
    const ids = [...h.zones.map((z) => z.climate), ...Object.values(h.entities), h.outdoor];
    return ids.map((id) => this._st(id)?.last_updated || "").join("|") + `|${this._confirm}|${this._narrow}|${this._idx}`;
  }

  /* ------------------------------------------------------------ actions */
  _call(domain, service, data) {
    return this._hass.callService(domain, service, data);
  }

  _onClick(ev) {
    const el = ev.target.closest("[data-act]");
    if (!el) return;
    const { act, entity, value } = el.dataset;
    if (act === "preset") this._call("climate", "set_preset_mode", { entity_id: entity, preset_mode: value });
    else if (act === "temp") this._nudge(entity, parseFloat(value));
    else if (act === "power") this._call("climate", "set_hvac_mode", { entity_id: entity, hvac_mode: value });
    else if (act === "house") {
      this._idx = parseInt(value, 10);
      this._history = null;
      this._loadHistory();
      this._schedule(true);
    } else if (act === "run-open") {
      this._openRuns = this._openRuns || new Set();
      if (this._openRuns.has(value)) this._openRuns.delete(value);
      else this._openRuns.add(value);
      this._schedule(true);
    } else if (act === "run-sort") {
      const cur = this._runSort || { key: "start", dir: -1 };
      this._runSort = cur.key === value ? { key: value, dir: -cur.dir } : { key: value, dir: -1 };
      this._runLimit = 30;
      this._schedule(true);
    } else if (act === "run-more") {
      this._runLimit = (this._runLimit || 30) + 30;
      this._schedule(true);
    } else if (act === "run-day") {
      this._openDays = this._openDays || new Set();
      if (this._openDays.has(value)) this._openDays.delete(value);
      else this._openDays.add(value);
      this._schedule(true);
    } else if (act === "run-device") {
      this._runDevice = value;
      this._schedule(true);
    } else if (act === "control") this._toggleControl(entity, value === "on");
    else if (act === "use_ac") this._call("switch", value === "on" ? "turn_on" : "turn_off", { entity_id: entity });
    else if (act === "meter") this._saveMeter(entity);
  }

  async _saveMeter(entity) {
    const input = this.shadowRoot.querySelector("#meter");
    if (!input || !entity) return;
    const value = parseFloat(String(input.value).trim().replace(/\s/g, "").replace(",", "."));
    if (!Number.isFinite(value) || value < 0) {
      this._meterMsg = { ok: false, text: this._t.meter_bad };
      this._schedule(true);
      return;
    }
    try {
      await this._call("number", "set_value", { entity_id: entity, value });
      input.value = "";
      this._meterMsg = { ok: true, text: this._t.meter_saved };
    } catch (err) {
      this._meterMsg = { ok: false, text: err?.message || String(err) };
    }
    this._schedule(true);
  }

  _toggleControl(entity, turnOn) {
    if (!turnOn) {
      this._call("switch", "turn_off", { entity_id: entity });
      return;
    }
    if (this._confirm !== "control") {
      this._confirm = "control";
      clearTimeout(this._confirmTimer);
      this._confirmTimer = setTimeout(() => {
        this._confirm = null;
        this._schedule(true);
      }, 5000);
      this._schedule(true);
      return;
    }
    this._confirm = null;
    this._call("switch", "turn_on", { entity_id: entity });
    this._schedule(true);
  }

  _nudge(entity, direction) {
    // Everything in the unit Home Assistant shows (°C or °F): the climate entity
    // gives its own limits and step, already converted.
    const a = this._st(entity)?.attributes || {};
    const min = num(a.min_temp) ?? (this._fahrenheit ? 41 : 5);
    const max = num(a.max_temp) ?? (this._fahrenheit ? 86 : 30);
    const step = num(a.target_temp_step) || (this._fahrenheit ? 1 : 0.5);
    const base =
      this._pending[entity]?.value ?? num(a.temperature) ?? num(a.current_temperature) ?? (min + max) / 2;
    const raw = Math.round((base + Math.sign(direction) * step) / step) * step;
    const value = Math.min(max, Math.max(min, Number(raw.toFixed(2))));
    clearTimeout(this._pending[entity]?.timer);
    const timer = setTimeout(() => {
      delete this._pending[entity];
      this._call("climate", "set_temperature", { entity_id: entity, temperature: value });
    }, 700);
    this._pending[entity] = { value, timer };
    this._schedule(true);
  }

  /* ------------------------------------------------------------- render */
  _render() {
    if (!this._hass) return;
    const sig = this._signature();
    if (sig === this._sig) return;
    this._sig = sig;
    const t = this._t;
    let body;
    if (this._error) body = `<div class="empty">${esc(this._error)}</div>`;
    else if (!this._houses) body = `<div class="empty">${t.loading}</div>`;
    else if (!this._houses.length) body = `<div class="empty">${esc(t.no_house)}</div>`;
    else body = this._renderHouse(this._house);

    // keep what is being typed in the meter field across re-renders
    const typing = this.shadowRoot.querySelector("#meter");
    const kept = typing ? { v: typing.value, f: this.shadowRoot.activeElement === typing } : null;

    this.shadowRoot.innerHTML = `<style>${CSS}</style>
      <div class="toolbar">
        <ha-menu-button></ha-menu-button>
        <div class="title"><ha-icon icon="mdi:radiator"></ha-icon>${t.title}</div>
        ${this._houses && this._houses.length > 1 ? `<div class="tabs">${this._houses
          .map((h, i) => `<button class="tab ${i === this._idx ? "active" : ""}" data-act="house" data-value="${i}">${esc(h.name)}</button>`)
          .join("")}</div>` : ""}
      </div>
      <div class="content">${body}</div>`;
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
    const meter = this.shadowRoot.querySelector("#meter");
    if (meter && kept) {
      meter.value = kept.v;
      if (kept.f) meter.focus();
    }
  }

  _renderHouse(h) {
    const t = this._t;
    const e = h.entities;
    const control = this._st(e.control);
    const controlling = control?.state === "on";
    const decision = this._st(e.decision);
    const source = this._st(e.heat_source);
    const home = this._st(e.anyone_home);
    const house = h.zones.find((z) => z.kind === "house");
    const rooms = h.zones.filter((z) => z.kind !== "house");

    const statusPill = controlling
      ? `<span class="pill ok"><ha-icon icon="mdi:robot"></ha-icon>${t.controlling}</span>`
      : `<span class="pill warn"><ha-icon icon="mdi:eye-outline"></ha-icon>${t.observing}</span>`;
    const controlBtn = e.control
      ? controlling
        ? `<button class="btn ghost" data-act="control" data-entity="${e.control}" data-value="off">${t.stop_control}</button>`
        : `<button class="btn ${this._confirm === "control" ? "danger" : "primary"}" data-act="control" data-entity="${e.control}" data-value="on">${this._confirm === "control" ? t.confirm_control : t.take_control}</button>`
      : "";

    const pills = [statusPill];
    if (source) {
      const isAc = source.state === "ac";
      pills.push(`<span class="pill ${isAc ? "ac" : "heat"}"><ha-icon icon="${isAc ? "mdi:air-conditioner" : "mdi:fire"}"></ha-icon>${isAc ? t.ac : t.boiler}</span>`);
    }
    if (home && home.state !== "unavailable") {
      pills.push(`<span class="pill"><ha-icon icon="${home.state === "on" ? "mdi:home-account" : "mdi:home-outline"}"></ha-icon>${home.state === "on" ? t.home : t.nobody}</span>`);
    }

    return `
      <div class="status">
        <div class="pills">${pills.join("")}</div>
        <div class="status-actions">
          ${e.use_ac ? this._switch(e.use_ac, t.use_ac, "use_ac") : ""}
          ${controlBtn}
        </div>
      </div>
      ${!controlling ? `<div class="hint">${t.observing_hint}</div>` : ""}
      ${house ? this._renderHero(house, decision) : ""}
      ${this._renderStats(h, source)}
      ${this._renderUsage(h)}
      ${this._renderRuns(h)}
      ${rooms.length ? `<h2>${t.zones}</h2><div class="grid">${rooms.map((z) => this._renderZone(z)).join("")}</div>` : ""}
      <h2>${t.chart}</h2>
      <div class="card chart-card">${this._renderChart()}</div>`;
  }

  _switch(entity, label, act) {
    const st = this._st(entity);
    const on = st?.state === "on";
    return `<button class="toggle ${on ? "on" : ""}" data-act="${act}" data-entity="${entity}" data-value="${on ? "off" : "on"}">
      <span class="knob"></span>${esc(label)}</button>`;
  }

  get _fahrenheit() {
    return this._hass?.config?.unit_system?.temperature === "°F";
  }

  _targetOf(zone) {
    const st = this._st(zone.climate);
    return this._pending[zone.climate]?.value ?? num(st?.attributes?.temperature);
  }

  _presetRow(zone) {
    const st = this._st(zone.climate);
    const cur = st?.attributes?.preset_mode;
    return `<div class="presets">${PRESETS.map(
      (p) => `<button class="chip ${cur === p ? "active" : ""}" data-act="preset" data-entity="${zone.climate}" data-value="${p}">${this._t.presets[p]}</button>`
    ).join("")}</div>`;
  }

  _actionBadge(st) {
    const t = this._t;
    if (!st || st.state === "off") return `<span class="badge off">${t.stopped}</span>`;
    if (st.attributes.hvac_action === "heating") return `<span class="badge heating"><ha-icon icon="mdi:fire"></ha-icon>${t.heating}</span>`;
    return `<span class="badge">${t.idle}</span>`;
  }

  _manual(st) {
    const until = st?.attributes?.manual_until;
    if (!until) return "";
    const d = new Date(until);
    const time = d.toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
    return `<div class="manual"><ha-icon icon="mdi:hand-back-right-outline"></ha-icon>${this._t.manual_until} ${time}</div>`;
  }

  _tempControl(zone, big = false) {
    const target = this._targetOf(zone);
    return `<div class="tempctl ${big ? "big" : ""}">
      <button class="round" data-act="temp" data-entity="${zone.climate}" data-value="-1" aria-label="-">−</button>
      <div class="target"><span class="label">${this._t.target}</span><span class="val">${fmtT(target)}</span></div>
      <button class="round" data-act="temp" data-entity="${zone.climate}" data-value="1" aria-label="+">+</button>
    </div>`;
  }

  _powerBtn(zone, st) {
    const on = st && st.state !== "off";
    return `<button class="icon-btn ${on ? "on" : ""}" data-act="power" data-entity="${zone.climate}" data-value="${on ? "off" : "heat"}" title="${on ? this._t.on : this._t.off}">
      <ha-icon icon="mdi:power"></ha-icon></button>`;
  }

  _renderHero(zone, decision) {
    const st = this._st(zone.climate);
    const cur = num(st?.attributes?.current_temperature);
    const text = decision?.state && decision.state !== "unknown" ? decision.state : st?.attributes?.explanation || "";
    return `<div class="card hero">
      <div class="hero-main">
        <div class="hero-head"><ha-icon icon="${ICONS.house}"></ha-icon><span>${esc(zone.name)}</span>${this._actionBadge(st)}${this._powerBtn(zone, st)}</div>
        <div class="hero-temp">${fmtT(cur)}</div>
        <div class="decision"><ha-icon icon="mdi:head-lightbulb-outline"></ha-icon><span>${esc(text)}</span></div>
        ${this._manual(st)}
      </div>
      <div class="hero-side">
        ${this._tempControl(zone, true)}
        ${this._presetRow(zone)}
      </div>
    </div>`;
  }

  _renderStats(h, source) {
    const t = this._t;
    const tiles = [];
    const out = this._st(h.outdoor);
    if (out) {
      const v = h.outdoor.startsWith("weather.") ? num(out.attributes.temperature) : num(out.state);
      tiles.push(this._tile("mdi:thermometer", t.outdoor, fmtT(v)));
    }
    const bt = this._st(h.entities.boiler_target);
    if (bt) tiles.push(this._tile("mdi:thermostat", t.boiler_target, fmtT(num(bt.state))));
    const rt = this._st(h.entities.burner_runtime);
    if (rt) {
      const hours = num(rt.state) || 0;
      const hh = Math.floor(hours);
      const mm = Math.round((hours - hh) * 60);
      const burning = this._st(h.entities.burner_running)?.state === "on";
      tiles.push(this._tile("mdi:fire", t.burner_today, `${hh} h ${String(mm).padStart(2, "0")} min`, burning ? `<span class="live"></span>${t.burning}` : ""));
    }
    if (source) {
      const a = source.attributes;
      if (a.estimated_cop) tiles.push(this._tile("mdi:air-conditioner", t.cop, Number(a.estimated_cop).toFixed(1)));
      if (a.gas_cost_per_kwh_heat && a.ac_cost_per_kwh_heat) {
        tiles.push(this._tile("mdi:cash", t.cost, `${Number(a.ac_cost_per_kwh_heat).toFixed(2)} AC`, `${Number(a.gas_cost_per_kwh_heat).toFixed(2)} ${t.gas}`));
      }
    }
    return tiles.length ? `<div class="stats">${tiles.join("")}</div>` : "";
  }

  _renderUsage(h) {
    const t = this._t;
    const p = h.periods || {};
    const val = (kind, period) => {
      const st = this._st(p[kind]?.[period]);
      if (!st || st.state === "unavailable" || st.state === "unknown") return null;
      return { v: num(st.state), unit: st.attributes.unit_of_measurement || "" };
    };
    const cell = (amount, cost) => {
      if (!amount && !cost) return `<td class="muted">–</td>`;
      const a = amount && amount.v !== null ? `${amount.v.toFixed(amount.unit === "m³" ? 2 : 1)} ${esc(amount.unit)}` : "";
      const c = cost && cost.v !== null ? `${cost.v.toFixed(2)} ${esc(cost.unit)}` : "";
      return `<td><div class="amt">${c || a}</div>${c && a ? `<div class="sub">${a}</div>` : ""}</td>`;
    };
    const periods = ["today", "month", "year"];
    const rows = [];
    const split = h.hot_water_split && p.hot_water?.today && this._st(p.hot_water.today);
    const minus = (a, b) => (a && a.v !== null ? { v: Math.max(0, a.v - (b?.v || 0)), unit: a.unit } : a);
    if (p.gas?.today && this._st(p.gas.today)) {
      if (split) {
        rows.push(`<tr><th><ha-icon icon="mdi:radiator"></ha-icon>${t.gas_heating}</th>${periods
          .map((x) => cell(minus(val("gas", x), val("hot_water", x)), minus(val("gas_cost", x), val("hot_water_cost", x))))
          .join("")}</tr>`);
      } else {
        rows.push(`<tr><th><ha-icon icon="mdi:meter-gas"></ha-icon>${t.gas_row}</th>${periods.map((x) => cell(val("gas", x), val("gas_cost", x))).join("")}</tr>`);
      }
    }
    if (p.ac_energy?.today && this._st(p.ac_energy.today)) {
      rows.push(`<tr><th><ha-icon icon="mdi:air-conditioner"></ha-icon>${t.ac_power}</th>${periods.map((x) => cell(val("ac_energy", x), val("ac_cost", x))).join("")}</tr>`);
    }
    if (!rows.length) return "";
    if (p.heating_cost?.today && this._st(p.heating_cost.today)) {
      rows.push(`<tr class="total"><th><ha-icon icon="mdi:cash"></ha-icon>${t.total}</th>${periods.map((x) => cell(null, val("heating_cost", x))).join("")}</tr>`);
    }
    if (split) {
      rows.push(`<tr class="extra"><th><ha-icon icon="mdi:water-boiler"></ha-icon>${t.hot_water}</th>${periods.map((x) => cell(val("hot_water", x), val("hot_water_cost", x))).join("")}</tr>`);
    }
    return `<h2>${t.usage}</h2>
      <div class="card usage"><table>
        <thead><tr><th></th>${periods.map((x) => `<th>${t[x]}</th>`).join("")}</tr></thead>
        <tbody>${rows.join("")}</tbody></table>
        <div class="note">${t.estimate_note}</div>
        ${this._renderMeter(h)}</div>`;
  }

  _renderRuns(h) {
    const t = this._t;
    const all = h.runs || [];
    const lang = (h.language && h.language !== "auto" ? h.language : this._hass?.language || "en").slice(0, 2);
    if (!all.length) return `<h2>${t.runs}</h2><div class="card"><div class="note">${t.no_runs}</div></div>`;
    const sort = this._runSort || { key: "start", dir: -1 };
    const filter = this._runDevice || "all";
    const openDays = this._openDays || new Set();
    const hm = (iso) => new Date(iso).toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
    const fmtDur = (s) => {
      const m = Math.round(s / 60);
      return m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} min` : `${Math.max(m, 1)} min`;
    };
    const devLabel = (r) => (r.is_ac ? `${t.ac} ${r.device_name}` : t.boiler);
    const kindLabel = (r) => (r.is_ac ? t.run_heating : { heating: t.run_heating, hot_water: t.run_hot_water, mixed: t.run_mixed }[r.kind]);
    const money = (v) => `${Number(v).toFixed(2)} ${esc(h.currency || "")}`;
    // device filter
    const devices = [...new Map(all.map((r) => [r.device, devLabel(r)])).entries()];
    const period = this._runPeriod || "all";
    const kindF = this._runKind || "all";
    const startOfDay = (offset) => { const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() - offset); return d.getTime(); };
    const from = { today: startOfDay(0), yesterday: startOfDay(1), d7: startOfDay(6), d30: startOfDay(29), all: 0 }[period] ?? 0;
    const to = period === "yesterday" ? startOfDay(0) : Infinity;
    const runs = all.filter((r) => {
      const ms = new Date(r.start).getTime();
      if (ms < from || ms >= to) return false;
      if (filter !== "all" && r.device !== filter) return false;
      if (kindF !== "all" && (r.is_ac ? "heating" : r.kind) !== kindF) return false;
      return true;
    });
    // sort inside each day
    const val = {
      start: (r) => new Date(r.start).getTime(),
      on_s: (r) => r.on_s,
      device: (r) => devLabel(r),
      kind: (r) => kindLabel(r),
      amount: (r) => r.amount,
      cost: (r) => r.cost ?? -1,
    }[sort.key] || ((r) => new Date(r.start).getTime());
    const cmp = (a, b) => {
      const x = val(a), y = val(b);
      return (typeof x === "string" ? x.localeCompare(y) : x - y) * sort.dir;
    };
    // group by day
    const dayKey = (iso) => {
      const d = new Date(iso);
      return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    };
    const today = dayKey(new Date().toISOString());
    const yday = dayKey(new Date(Date.now() - 86400000).toISOString());
    const groups = new Map();
    for (const r of runs) {
      const k = dayKey(r.start);
      if (!groups.has(k)) groups.set(k, []);
      groups.get(k).push(r);
    }
    const now = Date.now();
    const flat = sort.key !== "start";
    const dayShort = (iso) => {
      const k = dayKey(iso);
      if (k === today) return "";
      if (k === yday) return `${t.yesterday} `;
      return `${new Date(iso).toLocaleDateString(lang, { day: "numeric", month: "short" })} `;
    };
    const row = (r) => {
      const live = now - new Date(r.end).getTime() < 120000;
      const segs = r.segments || [[r.start, r.end]];
      const key = `${r.device}|${r.start}`;
      const open = this._openRuns?.has(key);
      const why = r.kind === "hot_water" ? "" : [r.reason_text, ...(r.is_ac ? [] : r.zones || [])].filter(Boolean).map(esc).join(" · ");
      const use = `${Number(r.amount).toFixed(r.unit === "m³" ? 3 : 2)} ${r.unit}`;
      const cost = r.cost === null || r.cost === undefined ? "–" : money(r.cost);
      const cycles = segs.length > 1 ? `<div class="sub">${segs.length} ${t.run_cycles}</div>` : "";
      const detail = segs.length > 1 && open
        ? `<tr class="segs"><td colspan="6">${segs.map((x) => `<span>${hm(x[0])} – ${hm(x[1])} (${fmtDur((new Date(x[1]) - new Date(x[0])) / 1000)})</span>`).join("")}</td></tr>`
        : "";
      const icon = r.is_ac ? "mdi:air-conditioner" : r.kind === "hot_water" ? "mdi:water-boiler" : "mdi:fire";
      return `<tr class="${segs.length > 1 ? "clickable" : ""}" ${segs.length > 1 ? `data-act="run-open" data-value="${esc(key)}" title="${t.run_details}"` : ""}>
        <td>${flat ? dayShort(r.start) : ""}${hm(r.start)} – ${live ? "…" : hm(r.end)}${live ? `<div class="sub live">${t.run_now}</div>` : ""}</td>
        <td>${fmtDur(r.on_s)}${cycles}</td>
        <td><ha-icon icon="${icon}"></ha-icon> ${esc(devLabel(r))}</td>
        <td>${kindLabel(r)}${why ? `<div class="sub">${why}</div>` : ""}</td>
        <td>${use}</td>
        <td><div class="amt">${cost}</div></td></tr>${detail}`;
    };
    const keys = [...groups.keys()].sort().reverse();
    if (sort.dir === 1) keys.reverse();
    const limit = this._runLimit || 30;
    const sortedAll = flat ? runs.slice().sort(cmp) : [];
    const body = flat ? sortedAll.slice(0, limit).map(row) : keys.map((k) => {
      const list = groups.get(k).slice().sort(cmp);
      const isToday = k === today;
      const open = isToday ? !openDays.has(`-${k}`) : openDays.has(k);
      const d = new Date(`${k}T12:00:00`);
      const label = isToday ? t.today : k === yday ? t.yesterday : d.toLocaleDateString(lang, { weekday: "short", day: "numeric", month: "short" });
      const gas = list.filter((r) => r.unit === "m³").reduce((a, r) => a + r.amount, 0);
      const kwh = list.filter((r) => r.unit === "kWh").reduce((a, r) => a + r.amount, 0);
      const cost = list.reduce((a, r) => a + (r.cost || 0), 0);
      const burn = list.filter((r) => !r.is_ac).reduce((a, r) => a + r.on_s, 0);
      const parts = [`${list.length} ${t.run_count}`];
      if (burn) parts.push(`${t.boiler} ${fmtDur(burn)}`);
      if (gas) parts.push(`${gas.toFixed(2)} m³`);
      if (kwh) parts.push(`${kwh.toFixed(2)} kWh`);
      const head = `<tr class="day" data-act="run-day" data-value="${isToday ? `-${k}` : k}">
        <td colspan="5"><ha-icon icon="${open ? "mdi:chevron-down" : "mdi:chevron-right"}"></ha-icon> <b>${label}</b> <span class="sub">${parts.join(" · ")}</span></td>
        <td><div class="amt">${money(cost)}</div></td></tr>`;
      return head + (open ? list.map(row).join("") : "");
    });
    const th = (key, label) => {
      const on = sort.key === key;
      const arrow = on ? (sort.dir === 1 ? " ▲" : " ▼") : "";
      return `<th class="sortable ${on ? "on" : ""}" data-act="run-sort" data-value="${key}">${label}${arrow}</th>`;
    };
    const sel = (act, cur, opts, label) => `<label class="flt"><span>${label}</span><select data-act="${act}">${opts
      .map(([v, n]) => `<option value="${esc(v)}" ${v === cur ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>`;
    const chips = `<div class="filters">
      ${sel("run-period", period, [["all", t.run_p_all], ["today", t.today], ["yesterday", t.yesterday], ["d7", t.run_p_7], ["d30", t.run_p_30]], t.run_period)}
      ${sel("run-device", filter, [["all", t.run_all], ...devices], t.run_device)}
      ${sel("run-kind", kindF, [["all", t.run_all], ["heating", t.run_heating], ["hot_water", t.run_hot_water], ["mixed", t.run_mixed]], t.run_for)}
    </div>`;
    const tGas = runs.filter((r) => r.unit === "m³").reduce((a, r) => a + r.amount, 0);
    const tKwh = runs.filter((r) => r.unit === "kWh").reduce((a, r) => a + r.amount, 0);
    const tCost = runs.reduce((a, r) => a + (r.cost || 0), 0);
    const tBurn = runs.reduce((a, r) => a + r.on_s, 0);
    const tUse = [tGas ? `${tGas.toFixed(3)} m³` : "", tKwh ? `${tKwh.toFixed(2)} kWh` : ""].filter(Boolean).join("<br>") || "–";
    const foot = `<tfoot><tr><td>${t.run_total} · ${runs.length} ${t.run_count}</td><td>${fmtDur(tBurn)}</td><td></td><td></td><td>${tUse}</td><td><div class="amt">${money(tCost)}</div></td></tr></tfoot>`;
    if (!runs.length) body.push(`<tr><td colspan="6" class="sub">${t.run_none}</td></tr>`);
    return `<h2>${t.runs}</h2>
      <div class="card usage runs">${chips}<table>
        <thead><tr>${th("start", t.run_start)}${th("on_s", t.run_time)}${th("device", t.run_device)}${th("kind", t.run_for)}${th("amount", t.run_use)}${th("cost", t.run_cost)}</tr></thead>
        <tbody>${body.join("")}</tbody>${foot}</table>
        ${flat && sortedAll.length > limit ? `<button class="more" data-act="run-more">${t.run_more} (${sortedAll.length - limit})</button>` : ""}
        <div class="note">${t.runs_hint}</div></div>`;
  }

  _renderMeter(h) {
    const id = h.entities?.meter_reading;
    const st = this._st(id);
    if (!st) return "";
    const t = this._t;
    const last = num(st.state);
    const msg = this._meterMsg ? `<div class="meter-msg ${this._meterMsg.ok ? "ok" : "bad"}">${esc(this._meterMsg.text)}</div>` : "";
    return `<div class="meter">
        <label for="meter"><ha-icon icon="mdi:meter-gas-outline"></ha-icon>${t.meter}</label>
        <input id="meter" type="text" inputmode="decimal" autocomplete="off" data-entity="${id}"
          placeholder="${last !== null ? esc(last.toFixed(3)) : ""}">
        <button class="btn primary" data-act="meter" data-entity="${id}">${t.meter_save}</button>
      </div>
      <div class="note">${t.meter_hint}</div>${msg}`;
  }

  _tile(icon, label, value, sub = "") {
    return `<div class="card tile"><ha-icon icon="${icon}"></ha-icon><div><div class="tile-label">${esc(label)}</div><div class="tile-val">${esc(value)}</div>${sub ? `<div class="tile-sub">${sub}</div>` : ""}</div></div>`;
  }

  _renderZone(zone) {
    const st = this._st(zone.climate);
    const a = st?.attributes || {};
    const cur = num(a.current_temperature);
    const target = this._targetOf(zone);
    const behind = cur !== null && target !== null && cur < target - (this._fahrenheit ? 0.5 : 0.3);
    return `<div class="card zone ${behind ? "cold" : ""}">
      <div class="zone-head">
        <ha-icon icon="${ICONS[zone.kind] || ICONS.trv}"></ha-icon>
        <span class="zone-name">${esc(zone.name)}</span>
        ${this._actionBadge(st)}
        ${this._powerBtn(zone, st)}
      </div>
      <div class="zone-temps"><span class="zone-now">${fmtT(cur)}</span></div>
      <div class="zone-why">${esc(a.explanation || "")}</div>
      ${this._manual(st)}
      ${this._tempControl(zone)}
      ${this._presetRow(zone)}
    </div>`;
  }

  /* -------------------------------------------------------------- chart */
  _series(entityId, pick) {
    const rows = this._history?.res?.[entityId] || [];
    const pts = [];
    for (const r of rows) {
      const v = pick(r);
      const ts = (r.lu ?? r.lc) * 1000;
      if (Number.isFinite(ts)) pts.push([ts, v]);
    }
    return pts;
  }

  _renderChart() {
    const t = this._t;
    if (!this._history) return `<div class="empty small">${t.loading}</div>`;
    const ids = this._history.ids;
    const room = this._series(ids.house, (r) => num(r.a?.current_temperature)).filter((p) => p[1] !== null);
    const target = this._series(ids.target, (r) => num(r.s)).filter((p) => p[1] !== null);
    const outdoor = ids.outdoor
      ? this._series(ids.outdoor, (r) => (ids.outdoor.startsWith("weather.") ? num(r.a?.temperature) : num(r.s))).filter((p) => p[1] !== null)
      : [];
    const burner = ids.burner ? this._series(ids.burner, (r) => r.s === "on") : [];
    if (room.length < 2 && target.length < 2) return `<div class="empty small">${t.no_history}</div>`;

    const now = Date.now();
    const x0 = now - 24 * 3600 * 1000;
    const vals = [...room, ...target, ...outdoor].map((p) => p[1]);
    let lo = Math.floor(Math.min(...vals) - 1);
    let hi = Math.ceil(Math.max(...vals) + 1);
    if (hi - lo < 4) hi = lo + 4;
    const W = 1000;
    const H = 240;
    const X = (ts) => ((Math.max(ts, x0) - x0) / (now - x0)) * W;
    const Y = (v) => H - ((v - lo) / (hi - lo)) * H;
    const step = (pts) => {
      if (!pts.length) return "";
      let d = `M${X(pts[0][0]).toFixed(1)},${Y(pts[0][1]).toFixed(1)}`;
      for (let i = 1; i < pts.length; i++) d += ` H${X(pts[i][0]).toFixed(1)} V${Y(pts[i][1]).toFixed(1)}`;
      return d + ` H${W}`;
    };
    const line = (pts) => {
      if (!pts.length) return "";
      return pts.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ") + ` L${W},${Y(pts[pts.length - 1][1]).toFixed(1)}`;
    };
    let bands = "";
    for (let i = 0; i < burner.length; i++) {
      if (!burner[i][1]) continue;
      const end = i + 1 < burner.length ? burner[i + 1][0] : now;
      const a = X(burner[i][0]);
      const b = X(end);
      if (b > a) bands += `<rect x="${a.toFixed(1)}" y="0" width="${(b - a).toFixed(1)}" height="${H}" class="band"/>`;
    }
    const grid = [];
    const yl = [];
    const stepY = hi - lo > 10 ? 4 : 2;
    for (let v = Math.ceil(lo / stepY) * stepY; v <= hi; v += stepY) {
      grid.push(`<line x1="0" x2="${W}" y1="${Y(v).toFixed(1)}" y2="${Y(v).toFixed(1)}" class="grid"/>`);
      yl.push(`<span class="ylab" style="top:${((Y(v) / H) * 100).toFixed(2)}%">${v}°</span>`);
    }
    const xl = [];
    for (let k = 0; k <= 4; k += this._narrow ? 2 : 1) {
      const ts = x0 + (k * (now - x0)) / 4;
      const label = new Date(ts).toLocaleTimeString(this._hass.language || undefined, { hour: "2-digit", minute: "2-digit" });
      xl.push(`<span class="xlab" style="left:${k * 25}%">${label}</span>`);
    }
    const legend = [
      `<span class="lg"><i class="sw room"></i>${t.room_temp}</span>`,
      `<span class="lg"><i class="sw target"></i>${t.target_line}</span>`,
      outdoor.length ? `<span class="lg"><i class="sw outdoor"></i>${t.outdoor}</span>` : "",
      burner.length ? `<span class="lg"><i class="sw band"></i>${t.burner_on}</span>` : "",
    ].join("");
    return `<div class="legend">${legend}</div>
      <div class="chart">
        <div class="ylabels">${yl.join("")}</div>
        <div class="plot">
          <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
            ${bands}${grid.join("")}
            <path d="${line(outdoor)}" class="outdoor"/>
            <path d="${step(target)}" class="target"/>
            <path d="${line(room)}" class="room"/>
          </svg>
          <div class="xlabels">${xl.join("")}</div>
        </div>
      </div>`;
  }
}

const CSS = `
  :host { display:block; min-height:100%; background:var(--primary-background-color); color:var(--primary-text-color);
    --hw-heat: var(--state-climate-heat-color, #ff8a3d); --hw-ac: var(--state-climate-cool-color, #3b9fe8);
    --hw-ok: var(--success-color, #43a047); --hw-warn: var(--warning-color, #f5a623);
    --hw-radius: var(--ha-card-border-radius, 16px); font-family: var(--paper-font-body1_-_font-family, inherit); }
  * { box-sizing:border-box; }
  .toolbar { display:flex; align-items:center; gap:8px; height:var(--header-height, 56px); padding:0 12px;
    background:var(--app-header-background-color, var(--primary-background-color)); color:var(--app-header-text-color, var(--primary-text-color));
    border-bottom:1px solid var(--divider-color); position:sticky; top:0; z-index:2; }
  .title { display:flex; align-items:center; gap:8px; font-size:20px; font-weight:500; }
  .title ha-icon { color:var(--hw-heat); }
  .tabs { margin-left:auto; display:flex; gap:6px; }
  .tab { border:1px solid var(--divider-color); background:none; color:inherit; padding:6px 12px; border-radius:999px; cursor:pointer; font:inherit; }
  .tab.active { background:var(--primary-color); border-color:var(--primary-color); color:var(--text-primary-color, #fff); }
  .content { max-width:1200px; margin:0 auto; padding:16px; }
  h2 { font-size:15px; font-weight:500; color:var(--secondary-text-color); text-transform:uppercase; letter-spacing:.06em; margin:24px 4px 10px; }
  .card { background:var(--ha-card-background, var(--card-background-color)); border-radius:var(--hw-radius);
    border:1px solid var(--ha-card-border-color, var(--divider-color)); box-shadow:var(--ha-card-box-shadow, none); padding:16px; }
  .empty { padding:48px 16px; text-align:center; color:var(--secondary-text-color); }
  .empty.small { padding:32px 8px; }
  .status { display:flex; flex-wrap:wrap; gap:12px; align-items:center; justify-content:space-between; margin-bottom:8px; }
  .pills { display:flex; flex-wrap:wrap; gap:8px; }
  .pill { display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:999px; font-size:14px;
    background:var(--secondary-background-color); color:var(--primary-text-color); }
  .pill ha-icon { --mdc-icon-size:18px; }
  .pill.ok { background:color-mix(in srgb, var(--hw-ok) 18%, transparent); color:var(--hw-ok); }
  .pill.warn { background:color-mix(in srgb, var(--hw-warn) 18%, transparent); color:var(--hw-warn); }
  .pill.heat { background:color-mix(in srgb, var(--hw-heat) 18%, transparent); color:var(--hw-heat); }
  .pill.ac { background:color-mix(in srgb, var(--hw-ac) 18%, transparent); color:var(--hw-ac); }
  .status-actions { display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
  .hint { color:var(--secondary-text-color); font-size:13px; margin:0 4px 12px; }
  .btn { border:none; border-radius:999px; padding:9px 16px; font:inherit; font-weight:500; cursor:pointer; }
  .btn.primary { background:var(--primary-color); color:var(--text-primary-color, #fff); }
  .btn.danger { background:var(--hw-heat); color:#fff; }
  .btn.ghost { background:none; border:1px solid var(--divider-color); color:var(--primary-text-color); }
  .toggle { display:inline-flex; align-items:center; gap:8px; background:none; border:none; color:inherit; font:inherit; cursor:pointer; padding:4px; }
  .toggle .knob { width:36px; height:20px; border-radius:10px; background:var(--disabled-color, #9e9e9e); position:relative; transition:background .2s; }
  .toggle .knob::after { content:""; position:absolute; top:2px; left:2px; width:16px; height:16px; border-radius:50%; background:#fff; transition:left .2s; }
  .toggle.on .knob { background:var(--primary-color); }
  .toggle.on .knob::after { left:18px; }
  .hero { display:grid; grid-template-columns: 1.3fr 1fr; gap:24px; align-items:center; }
  .hero-head, .zone-head { display:flex; align-items:center; gap:8px; font-size:16px; font-weight:500; }
  .hero-head ha-icon, .zone-head ha-icon { color:var(--secondary-text-color); }
  .hero-temp { font-size:64px; font-weight:300; line-height:1.1; margin:10px 0 8px; letter-spacing:-.02em; }
  .decision { display:flex; gap:8px; align-items:flex-start; color:var(--secondary-text-color); font-size:14px; line-height:1.4; }
  .decision ha-icon { --mdc-icon-size:18px; flex:none; color:var(--primary-color); }
  .manual { display:flex; align-items:center; gap:6px; font-size:13px; color:var(--hw-warn); margin-top:8px; }
  .manual ha-icon { --mdc-icon-size:16px; }
  .hero-side { display:flex; flex-direction:column; gap:16px; align-items:center; }
  .badge { margin-left:auto; display:inline-flex; align-items:center; gap:4px; font-size:12px; font-weight:500; padding:3px 9px; border-radius:999px;
    background:var(--secondary-background-color); color:var(--secondary-text-color); }
  .badge ha-icon { --mdc-icon-size:14px; color:inherit !important; }
  .badge.heating { background:color-mix(in srgb, var(--hw-heat) 20%, transparent); color:var(--hw-heat); }
  .badge.off { opacity:.7; }
  .icon-btn { border:none; background:none; color:var(--disabled-color, #9e9e9e); cursor:pointer; padding:4px; border-radius:50%; display:flex; }
  .icon-btn.on { color:var(--hw-heat); }
  .icon-btn ha-icon { --mdc-icon-size:20px; color:inherit !important; }
  .tempctl { display:flex; align-items:center; gap:14px; margin:12px 0; }
  .tempctl .target { display:flex; flex-direction:column; align-items:center; min-width:72px; }
  .tempctl .label { font-size:11px; text-transform:uppercase; letter-spacing:.06em; color:var(--secondary-text-color); }
  .tempctl .val { font-size:24px; font-weight:500; }
  .tempctl.big .val { font-size:34px; }
  .round { width:40px; height:40px; border-radius:50%; border:1px solid var(--divider-color); background:var(--secondary-background-color);
    color:var(--primary-text-color); font-size:22px; line-height:1; cursor:pointer; }
  .tempctl.big .round { width:48px; height:48px; font-size:26px; }
  .round:hover, .chip:hover, .tab:hover { border-color:var(--primary-color); }
  .presets { display:flex; flex-wrap:wrap; gap:6px; justify-content:center; }
  .chip { border:1px solid var(--divider-color); background:none; color:var(--primary-text-color); padding:5px 11px; border-radius:999px; font:inherit; font-size:13px; cursor:pointer; }
  .chip.active { background:var(--primary-color); border-color:var(--primary-color); color:var(--text-primary-color, #fff); }
  .stats { display:grid; grid-template-columns:repeat(auto-fit, minmax(150px, 1fr)); gap:12px; margin-top:12px; }
  .tile { display:flex; gap:12px; align-items:center; padding:14px 16px; }
  .tile ha-icon { color:var(--primary-color); }
  .tile-label { font-size:12px; color:var(--secondary-text-color); }
  .tile-val { font-size:20px; font-weight:500; }
  .tile-sub { font-size:12px; color:var(--secondary-text-color); display:flex; align-items:center; gap:5px; }
  .live { width:8px; height:8px; border-radius:50%; background:var(--hw-heat); animation:pulse 1.6s infinite; }
  @keyframes pulse { 0%{opacity:1} 50%{opacity:.3} 100%{opacity:1} }
  .usage table { width:100%; border-collapse:collapse; }
  .usage th, .usage td { padding:10px 8px; text-align:right; border-bottom:1px solid var(--divider-color); }
  .usage thead th { font-size:12px; font-weight:500; color:var(--secondary-text-color); text-transform:uppercase; letter-spacing:.05em; }
  .usage tbody th { text-align:left; font-weight:500; white-space:nowrap; }
  .usage tbody th ha-icon { --mdc-icon-size:18px; color:var(--primary-color); margin-right:8px; vertical-align:-3px; }
  .usage .amt { font-size:17px; font-weight:500; }
  .usage .sub { font-size:12px; color:var(--secondary-text-color); }
  .usage .muted { color:var(--secondary-text-color); }
  .usage tr.total th, .usage tr.total .amt { color:var(--hw-heat); }
  .usage tr:last-child th, .usage tr:last-child td { border-bottom:none; }
  .usage .note { font-size:12px; color:var(--secondary-text-color); margin-top:10px; }
  .runs { overflow-x:auto; }
  .runs th, .runs td { text-align:left; white-space:nowrap; vertical-align:top; }
  .runs td:nth-child(4) { white-space:normal; min-width:140px; }
  .runs td:nth-child(5), .runs td:nth-child(6), .runs th:nth-child(5), .runs th:nth-child(6) { text-align:right; }
  .runs ha-icon { --mdc-icon-size:18px; color:var(--secondary-text-color); }
  .runs tr.clickable { cursor:pointer; }
  .runs tr.segs td { white-space:normal; background:var(--secondary-background-color); font-size:13px; }
  .runs tr.segs span { display:inline-block; margin:2px 10px 2px 0; }
  .runs tr.day td { background:var(--secondary-background-color); cursor:pointer; white-space:normal; }
  .runs tr.day ha-icon { --mdc-icon-size:18px; }
  .runs th.sortable { cursor:pointer; user-select:none; }
  .runs th.sortable.on { color:var(--primary-color); }
  .runs .filters { display:flex; flex-wrap:wrap; gap:10px; margin-bottom:10px; }
  .runs .flt { display:flex; flex-direction:column; font-size:12px; color:var(--secondary-text-color); gap:2px; }
  .runs .flt select { font:inherit; font-size:14px; padding:4px 8px; border-radius:8px; border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); }
  .runs tfoot td { border-top:2px solid var(--divider-color); font-weight:600; white-space:nowrap; text-align:left; }
  .runs tfoot td:nth-child(5), .runs tfoot td:nth-child(6) { text-align:right; }
  .runs .chips { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:10px; }
  .runs .chip { background:none; border:1px solid var(--divider-color); border-radius:16px; padding:4px 12px; font:inherit; font-size:13px; color:var(--primary-text-color); cursor:pointer; }
  .runs .chip.on { background:var(--primary-color); border-color:var(--primary-color); color:var(--text-primary-color, #fff); }
  .runs .live { color:var(--warning-color, #e6a700); }
  .runs .more { margin-top:10px; background:none; border:1px solid var(--divider-color); border-radius:8px; padding:6px 12px; color:var(--primary-color); cursor:pointer; font:inherit; }
  .usage tr.extra th, .usage tr.extra .amt { color:var(--secondary-text-color); font-weight:400; }
  .usage tr.total th, .usage tr.total td { border-bottom:1px solid var(--divider-color); }
  .meter { display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin-top:14px; padding-top:12px; border-top:1px solid var(--divider-color); }
  .meter label { font-weight:500; display:flex; align-items:center; gap:8px; margin-right:auto; }
  .meter label ha-icon { --mdc-icon-size:18px; color:var(--primary-color); }
  .meter input { width:130px; padding:8px 10px; border-radius:8px; border:1px solid var(--divider-color);
    background:var(--secondary-background-color); color:var(--primary-text-color); font:inherit; text-align:right; }
  .meter input:focus { outline:none; border-color:var(--primary-color); }
  .meter-msg { font-size:13px; margin-top:6px; }
  .meter-msg.ok { color:var(--success-color, #2e7d32); }
  .meter-msg.bad { color:var(--error-color, #c62828); }
  .grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(280px, 1fr)); gap:12px; }
  .zone { display:flex; flex-direction:column; }
  .zone.cold { border-color: color-mix(in srgb, var(--hw-ac) 45%, var(--divider-color)); }
  .zone-temps { margin-top:8px; }
  .zone-now { font-size:38px; font-weight:300; }
  .zone-why { font-size:13px; color:var(--secondary-text-color); min-height:18px; }
  .zone .tempctl { justify-content:center; margin-top:auto; padding-top:12px; }
  .legend { display:flex; flex-wrap:wrap; gap:14px; font-size:13px; color:var(--secondary-text-color); margin-bottom:10px; }
  .lg { display:inline-flex; align-items:center; gap:6px; }
  .sw { width:14px; height:3px; border-radius:2px; display:inline-block; }
  .sw.room { background:var(--primary-color); }
  .sw.target { background:var(--hw-heat); }
  .sw.outdoor { background:var(--secondary-text-color); opacity:.6; }
  .sw.band { height:10px; background:color-mix(in srgb, var(--hw-heat) 25%, transparent); }
  .chart { display:flex; gap:6px; }
  .ylabels { position:relative; width:30px; height:240px; font-size:11px; color:var(--secondary-text-color); }
  .ylab { position:absolute; right:0; transform:translateY(-50%); }
  .plot { flex:1; position:relative; }
  .plot svg { width:100%; height:240px; display:block; overflow:visible; }
  .plot path { fill:none; vector-effect:non-scaling-stroke; stroke-linejoin:round; }
  .plot path.room { stroke:var(--primary-color); stroke-width:2.5; }
  .plot path.target { stroke:var(--hw-heat); stroke-width:2; stroke-dasharray:6 4; }
  .plot path.outdoor { stroke:var(--secondary-text-color); stroke-width:1.5; opacity:.55; }
  .plot .grid { stroke:var(--divider-color); stroke-width:1; vector-effect:non-scaling-stroke; }
  .plot .band { fill:color-mix(in srgb, var(--hw-heat) 18%, transparent); }
  .xlabels { position:relative; height:20px; font-size:11px; color:var(--secondary-text-color); }
  .xlab { position:absolute; top:4px; transform:translateX(-50%); white-space:nowrap; }
  .xlab:first-child { transform:none; }
  .xlab:last-child { transform:translateX(-100%); }
  @media (max-width: 760px) {
    .content { padding:12px; }
    .hero { grid-template-columns:1fr; gap:8px; }
    .hero-temp { font-size:52px; }
    .status-actions { width:100%; justify-content:space-between; }
  }
`;

if (!customElements.get("heatwise-panel")) customElements.define("heatwise-panel", HeatWisePanel);
