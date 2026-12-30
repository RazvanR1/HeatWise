# 🌡️ HeatWise – smart hybrid heating for Home Assistant

[![Open your Home Assistant instance and open this repository inside HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=RazvanR1&repository=HeatWise&category=integration)
![Version](https://img.shields.io/badge/version-1.8.0-blue)
[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://hacs.xyz/)
![Local only](https://img.shields.io/badge/cloud-none-success)
[![Tests](https://github.com/RazvanR1/HeatWise/actions/workflows/tests.yml/badge.svg)](https://github.com/RazvanR1/HeatWise/actions/workflows/tests.yml)
[![Installs](https://img.shields.io/endpoint?url=https%3A%2F%2Fraw.githubusercontent.com%2FRazvanR1%2FHeatWise%2Fstats%2Fbadge-installs.json)](https://analytics.home-assistant.io/custom_integrations.json)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/razvanr1)
[![Revolut](https://img.shields.io/badge/Revolut-support-191C1F?logo=revolut&logoColor=white)](https://revolut.me/mirceah6ec)

**HeatWise runs all your heating as one system and also decides _what_ to heat with.** Most homes
have more than one way to make heat: a gas boiler, radiator valves, and air conditioners that can
heat too. On a mild day HeatWise heats the rooms with the ACs and lets the boiler rest; when it gets
cold, or gas is cheaper, it hands the job back to the boiler. It works with any thermostat, valve or
AC that Home Assistant can see, and everything runs locally.

> 🌐 **Website and live demo: [razvanr1.github.io/HeatWise](https://razvanr1.github.io/HeatWise/)**
>
> 🇷🇴 [Descriere în română mai jos](#-pe-scurt-în-română)

![HeatWise panel](docs/screenshots/panel.png)

---

## What it does

| | |
|---|---|
| 💸 **Picks the cheapest heat source** | Give it your gas and electricity prices (fixed numbers, a day/night or peak tariff by the hour, or any price sensor) and it compares gas against the AC's efficiency at the current outdoor temperature. No prices? It switches at an outdoor temperature you choose. |
| ❄️ **Runs the ACs properly** | Regulates each AC on the **room** sensor, not on the AC's own thermometer, and only switches off the units it switched on. If someone turns an AC on or off by hand, HeatWise leaves it alone for a while. |
| 🔥 **Keeps the boiler out of the way** | While the ACs heat, the main thermostat drops to the away level, so gas and electricity never heat the house at the same time. Rooms with radiator valves can call the boiler when they need heat, or simply copy the main thermostat. |
| 🏠 **Knows who is home** | Comfort while someone is home, away level when the house is empty. The away delay starts only when someone actually leaves. After a day or more away (optional) it lowers the house further, and still warms it up when you head home. Optionally, while nobody is home but someone is close by (e.g. in town, from the Proximity distance), the house stays at eco instead of away. |
| 👤 **Rooms for their own people** | Link a room to the people who use it (a son away at university, a daughter at work): it goes to away, nearby eco and the warm-up when they head home by their presence alone, while the rest of the house follows everyone. The panel shows each room's people and whether they are home, on the way home, nearby or away (with the distance and the zone they are in). |
| 📅 **Follows your schedule** | Any Schedule helper (or input boolean): on = comfort, off = eco. Rooms can have their own schedule or follow the house. With a workday sensor (Workday integration, public holidays included), the house and each room can use another schedule on weekends and holidays. |
| ⏰ **Warm on time** | Learns a small thermal model of every room – how strong its heating is, how fast it loses heat to the outside and how long the radiators take before the room starts to warm – and starts heating early, so the room is already warm when the schedule turns to comfort – not an hour later. On a cold day it starts earlier by itself, and after every warm-up it checks whether the room was warm on time and corrects itself. A room with an AC and a radiator valve is warmed early by the radiator only, so no AC runs at dawn. |
| 🛑 **Stops early** | Also learns how fast every room cools down when nothing heats it. When comfort ends soon and the room will still be warm enough at the end (half a degree below comfort by default), it goes to eco earlier instead of heating the last half hour for nothing. If the room cools faster than expected, it heats again. |
| 🔩 **Takes care of the valves** | With a room sensor, a radiator valve's setpoint is corrected by how much warmer the valve reads than the room, so the room – not the valve – reaches the target. Every Monday at 10:00 the valves open fully for 5 minutes so they do not get stuck over the summer. A setpoint a device does not take after 5 tries is reported, and so is a low battery on any valve, sensor or thermostat HeatWise uses. |
| 🌦️ **Reads the forecast** (optional) | With a weather entity, the early start uses the temperature expected when the schedule turns on, the choice between boiler and AC looks at the next hours too, and with a stop-heating temperature the heating stops when the coming hours will be warm. |
| 🚗 **Warms up when you head home** | With the distance sensors of Home Assistant's Proximity integration it raises the house from away to comfort while someone is driving home. |
| ✋ **Respects manual changes** | Turn a thermostat by hand and the change is kept for the time you choose, or until the next schedule step. |
| 🪟 **Windows and warm days** | An open window lowers that room to frost protection; above an outdoor temperature you choose, heating stops. |
| 🌬️ **Airing advice** (optional) | With an outdoor humidity sensor, HeatWise compares how much water the air holds inside and outside and tells you when opening the windows for a few minutes would really dry a humid room. |
| 🍄 **Against mould** (optional) | With a humidity sensor in a room, hours of high humidity (65 % by default) bring a message to air the room, and the room is not allowed below a floor (19 °C by default), even when nobody is home. A room heated only by ACs just gets the message, so no AC runs at night. A cold room (under 16 °C) counts as damp already at 5 % less humidity, because its walls are cold: for that you get a message only. Rooms HeatWise does not heat, such as the kitchen or a bathroom, can be watched too. The message says whether airing helps right now (drier air outside) and for how long (5 minutes in frost, up to 15 when mild). Every room gets a "Mould risk" sensor, and the panel shows the humidity of every room. |
| 🌬️ **Open windows without sensors** | When a room's temperature drops fast (0.8 °C in 10 minutes by default – a heated room never cools that fast on its own) HeatWise assumes a window is open and lowers the heating until the room warms up again. Uses room sensors and the wall thermostat only. |
| ⚡ **Boiler power plug** (optional) | A smart plug on the boiler shows when the burner runs and for how long today. |
| ⛽ **Gas use and cost** | From the burner time and the plug power (a modulating boiler's fan draws more when it burns more) HeatWise estimates the gas used today, this month and this year (m³, kWh, money) and in total, ready for the **Energy** dashboard. Point it at your gas meter index (e.g. your supplier's integration), or type the index from the panel whenever you read the meter, and it learns the real gas use from every reading. |
| 🚿 **Hot water apart** | On a combi boiler, burner time while the thermostat is not calling for heat is a shower or a tap. HeatWise counts it apart, so the cost of heating is the cost of heating. |
| 🔌 **AC electricity and total cost** | With a power sensor on each AC (a smart plug), it counts the energy and cost the ACs use **while heating** – today, this month, this year – and adds it to the gas for the total cost of heating. |
| ⚡ **Electric heaters** | Convectors, oil-filled, ceramic or infrared heaters behind a `generic_thermostat` (or any thermostat entity) work like radiator valves: put them in a room's valves, no boiler needed. HeatWise counts their energy and cost from their smart plugs, or from their rated power while their thermostat heats, adds it to the total cost of heating and to the reports, and never runs them for the weekly valve exercise. |
| 🔔 **Notifications** (optional) | To your phone, Telegram or any notify service: a window left open, a thermostat, valve or AC that stopped responding, a weekly report on Sunday evening with the gas, electricity and cost of the week, and a monthly report on the 1st: gas against AC, the cost, how much the ACs saved against heating with gas, and the cost per degree-day against the month before. |
| 👀 **Observe-only mode** | Turn off *HeatWise control* and it shows what it would do without touching any device. Ideal for trying it next to your current setup. Turning it off (or removing HeatWise) also switches off the ACs HeatWise had switched on. |
| 🧠 **Explains itself** | A *Decision* sensor and the panel say in plain words why the house is at the temperature it is. |
| 🖥️ **Sidebar panel** | The house and every room, presets and temperatures, the people and where they are, what the smart features are doing (warming up, optimal stop, windows, mould, low batteries), the heat source, burner time, the cost of heat from gas and from the AC, the last 24 hours, the humidity of every room, the batteries and a log of every run of the boiler and the ACs: when it started, how long it ran, what for, the gas or electricity and the cost. |
| 🧩 **Dashboard card** | A compact HeatWise card for any dashboard: the house temperature and target, what HeatWise is doing, the modes, every room and the heating cost today and this month. It comes with the integration, no resource to add. [More below](#dashboard-card). |
| 🎙️ **Voice** | Talk to HeatWise through Assist in all nine languages: "set the house to eco", "how much did the heating cost this month", "how is the heating in the bedroom". AI assistants (OpenAI, Anthropic, Google, Ollama) get the same commands as tools. [More below](#voice-assist). |
| 🔧 **Knows your devices** (optional) | Tell it the boiler and the AC from their datasheet or energy label – a few numbers, no model database to go out of date – and the cost comparison and gas estimate use your real efficiencies. Anything you leave empty gets an average for that kind of device. |
| 🌍 **Nine languages** | English, Romanian, German, French, Hungarian, Italian, Spanish, Polish and Dutch: setup, entities, panel, card, voice, decisions and notifications. Follows your Home Assistant language, or pick one for HeatWise only. |

### Screenshots

| On a mild day the ACs take over (light theme) | On the phone |
|---|---|
| ![Air conditioners heating, light theme](docs/screenshots/hybrid.png) | <img src="docs/screenshots/mobile.png" width="260" alt="HeatWise on a phone"> |

| The dashboard card | In Romanian, dark theme |
|---|---|
| <img src="docs/screenshots/card.png" width="400" alt="HeatWise dashboard card"> | <img src="docs/screenshots/card-ro.png" width="400" alt="HeatWise card in Romanian"> |

<sub>Demo data. Everything you see runs locally in Home Assistant.</sub>

### How it thinks

```
Read the house ─► Decide each room's target ─► Pick the heat source ─► Drive the devices
 people, schedule,  presence, schedule,           gas vs AC price and     boiler thermostat,
 windows, sensors   windows, manual changes       efficiency, or an       valves, ACs (or only
                                                  outdoor threshold       show it, in observe mode)
```

The cost of 1 kWh of heat is compared like this, with a 5 % margin so it does not flip back and forth:

```
gas = gas price per kWh / boiler efficiency
AC  = electricity price per kWh / COP(outdoor)
COP(outdoor) = COP at 7 °C + 0.08 × (outdoor − 7), at least 1.5
```

---

## Requirements

- Home Assistant **2025.6** or newer (any installation type: OS, Container, Core).
- At least one heater Home Assistant can control: a thermostat for the boiler, radiator valves (TRV)
  or air conditioners that can heat. One thermostat is enough to start.
- *Optional:* an outdoor temperature sensor (or a weather entity), room temperature sensors, window
  sensors, a Schedule helper, gas and electricity prices, and for the gas use: a smart plug with power
  measurement on the boiler, or a flame sensor from OpenTherm / ems-esp / ebusd, or just the thermostat.
- Celsius or Fahrenheit: HeatWise works in °C inside and converts at the edges with Home Assistant's
  own unit conversion. In a home set to °F the settings are shown and typed in °F (the default levels
  become 70 / 64 / 61 / 45 °F), sensor, thermostat and weather readings are converted from the unit
  they report in, and the setpoints sent to thermostats are in °F. The temperatures in this README are
  in °C. The burner hours per degree-day stay in °C.

## Installation

1. Click the **HACS** button above to open HeatWise in HACS (the **Marketplace** in Home Assistant
   2026.11+), install it and restart Home Assistant. Or add it by hand in **HACS → ⋮ → Custom
   repositories**, type **Integration**:
   ```
   https://github.com/RazvanR1/HeatWise
   ```
   Without HACS, copy `custom_components/heatwise` into `config/custom_components`.
2. Add HeatWise with this button, or from **Settings → Devices & services → Add integration → HeatWise**:

   [![Open your Home Assistant instance and start setting up HeatWise.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=heatwise)

3. Pick what you have: the main thermostat, an outdoor sensor, the people, a schedule. On the next
   page, the boiler and the AC from their datasheet. Anything can stay empty.
4. Open the integration's **Configure** menu to add rooms (valves, ACs), prices and the boiler plug.
5. Open **HeatWise** in the sidebar, and add the [HeatWise card](#dashboard-card) to any dashboard.

**Moving from your own automations?** Turn **HeatWise control** off, watch the panel for a day or
two, then disable your old heating automations and turn **HeatWise control** on.

## Configuration (most useful options)

| Option | Default | What it does |
|---|---|---|
| Main thermostat | — | The boiler thermostat. Leave empty for a house heated only by ACs. |
| When HeatWise is not in charge | keep | What the main thermostat does when Home Assistant shuts down, control is switched off or HeatWise is removed: keep the last temperature, a fixed temperature, or a preset of the thermostat (e.g. its own program, restored when HeatWise is back). Applied on a shutdown only if you turn that on (a restart looks the same). When HeatWise is back in charge it restores only the preset the thermostat had before, or *manual* when the thermostat has one; otherwise it leaves the preset alone and sends you a notification. |
| People | — | Away level when nobody is home. Without people, HeatWise assumes someone is home. |
| Room: people of this room / their distance | — | Per room, optional. With people linked, the room's away, long absence, nearby eco and warm-up on the way home follow only them (the limits and delays are the house ones); the reason reads "This room's people are away". Without, the room follows the whole house. |
| Schedule | — | On = comfort, off = eco. Without it: comfort while someone is home. |
| Workday sensor | — | A Workday binary sensor (Workday integration, holidays included). With it, the house and every room can use another schedule on weekends and holidays. |
| Schedule on weekends and holidays | — | Used on days off instead of the schedule above, for the house; every room can have its own too. |
| Comfort / Eco / Away / Frost | 21 / 18 / 16 / 7 °C | The temperature levels. Rooms can override comfort, eco and away. |
| Stop heating above | — | Outdoor temperature above which heating stops (1 °C hysteresis). |
| Away after | 10 min | How long after the last person leaves the house counts as empty. |
| Long absence after / temperature | off / 14 °C | After that many hours with nobody home the house is lowered to this temperature. Warming up when someone heads home still works. 0 hours: off. |
| Weather forecast | — | A weather entity with an hourly forecast (e.g. Met.no). Used for the early start, the boiler/AC choice and stopping the heating before a warm spell. |
| Look ahead in the forecast | 2 h | How many coming hours the boiler/AC choice and the early stop look at. 0: only the early start uses the forecast. |
| Keep manual changes for | 120 min | Or until the next schedule step. |
| Language | Automatic | Language of the panel, the decision texts and the notifications; automatic follows Home Assistant. |
| Start early before the schedule | on | Starts comfort ahead of the schedule using the warm-up speed HeatWise measured (1.5 °C/h until it has measured one). Needs a Schedule helper. |
| Start at most this early | 180 min | Upper limit for the early start. |
| Stop early before comfort ends | on | Goes to eco ahead of the end of comfort when the room will still be warm enough at the end, from how fast it cools (learned). |
| Stop at most this early / the room may be this much below comfort when it ends | 60 min / 0.5 °C | Limits for the early stop. |
| Distance to home | — | Proximity distance sensors, one per person; the direction-of-travel sensor of the same entry is used when present. |
| Warm up when closer than | 15 km | Someone heading home (at least 1 km closer than their farthest point) within this distance brings the house back to comfort, for up to 45 minutes. |
| Nobody home but someone closer than | 0 km (off) | While nobody is home and someone is within this distance (from the Proximity sensors), the house stays at eco instead of away. |
| Tell me when it is a good time to air | on | Needs the outdoor humidity sensor. A room above 60 % and clearly drier air outside: a message, at most every 6 hours, 8:00–22:00, when someone is home. |
| Protect against mould | on, 65 %, 2 h, 19 °C | Needs a humidity sensor on the room (or the house). After that long above that humidity: a message to air the room, and the room stays at least that warm until the humidity is 3 % lower. |
| A cold room is at risk below | 16 °C | Colder than this and at most 5 % under the humidity limit, for the same time: a message only (cold walls), no extra heating. |
| Also watch these rooms | – | Humidity sensors of rooms HeatWise does not heat (kitchen, bathroom). Named after the sensor's area; the temperature comes from the same device. Same messages, a "Mould risk {room}" sensor, and the airing hints cover them too. |
| Send to | — | Notify services for the messages, e.g. `notify.mobile_app_phone`. |
| Also send the window alerts to | — | Notify services that get only the window messages, e.g. the phone of someone else at home. |
| Window opened / device stops responding / weekly report / monthly report | on / on / on / on | Which messages to send. The weekly report goes out on Sunday at 19:00, with the heating efficiency against last week; the monthly one on the 1st at 19:00, about the month that ended. |
| Remind me to read the gas meter every | 14 days | A message at 19:00 when no gas meter reading was entered for that long. 0: off. |
| Heat source | Automatic | Automatic, boiler only or AC only. |
| Use the AC above | 8 °C | Outdoor threshold used when prices are not known. |
| Never use the AC below | −15 °C | Below this the boiler always heats. |
| Morning temperature / morning starts / ends | off / 05:00 / 09:00 | Between the two times comfort is capped at this temperature. |
| Night temperature / night starts / ends | off / 00:00 / 06:00 | Between the two times eco is lowered to this temperature. |
| Highest temperature for the rest of the house when a valve room needs heat | no limit | Radiators without a valve heat whenever the boiler runs for a valve room. With a value, the main thermostat is never turned up above it: the valve room may stay a little cooler instead. |
| Rest of the house while the ACs heat | away temperature | What the main thermostat keeps while the ACs heat their rooms. Never above what the house schedule asks for. |
| Start / stop the AC below / above the target | 0.5 / 0.3 °C | When HeatWise starts and stops an AC, measured by the room sensor. 0 for stop: right at the target. |
| Heat with the AC once per schedule period | off | Once a room reaches its target, its AC stays off until the next period of its schedule, even if the room cools down. |
| AC setpoint above the target | 2 °C | How much higher HeatWise sets the AC so it heats with power; regulation is on the room sensor. |
| Gas / electricity price | — | A sensor or a fixed number, per kWh. Gas billed in m³: 1 m³ ≈ 10.5 kWh. |
| Electricity price by time of day | — | For a day/night or peak tariff: `07:00-22:00=1.20; 22:00-07:00=0.75`. Intervals may run past midnight; hours left out use the fixed price. The AC against gas choice and the AC costs follow the price of the hour. A price sensor wins over it. |
| Electricity price on weekends and holidays | — | Whole-day price on days off (workday sensor, else Saturday and Sunday). |
| Boiler type / maximum heating power / efficiency (%) | unknown / — / — | From the datasheet. Efficiency is the full-load value against Hi (e.g. 97.5 %); empty = average for the type (condensing 0.93, conventional 0.84, unknown 0.92, against the kWh on the gas bill). The power gives the first guess of gas per burner hour. |
| AC heating capacity / power input (W) | — | From the datasheet (e.g. 3399 W / 916 W → COP 3.71). Empty = from the heating energy class (A+++ … B), else an average COP of 3.5. |
| AC power sensors | — | Per room: the power sensors (smart plugs) of its ACs, for the energy and cost while heating. |
| These are electric heaters / Heater power sensors / Power of each heater | off / — / — | Per room, when its valves are electric heaters (a `generic_thermostat` counts as one by itself). With power sensors (smart plugs) the energy is measured; without them each heater counts its rated power while its thermostat says it heats. Priced at the electricity price, tariff included. |
| Valves copy the main thermostat | off | Per room: the valves follow the boiler thermostat instead of their own target. |
| Correct the valves with the room sensor / Open the valves fully once a week | on / on | Per room. The valve's setpoint is shifted by how much warmer the valve reads than the room sensor; on Monday at 10:00 the valves open for 5 minutes so they do not get stuck (never electric heaters). |
| Low battery | on | A message when a valve, sensor or thermostat HeatWise uses is below 20 %. |
| Boiler power sensor / Burner on above | — / 30 W | Burner on and runtime today from a smart plug. |
| Flame sensor / Burner modulation / Hot water sensor | — | Instead of the plug: from OpenTherm, ems-esp, ebusd or the boiler's own integration. The flame sensor gives the burner time, the modulation (%) weighs the gas and the hot water sensor counts the tap water exactly. |
| No plug and no flame sensor: use the thermostat | off | Last resort: the burner time is the time the main thermostat says it is heating. Rougher, and hot water cannot be told apart. |
| Gas meter index | — | A sensor with the meter index in m³ (supplier integration, pulse counter…). Every new reading recalibrates the m³ per burner hour. |
| Gas per burner hour | from the boiler power, else 1.5 m³/h | Starting value until it is learned from the meter. |
| Count gas by the plug power | on | A burn at a higher plug power than usual counts proportionally more (between 0.5× and 1.6×). The meter readings correct the scale. |
| Count hot water apart | on | Burner time while the main thermostat is not calling for heat (after a 90 s grace) is hot water. Needs the main thermostat. |
| Guess open windows from a temperature drop | on, 0.8 °C in 10 min, at most 30 min | Lowers a room to frost protection when its sensor drops fast; back as soon as it warms 0.3 °C again. |
| Energy in 1 m³ of gas | 10.5 kWh | The calorific value from your gas bill. |

### Entities

| Entity | What it is |
|---|---|
| `climate.heatwise_<house>` | The house thermostat. Presets: schedule, comfort, eco, away, boost (1 h). Setting a temperature is a manual change. Off = frost protection. |
| `climate.heatwise_<room>` | One per room, same controls. |
| `sensor.…_decision` | Why HeatWise does what it does. Attributes also show the rooms warming up early, whether someone is on the way home, and the thermal model learned per room (`thermal_model`: heating strength, dead time, heat loss, preheat correction and minutes per degree right now). |
| `sensor.…_main_thermostat_target` | What HeatWise asks from the main thermostat. |
| `sensor.…_heat_source` | `boiler` or `ac`, with the estimated COP and the cost of 1 kWh of heat from each (only with an AC). |
| `sensor.…_burner_runtime_today` / `binary_sensor.…_burner_running` | Only with a boiler power plug. |
| `sensor.…_gas_today` / `…_gas_this_month` / `…_gas_this_year` / `…_gas_total` | Estimated gas use in m³ (the total works in the Energy dashboard). Only with a boiler power plug. |
| `sensor.…_gas_cost_today` / `…_this_month` / `…_this_year` | Gas cost, when the gas price is set. |
| `sensor.…_ac_heating_energy_today` / `…_this_month` / `…_this_year` and `…_ac_heating_cost_…` | Energy and cost of the ACs while heating. Only with AC power sensors. |
| `sensor.…_electric_heater_energy_today` / `…_this_month` / `…_this_year` / `…_total` and `…_electric_heater_cost_…` | Energy and cost of the electric heaters. Only with heater power sensors or a heater power. |
| `sensor.…_hot_water_gas_today` / `…_this_month` / `…_this_year` and `…_hot_water_cost_…` | Gas and cost of the hot water (combi boiler with a main thermostat). |
| `sensor.…_heating_cost_today` / `…_this_month` / `…_this_year` | Gas for heating and AC together; the hot water is left out when it is counted apart. |
| `sensor.…_gas_cost_total` / `…_ac_heating_energy_total` / `…_ac_heating_cost_total` / `…_hot_water_gas_total` / `…_heating_cost_total` | Running totals that never reset, with long-term statistics: for the Energy dashboard and for statistics graphs over months and years. On the first start they begin with what this year counted. |
| `sensor.…_gas_price` / `…_electricity_price` | The price HeatWise uses right now, per m³ of gas and per kWh (following the time-of-use tariff), in the units the Energy dashboard asks for. |
| `binary_sensor.…_mould_risk` / `…_mould_risk_<room>` | On after hours of damp in a room (or a watched room). Attributes: humidity, temperature, dew point, why and for how long. |
| `number.…_gas_meter_reading` | Type the index of the gas meter whenever you read it; every reading corrects the gas estimate. Also in the panel. |
| `sensor.…_heating_efficiency` | Burner hours for heating per heating degree-day this week (below 18 °C outside). Lower is better; compares weeks with different weather. Attributes: degree-days and last week. Needs a boiler power plug and an outdoor sensor. |
| `button.…_send_weekly_report` | Sends the weekly report now. |
| `button.…_send_monthly_report` | Sends the report of the month that ended now. |
| `sensor.…_gas_per_burner_hour` | The m³ per burner hour in use, and whether it was learned from the meter. |
| `binary_sensor.…_anyone_home` | Presence as HeatWise sees it (only with people). |
| `switch.…_heatwise_control` | Off = observe only. |
| `switch.…_heat_with_air_conditioners` | Allow or block AC heating (only with an AC). |

### In the Energy dashboard

Settings → Dashboards → Energy:

- **Gas consumption**: add `sensor.…_gas_total` and choose "Use an entity with current price" with `sensor.…_gas_price` (or "Use an entity tracking the total costs" with `sensor.…_gas_cost_total`).
- **Individual devices**: the ACs usually have their own energy sensors already; without them, add `sensor.…_ac_heating_energy_total`. A gas device can use `sensor.…_gas_total` too.
- For a graph over years, use a Statistics graph card with `sensor.…_heating_cost_total` and the period "month".

## Dashboard card

HeatWise brings its own card, loaded by the integration on every dashboard (nothing to add under
Resources, nothing to install from HACS frontend). **Edit dashboard → Add card → HeatWise**, or in YAML:

```yaml
type: custom:heatwise-card
# house: <entry id>     # only with more than one HeatWise house
show_presets: true      # Schedule / Comfort / Eco / Away / Boost
show_rooms: true        # one line per room: temperature → target
show_cost: true         # heating cost today and this month
```

It shows the house temperature with − and + for the target, what HeatWise is doing and why, the
modes, every room and the heating cost. Tap the house name to open the panel, a room or the big
temperature for its details. The visual editor has the same switches.

## Voice (Assist)

HeatWise adds its own sentences to Home Assistant's voice assistant, in all nine languages, with
nothing to set up. Say or type them in Assist:

| What | English | Română |
|---|---|---|
| Set a mode (schedule, comfort, eco, away, boost) | "set the house to eco", "switch the bedroom to comfort", "boost mode in the living room" | „pune casa pe eco”, „treci dormitorul pe confort”, „modul boost în living” |
| Heating cost (today, this month, this year) | "how much did the heating cost this month", "what was the heating cost today" | „cât a costat încălzirea luna asta”, „cât a costat încălzirea azi” |
| Status of the house or a room | "how is the heating in the bedroom", "what is HeatWise doing" | „cum merge încălzirea în dormitor”, „ce face heatwise” |

Every sentence holds a HeatWise word (a mode, "heating", "HeatWise"), so Home Assistant's own
sentences such as "set the living room to 21 degrees" keep working as before. Room names are
matched loosely ("the bedroom", "dormitorul" for "Dormitor"). The other languages work the same way,
e.g. "Stell das Haus auf Eco", "Mets la maison en éco", "Zet het huis op eco".

With an AI conversation agent (OpenAI, Anthropic, Google Generative AI, Ollama) and "Assist" control
on, the model gets the same three as tools (`HeatWiseSetMode`, `HeatWiseHeatingCost`,
`HeatWiseStatus`), so you can ask in your own words.

## Privacy

- No cloud, no telemetry. HeatWise only reads and controls entities in your own Home Assistant.
- Its small state (presets, manual changes, burner time) is stored in Home Assistant's own `.storage`.
- The panel talks only to Home Assistant, through Home Assistant's websocket API.
- The diagnostics download leaves out the house name, people, notification targets, arrival sensors
  and who is heading home, so it can be attached to a public issue.

## Current limitations

- Languages: English, Romanian, German, French, Hungarian, Italian, Spanish, Polish and Dutch. Only
  English and Romanian are written by a native speaker: corrections to the others are very welcome. Another
  language is one file in `translations/`, one dictionary in `frontend/heatwise-panel.js` and one in
  `frontend/heatwise-card.js`, the sentences in `voice.py` and the texts in `engine.py` (`REASONS`) and
  `smart.py` (`MESSAGES`, `MONTHS`) — PRs welcome. The voice sentences other than English and Romanian
  were not checked by native speakers either.
- Gas use is an estimate from the burner time and plug power (±10 %); it gets better with every meter
  reading. For exact numbers, feed a pulse counter on the gas meter as the meter index.
- Hot water drawn while the heating is running counts as heating: the boiler cannot tell HeatWise.
- The AC efficiency (COP) is a simple linear estimate; set *COP at 7 °C* from your AC's datasheet
  for a better comparison.
- A boiler with an on/off room thermostat can only be asked for heat through that thermostat;
  rooms with valves raise its target when they need heat.

## Development

```bash
pip install -r requirements_test.txt
pytest
```

The tests cover the decision engine (targets, presence, schedule, the gas/AC choice and its
hysteresis, AC regulation and ownership, boiler demand) and run the integration in a real Home
Assistant instance: setup, options, observe-only mode, manual changes, presence, the panel API and
the voice sentences (every language, end to end through Assist).

Code map: `engine.py` (pure decision logic, no Home Assistant) · `controller.py` (reads the house,
drives the devices) · `config_flow.py` (setup and options) · `climate.py` / `sensor.py` /
`binary_sensor.py` / `switch.py` (entities) · `panel.py` + `frontend/heatwise-panel.js` (sidebar panel) · `frontend/heatwise-card.js` (dashboard card) ·
`voice.py` (Assist sentences and intents).

## Support

HeatWise is free and open source, built in my spare time. If it helps your home, you can buy me a coffee ☕ or send something via Revolut – it keeps the project going.

<a href="https://buymeacoffee.com/razvanr1"><img src="https://img.buymeacoffee.com/button-api/?text=Buy%20me%20a%20coffee&emoji=%E2%98%95&slug=razvanr1&button_colour=FFDD00&font_colour=000000&font_family=Inter&outline_colour=000000&coffee_colour=ffffff" alt="Buy me a coffee" height="45"></a>
<a href="https://revolut.me/mirceah6ec"><img src="https://img.shields.io/badge/Revolut-191C1F?style=for-the-badge&logo=revolut&logoColor=white" alt="Revolut" height="45"></a>

## License

[MIT](LICENSE)

---

## 🇷🇴 Pe scurt, în română

**HeatWise – încălzire inteligentă și hibridă pentru Home Assistant.** HeatWise e o integrare pentru Home Assistant care rulează complet local și face câteva lucruri:

- **Alege cu ce încălzește.** Compară prețul gazului cu cel al curentului, ținând cont de eficiența aerului condiționat la temperatura de afară, sau folosește un prag de temperatură. În zilele blânde încălzește cu AC-urile, iar centrala stă.
- **Conduce totul ca un singur sistem:** centrala, capetele termostatice și AC-urile, după senzorii din camere, programul tău și cine e acasă. Respectă modificările făcute de mână.
- **Arată cât gaz consumă centrala și cât costă**, estimat din timpul și puterea arzătorului, cu apa caldă separat, și corectat după indexul contorului – din integrarea furnizorului sau scris de tine în panou.
- **E cald la timp:** învață cât de repede se încălzește casa, pornește din timp înainte de program, se oprește mai devreme când camera rămâne caldă oricum până la finalul programului și încălzește când vii spre casă.
- **Simte ferestrele deschise** și fără senzori, din scăderea bruscă a temperaturii, și te anunță de ferestre lăsate deschise, de aparate care nu mai răspund și îți trimite un raport săptămânal cu consumul și costul.
- **Are card pentru dashboard și comenzi vocale:** un card HeatWise compact pentru orice dashboard și propoziții pentru Assist, de exemplu „pune casa pe eco” sau „cât a costat încălzirea luna asta”.
- **Se explică.** Panoul din bara laterală și senzorul *Decizie* spun pe înțelesul tuturor de ce casa are temperatura pe care o are.
- **Poate doar să observe**, ca să-l încerci lângă ce ai acum fără să atingă vreun aparat.

**Instalare:** apeși butonul **HACS** de mai sus (sau în HACS → ⋮ → Custom repositories adaugi
`https://github.com/RazvanR1/HeatWise`, tip **Integration**), instalezi **HeatWise**, repornești
Home Assistant și îl adaugi din **Setări → Dispozitive și servicii → Adaugă integrare → HeatWise**.
Camerele, prețurile și priza centralei le adaugi din butonul **Configurează** al integrării.
HeatWise vorbește română automat dacă Home Assistant e în română, sau alegi limba din opțiunile lui.
Documentația completă în română: [README.ro.md](README.ro.md).

Dacă HeatWise îți e de folos, mă poți susține cu o cafea: [buymeacoffee.com/razvanr1](https://buymeacoffee.com/razvanr1) ☕ sau prin Revolut: [revolut.me/mirceah6ec](https://revolut.me/mirceah6ec)
