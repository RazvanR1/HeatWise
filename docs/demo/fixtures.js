/*
 * A made-up house for the live demo of the HeatWise panel and card: a fake Home
 * Assistant ("hass") that answers what the panel and the card ask for. Nothing leaves
 * the browser. makeDemo(lang) returns { hass(), onChange(cb) }.
 */
(function () {
  const H = 3600e3;
  const M = 60e3;

  const TEXT = {
    en: {
      house: "Home", living: "Living room", bedroom: "Bedroom", office: "Office", kids: "Kids' room",
      decision: "Comfort by the schedule. Mild outside (9 °C): the air conditioners heat for 0.41 per kWh of heat against 0.52 from gas, so the boiler rests.",
      living_why: "Comfort by the schedule, heated by the AC",
      bedroom_why: "Warming up early: comfort starts at 21:00",
      office_why: "Changed by hand, kept for 2 hours",
      kids_why: "Temperature dropped fast: window probably open",
      heating: "Comfort by the schedule", hot_water: "Hot water",
      nobody: "Nobody home: away level",
      eco: "Eco level", away: "Away level", boost: "Boost for a while",
      person1: "Alex", person2: "Maria", place: "Work",
      batteries: ["Bedroom valve", "Kids' valve", "Living room sensor", "Bedroom sensor"],
      bathroom: "Bathroom", kitchen: "Kitchen",
      source: "AC is cheaper: 0.41 per kWh of heat against 0.52 from gas",
    },
    ro: {
      house: "Acasă", living: "Living", bedroom: "Dormitor", office: "Birou", kids: "Camera copiilor",
      decision: "Confort după program. Afară e blând (9 °C): aerele condiționate încălzesc cu 0,41 pe kWh de căldură față de 0,52 din gaz, așa că centrala stă.",
      living_why: "Confort după program, încălzit de AC",
      bedroom_why: "Încălzire din timp: confortul începe la 21:00",
      office_why: "Schimbat de mână, păstrat 2 ore",
      kids_why: "Temperatura a scăzut brusc: probabil fereastră deschisă",
      heating: "Confort după program", hot_water: "Apă caldă",
      nobody: "Nimeni acasă: nivel plecat",
      eco: "Nivel eco", away: "Nivel plecat", boost: "Boost pentru o vreme",
      person1: "Alex", person2: "Maria", place: "Serviciu",
      batteries: ["Robinet dormitor", "Robinet copii", "Senzor living", "Senzor dormitor"],
      bathroom: "Baie", kitchen: "Bucătărie",
      source: "AC-ul e mai ieftin: 0,41 pe kWh de căldură față de 0,52 din gaz",
    },
  };
  const LEVELS = { comfort: 21, eco: 18, away: 16, boost: 23 };

  function makeDemo(lang) {
    const T = TEXT[lang] || TEXT.en;
    const now = Date.now();
    const iso = (ms) => new Date(ms).toISOString();
    const listeners = [];
    const rooms = [
      { id: "house", name: T.house, kind: "house", cur: 20.6, target: 21, preset: "schedule", action: "idle", reason: "schedule_comfort", why: T.decision },
      { id: "living", name: T.living, kind: "mixed", cur: 20.8, target: 21, preset: "schedule", action: "heating", reason: "schedule_comfort", why: T.living_why },
      { id: "bedroom", name: T.bedroom, kind: "trv", cur: 18.9, target: 20, preset: "schedule", action: "heating", reason: "preheat", why: T.bedroom_why },
      { id: "office", name: T.office, kind: "ac", cur: 21.7, target: 22, preset: "comfort", action: "idle", reason: "manual", why: T.office_why, manual: iso(now + 2.5 * H) },
      { id: "kids", name: T.kids, kind: "trv", cur: 17.4, target: 7, preset: "schedule", action: "idle", reason: "window_drop", why: T.kids_why },
    ];
    const ent = (k) => `sensor.heatwise_demo_${k}`;
    const P = ["today", "week", "month", "year"];
    const periods = {};
    for (const kind of ["gas", "gas_cost", "hot_water", "hot_water_cost", "ac_energy", "ac_cost", "heater_energy", "heater_cost", "heating_cost"]) {
      periods[kind] = {};
      for (const p of P) periods[kind][p] = kind.startsWith("heater") ? null : ent(`${kind}_${p}`);
    }
    const values = {
      gas: [1.84, 12.6, 38.2, 412.5], gas_cost: [4.12, 28.2, 85.6, 924.0],
      hot_water: [0.31, 2.2, 6.9, 71.3], hot_water_cost: [0.69, 4.9, 15.5, 159.7],
      ac_energy: [3.6, 21.4, 64.8, 402.1], ac_cost: [4.18, 24.8, 75.2, 466.4],
      heating_cost: [8.30, 53.0, 160.8, 1390.4],
    };
    const batteries = [
      { entity: "sensor.bedroom_valve_battery", name: T.batteries[0], v: 78 },
      { entity: "sensor.kids_valve_battery", name: T.batteries[1], v: 14 },
      { entity: "sensor.living_sensor_battery", name: T.batteries[2], v: 92 },
      { entity: "sensor.bedroom_sensor_battery", name: T.batteries[3], v: 61 },
    ];
    const state = { control: "on", use_ac: "on", home: "on" };

    // The runs of the boiler and the ACs over the last days.
    const runs = [];
    const day0 = new Date(); day0.setHours(0, 0, 0, 0);
    let seed = 7;
    const rnd = () => ((seed = (seed * 9301 + 49297) % 233280) / 233280);
    for (let d = 0; d < 6; d++) {
      const base = day0.getTime() - d * 24 * H;
      const plan = [[5.6, "heating"], [7.2, "hot_water"], [12.5, "mixed"], [19.4, "hot_water"], [20.2, "heating"]];
      for (const [hour, kind] of plan) {
        const start = base + hour * H + rnd() * 20 * M;
        if (start > now - 30 * M) continue;
        const on = kind === "hot_water" ? (6 + rnd() * 8) * 60 : (25 + rnd() * 40) * 60;
        const m3 = on / 3600 * (kind === "hot_water" ? 1.9 : 1.1);
        const segs = kind === "heating" && on > 2400 ? [[iso(start), iso(start + on * 500)], [iso(start + on * 700), iso(start + on * 1200)]] : null;
        runs.push({
          device: "boiler", start: iso(start), end: iso(start + (segs ? on * 1200 : on * 1000)), on_s: Math.round(on),
          amount: Number(m3.toFixed(3)), cost: Number((m3 * 2.24).toFixed(2)), kind, is_ac: false, device_name: null, unit: "m³",
          reason: kind === "hot_water" ? null : "schedule_comfort", reason_text: kind === "hot_water" ? null : T.heating,
          zones: kind === "hot_water" ? [] : [T.bedroom, T.kids], ...(segs ? { segments: segs } : {}),
        });
      }
      for (const [hour, room] of [[9.5, "office"], [15.0, "living"]]) {
        const start = base + hour * H + rnd() * 30 * M;
        if (start > now - 30 * M) continue;
        const on = (50 + rnd() * 70) * 60;
        const kwh = on / 3600 * 0.65;
        runs.push({
          device: `ac:${room}`, start: iso(start), end: iso(start + on * 1000), on_s: Math.round(on),
          amount: Number(kwh.toFixed(2)), cost: Number((kwh * 1.16).toFixed(2)), kind: "heating", is_ac: true,
          device_name: room === "office" ? T.office : T.living, unit: "kWh", reason: "schedule_comfort", reason_text: T.heating,
        });
      }
    }
    runs.push({
      device: "ac:living", start: iso(now - 40 * M), end: iso(now - 30e3), on_s: 2370, amount: 0.43, cost: 0.5, kind: "heating",
      is_ac: true, device_name: T.living, unit: "kWh", reason: "schedule_comfort", reason_text: T.heating,
    });
    runs.sort((a, b) => new Date(b.start) - new Date(a.start));

    // 24 h of history for the chart.
    const history = () => {
      const room = [], target = [], outdoor = [], burner = [];
      const t0 = Date.now() - 24 * H;
      for (let i = 0; i <= 96; i++) {
        const ts = t0 + i * 15 * M;
        const h = new Date(ts).getHours() + new Date(ts).getMinutes() / 60;
        const comfort = (h >= 6 && h < 8) || (h >= 16 && h < 23);
        const tgt = comfort ? 21 : h >= 23 || h < 5 ? 18 : 19;
        const out = 4 + 6 * Math.sin(((h - 9) / 24) * 2 * Math.PI) + Math.sin(i / 5) * 0.4;
        const prev = room.length ? room[room.length - 1].a.current_temperature : 19.4;
        const curT = prev + (tgt - prev) * 0.18 + Math.sin(i / 3) * 0.05;
        room.push({ s: "heat", a: { current_temperature: Number(curT.toFixed(2)) }, lu: ts / 1000 });
        target.push({ s: String(tgt), a: {}, lu: ts / 1000 });
        outdoor.push({ s: out.toFixed(1), a: {}, lu: ts / 1000 });
        burner.push({ s: curT < tgt - 0.3 && out < 6 ? "on" : "off", a: {}, lu: ts / 1000 });
      }
      return {
        "climate.heatwise_demo_house": room, [ent("boiler_target")]: target,
        "sensor.outdoor_temperature": outdoor, "binary_sensor.heatwise_demo_burner_running": burner,
      };
    };

    const climateId = (r) => `climate.heatwise_demo_${r.id}`;
    const people = (zoneId) => {
      if (zoneId === "house") return [
        { entity: "person.alex", name: T.person1, status: "home", km: 0, place: null },
        { entity: "person.maria", name: T.person2, status: "arriving", km: 4.2, place: null },
      ];
      if (zoneId === "kids") return [{ entity: "person.maria", name: T.person2, status: "arriving", km: 4.2, place: null }];
      return [];
    };

    const status = () => ({
      houses: [{
        entry_id: "demo", name: T.house, has_ac: true, has_power: true, hot_water_split: true, language: "auto",
        outdoor: "sensor.outdoor_temperature", currency: lang === "ro" ? "RON" : "€", runs,
        entities: {
          control: "switch.heatwise_demo_control", use_ac: "switch.heatwise_demo_use_ac", decision: ent("decision"),
          boiler_target: ent("boiler_target"), heat_source: ent("heat_source"), burner_runtime: ent("burner_runtime"),
          burner_running: "binary_sensor.heatwise_demo_burner_running", anyone_home: "binary_sensor.heatwise_demo_anyone_home",
          meter_reading: "number.heatwise_demo_gas_meter_reading",
        },
        periods,
        zones: rooms.map((r) => ({ zone_id: r.id, name: r.name, kind: r.kind, climate: climateId(r), people: people(r.id) })),
        batteries: batteries.map(({ entity, name }) => ({ entity, name })),
        source_text: T.source,
      }],
    });

    let tick = 0;
    const st = (s, a = {}) => ({ state: String(s), attributes: a, last_updated: `${tick}`, last_changed: `${tick}` });
    const states = () => {
      const out = {};
      const offAll = state.control !== "on";
      for (const r of rooms) {
        out[climateId(r)] = st(r.off ? "off" : "heat", {
          current_temperature: r.cur, temperature: r.target, preset_mode: r.preset, hvac_action: r.off || offAll ? "idle" : r.action,
          reason: r.reason, explanation: r.why, min_temp: 5, max_temp: 30, target_temp_step: 0.5,
          ...(r.manual ? { manual_until: r.manual } : {}), friendly_name: r.name,
        });
      }
      out[ent("decision")] = st(rooms[0].why, {
        day_off: false, preheating: [T.bedroom], window_suspected: [T.kids], mould_risk: [], good_time_to_air: [T.bathroom],
        low_battery: ["sensor.kids_valve_battery"], on_the_way_home: false, nearby: false,
        humidity: {
          [T.living]: { humidity: 47, temperature: 20.8, dew_point: 9.1, damp: false, risk: false },
          [T.bedroom]: { humidity: 55, temperature: 18.9, dew_point: 9.7, damp: false, risk: false },
          [T.bathroom]: { humidity: 71, temperature: 22.4, dew_point: 16.9, damp: true, risk: false },
          [T.kitchen]: { humidity: 58, temperature: 19.6, dew_point: 11.2, damp: false, risk: false },
        },
      });
      out[ent("heat_source")] = st(state.use_ac === "on" ? "ac" : "boiler", { estimated_cop: 3.4, gas_cost_per_kwh_heat: 0.52, ac_cost_per_kwh_heat: 0.41 });
      out[ent("boiler_target")] = st(16);
      out[ent("burner_runtime")] = st(1.62, { unit_of_measurement: "h" });
      out["binary_sensor.heatwise_demo_burner_running"] = st("off");
      out["binary_sensor.heatwise_demo_anyone_home"] = st(state.home);
      out["switch.heatwise_demo_control"] = st(state.control);
      out["switch.heatwise_demo_use_ac"] = st(state.use_ac);
      out["sensor.outdoor_temperature"] = st(9.2, { unit_of_measurement: "°C" });
      out["number.heatwise_demo_gas_meter_reading"] = st(4821.357);
      out["person.alex"] = st("home", { friendly_name: T.person1 });
      out["person.maria"] = st("not_home", { friendly_name: T.person2 });
      const money = lang === "ro" ? "RON" : "€";
      for (const [kind, list] of Object.entries(values)) {
        const unit = kind.endsWith("cost") ? money : kind === "ac_energy" ? "kWh" : "m³";
        list.forEach((v, i) => (out[ent(`${kind}_${P[i]}`)] = st(v, { unit_of_measurement: unit })));
      }
      for (const b of batteries) out[b.entity] = st(b.v, { unit_of_measurement: "%", device_class: "battery" });
      return out;
    };

    const changed = () => { tick++; for (const cb of listeners) cb(); };
    const find = (id) => rooms.find((r) => climateId(r) === id);
    const callService = async (domain, service, data = {}) => {
      const r = find(data.entity_id);
      if (domain === "climate" && r) {
        if (service === "set_preset_mode") {
          r.preset = data.preset_mode;
          if (LEVELS[data.preset_mode]) r.target = LEVELS[data.preset_mode];
          if (data.preset_mode === "schedule") r.target = r.id === "kids" ? 7 : 21;
          r.why = { eco: T.eco, away: T.away, boost: T.boost, comfort: T.heating, schedule: T.heating }[data.preset_mode] || r.why;
          r.manual = null;
        } else if (service === "set_temperature") {
          r.target = data.temperature;
          r.manual = new Date(Date.now() + 2 * H).toISOString();
        } else if (service === "set_hvac_mode") r.off = data.hvac_mode === "off";
        r.action = !r.off && r.cur < r.target - 0.2 ? "heating" : "idle";
      } else if (domain === "switch" || domain === "homeassistant") {
        const key = String(data.entity_id).endsWith("_control") ? "control" : "use_ac";
        state[key] = service === "turn_on" ? "on" : service === "turn_off" ? "off" : state[key] === "on" ? "off" : "on";
      } else if (domain === "number") { /* the meter index: accepted */ }
      setTimeout(changed, 250);
    };

    const hass = () => ({
      states: states(), language: lang, locale: { language: lang }, selectedLanguage: lang,
      config: { unit_system: { temperature: "°C" }, currency: lang === "ro" ? "RON" : "EUR" },
      themes: { darkMode: true }, user: { is_admin: true, name: "Demo" },
      callService,
      callWS: async (msg) => {
        if (msg.type === "heatwise/status") return status();
        if (msg.type === "history/history_during_period") return history();
        return {};
      },
    });
    return { hass, onChange: (cb) => listeners.push(cb) };
  }

  window.makeHeatWiseDemo = makeDemo;
})();
