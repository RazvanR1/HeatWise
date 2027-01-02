# Changelog

## 1.9.3

- Temperatures set on the thermostat itself (its own card or its buttons) are no longer ignored when they equal the last one HeatWise sent, or come within 45 seconds of a HeatWise command. Before, after setting 26° and then going back to 21°, HeatWise could keep sending 26°. Now it ignores only the echo of its own commands; any other value replaces the previous manual one. One exception: for 45 seconds after a command, the exact temperature from before it, set on the buttons, still counts as a late reading

## 1.9.1

- The release now comes as a zip file, so GitHub can count the downloads. Nothing else changes.

## 1.9.0

### Electric heaters

- Electric heaters (convectors, oil-filled, ceramic, infrared) behind a `generic_thermostat` or any thermostat entity are fully supported: put them in a room's valves, no boiler needed
- Energy and cost: per room, the heaters' power sensors (smart plugs), or the rated power of each heater, counted while its thermostat says it heats. Priced at the electricity price (tariff by the hour, days off and price sensor included)
- New sensors: electric heater energy and cost today, this month, this year and in total (for the Energy dashboard); the heating cost, the panel's usage table, the weekly and monthly reports and the voice answer about the cost include them
- The weekly valve exercise skips electric heaters by itself: a `generic_thermostat` counts as an electric heater, other thermostats with the new "These are electric heaters" option or a heater power. Real valves in other rooms are still exercised

## 1.8.3

- Rooms now learn how fast they warm up: a radiator valve is set above the room's target (to open it, plus its calibration) and an AC too, so a warm-up was measured against a temperature the room never reached and never ended. Only the whole house learned; the rooms used the house's rate. Preheat and the per-room thermal model now learn per room
- A week or a month that ended while Home Assistant was restarting is no longer lost: the Sunday and the first-of-the-month reports have it to compare against
- One evaluation at a time: a slow thermostat or weather forecast could let two run together and send every command twice (counting it twice towards the "a command did not arrive" message)
- Panel, °F: the temperature and dew point of the Humidity rooms are shown in °F, not °C

## 1.8.2

- Voice: the status answer says the reason in the language spoken, not in the HeatWise language

## 1.8.1

- Voice: the Assist sentences now also register on Home Assistant 2026.12 and newer, which changed how sentence triggers are added (1.8.0 registered only the AI agent tools there)

## 1.8.0

### Dashboard card

- New HeatWise card for any dashboard: the house temperature and target with + and −, what HeatWise is doing, the modes (Schedule, Comfort, Eco, Away, Boost), one line per room and the heating cost today and this month
- It comes with the integration and loads by itself: Edit dashboard → Add card → HeatWise, no resource to add and nothing to install from HACS frontend
- A visual editor picks the house (when there are several) and hides the modes, rooms or cost. In YAML: `type: custom:heatwise-card` with `house`, `show_presets`, `show_rooms`, `show_cost`
- Tap the house name to open the HeatWise panel, a room or the temperature for its details. Shown in the HeatWise language or the language of Home Assistant

### Voice (Assist)

- Talk to HeatWise through Home Assistant's voice assistant, in all 9 languages, with nothing to set up: "set the house to eco", "switch the bedroom to comfort", "how much did the heating cost this month", "how is the heating in the bedroom" (in Romanian "pune casa pe eco", "cât a costat încălzirea luna asta", "cum merge încălzirea în dormitor")
- The modes are Schedule, Comfort, Eco, Away and Boost; the cost is today, this month or this year (this month when not said); the status says the temperature, the target and why
- Every sentence holds a HeatWise word (a mode, "heating", "HeatWise"), so Home Assistant's own sentences such as "set the living room to 21 degrees" keep working as before
- AI conversation agents (OpenAI, Anthropic, Google, Ollama) get the same three as tools: HeatWiseSetMode, HeatWiseHeatingCost and HeatWiseStatus

### Documentation

- README (English and Romanian) brought up to date with everything since 1.2: the card, voice, optimal stop, valve care and batteries, workday schedules, nearby eco; new panel screenshots with people and humidity, and screenshots of the card

## 1.7.0

### Damp and mould

- Cold and damp counts too: a room under 16 °C (option "A cold room is at risk below") is at risk already at 5 % under the humidity limit, because its walls are colder. After the usual time HeatWise sends a message; it does not heat more for this
- Watch rooms that HeatWise does not heat, such as the kitchen or a bathroom (option "Also watch these rooms"): pick their humidity sensors, the name comes from the sensor's area and the temperature from a sensor on the same device. They get the same messages and are included in the "good time to air" hints
- Better airing advice in the message: whether the air outside is drier right now (then air for 5 minutes in frost, 10 when cool, 15 when mild) or too damp to help (then warm the room a little or run a dehumidifier, and wait for HeatWise's airing hint)
- New "Mould risk" binary sensors for every room with a humidity sensor and every watched room, with humidity, temperature, dew point, why it is damp and for how long
- Panel: a Humidity section with every room's humidity and temperature, amber while damp, red at mould risk

### Electricity price by the hour

- New option "Electricity price by time of day" for day/night (bizonom) or peak tariffs, written as `07:00-22:00=1.20; 22:00-07:00=0.75`; intervals can run past midnight, hours left out use the fixed price. The flat price stays the default
- New option "Electricity price on weekends and holidays" for tariffs that are cheap all weekend (workday sensor, else Saturday and Sunday)
- The gas against AC choice and the AC costs (today, month, year, run log, reports) use the price of the hour. A price sensor still wins over both
- Heat source sensor: new attributes `electricity_price_now`, `electricity_price_from` (sensor, tariff, day_off or flat) and `electricity_price_changes_at`

### Energy dashboard and long-term statistics

- New running totals that never reset, so Home Assistant keeps their long-term statistics: gas cost, AC heating energy and cost, hot water gas and total heating cost (`…_total`). Energy in kWh and gas in m³ are `total_increasing`, money is `total` without a reset. On the first start they begin with what this year counted so far
- New price sensors `…_gas_price` (per m³) and `…_electricity_price` (per kWh, following the tariff of the hour), in the units the Energy dashboard asks for "Use an entity with current price"
- README: how to set up the Energy dashboard with HeatWise

## 1.6.0 - unreleased

### Smarter warm-up and optimal stop

- Every room gets its own small thermal model: how strong its heating is, how fast it loses heat to the outside (learned from cool-downs, as for optimal stop) and the dead time before the room starts to warm after the heating starts (water and radiators heat up first). The warm-up time before the schedule now follows the outdoor temperature by itself and includes that dead time. Until the model is learned, the plain learned warm-up rate is used as before
- Self-correcting preheat: when comfort starts after a warm-up, HeatWise checks whether the room was warm on time. Late, it starts earlier next time; warm long before, it starts later (bounded between 0.7× and 1.6×)
- Preheat and optimal stop use the mean forecast temperature of the whole time until the schedule changes, not only the hour at its end
- Decision sensor: new `thermal_model` attribute per room; rooms that were removed no longer show in `cooling_rate` and `heat_up_rate`

### Who is where, in the panel

- The house card shows the people of the house, and every room card the people linked to that room, each with their status: home, on the way home, nearby or away, with the distance (from the Proximity sensors, matched by name, e.g. `sensor.home_maria_distance` for `person.maria`) and the zone they are in (e.g. Work). The panel refreshes a few seconds after anyone's location changes

### Monthly report

- On the 1st of every month at 19:00 a notification about the month that ended: gas for heating (and hot water apart, when it can be told), AC electricity, the total, how much the ACs saved (or cost more) against making the same heat with gas (from the AC's efficiency at the outdoor temperature of the time and the boiler's efficiency), and the cost per degree-day against the month before, so a colder month is not mistaken for a worse one
- New option "Monthly report" (Notifications, on by default) and button "Send monthly report". The savings are counted from this version on, so the first report (1 January) has them only for the part of December after the update

### Seven more languages

- HeatWise now speaks German, French, Hungarian, Italian, Spanish, Polish and Dutch, besides English and Romanian: setup and options, entity names, the panel, the decision texts, the notifications and the weekly and monthly reports. Automatic follows Home Assistant's language; the language option lists all nine
- Numbers in the reports use the decimal comma and thousands separator of the language, and month names their own form (e.g. "2026. november", "noviembre de 2026")
- The new translations were not written by native speakers: corrections are welcome

## 1.5.0 - unreleased

### Rooms for their own people

- A room can be linked to the people who use it (room options: "People of this room" and, optional, "Distance of this room's people"). Its away level, long absence, nearby eco and warm-up when they head home then follow only them, whoever else is home: a son away at university keeps his radiator low until he is on his way home, while the rest of the house stays on its schedule. The away delay, the nearby and warm-up distances and the long absence settings are the house ones
- When they are home and the rest of the house is away, their room keeps its schedule (a valve room can still call the boiler, without warming the whole house up)
- New reasons: "This room's people are away / away for long / close by / on the way home". Room thermostats get a `people_home` attribute
- Rooms without linked people work as before

## 1.4.1 - unreleased

### New panel look

- The sidebar panel is redesigned: more compact and more modern. Rooms come right after the house, each room card shows the temperature and target on one line, and the presets are a single segmented control with icons
- The status row also shows when someone is nearby or on the way home, and whether today is a workday or a weekend/holiday (with a workday sensor)
- The house card shows what the smart features are doing now: warming up, optimal stop, open window, mould risk, good time to air, valve exercise and low batteries. A room that stopped early or is warming up shows it with its own icon
- New Batteries section with the level of every battery HeatWise watches; low ones in red
- The 24-hour chart, consumption and runs can be folded away; runs start folded, with today's count and cost in the title
- Decision sensor: `day_off`

## 1.4.0 - unreleased

Versions 1.2 and 1.3 were not released on their own: everything below comes in 1.4.0.

### Nearby and schedules for days off

- Nearby: with the distance sensors of the Proximity integration and a "nearby" limit (Smart start, e.g. 5 km), a house with nobody home but someone closer than that stays at eco instead of away (reason "Nobody home, but someone is close by"). Heading home still warms it to comfort. Off by default (0 km)
- Weekends and holidays: with a workday sensor (the Workday integration knows your country's public holidays) the house, and every zone, can have a second schedule that is used while the sensor is off. Like any schedule step, switching to it ends manual changes
- Decision sensor: `nearby`, `schedule_in_use`

### Device care

- Valve calibration: in a zone with a room temperature sensor, each radiator valve's setpoint is moved by how much warmer the valve reads than the room (smoothed over about 10 minutes, at most 3 °C), so the room reaches the target. A closed valve (frost level) is not moved. Per zone, on by default; turn it off for a valve in external sensor mode
- Weekly valve exercise: Mondays at 10:00 local time the valves open fully for 5 minutes, also in summer. Per zone, on by default
- Commands that do not arrive: HeatWise already sends a setpoint again every minute until the device shows it; after 5 tries over 5 minutes it now tells you (with the "stops responding" notification)
- Low battery: battery sensors (below 20 %, again after a new battery above 30 %) and battery binary sensors of the devices HeatWise uses (thermostats, valves, ACs, room, humidity and window sensors) send one notification. New option in Notifications, on by default
- Decision sensor: `valve_offset`, `valve_exercise`, `low_battery`

### Optimal stop

- Optimal stop: HeatWise learns how fast every room cools down while nothing heats it (Newton's law, one constant per room, from about a day of normal use, starting from the peak so the heat left in the radiators does not count). When comfort ends within an hour and the room will still be within half a degree of comfort at the end, the room goes to eco early (reason "Stays warm until comfort ends"). If the room cools faster than expected it heats again until comfort ends. On by default, does nothing until a room has learned; options in Smart start
- The decision sensor shows the rooms that stopped early (`stopped_early`) and the learned cooling constants (`cooling_rate`, per hour)
- README badges: version and HACS default

## 1.1.3 - 2026-12-14

- HeatWise is now in the HACS default list
- Home Assistant 2026.11 and newer: the HeatWise thermostats again use their own limits (5–30 °C, 41–86 °F) and step instead of Home Assistant's defaults (7–35 °C). Only the temperatures and the unit moved to the new native names in 2026.11, so the limits and the step are set under their usual names on every version
- The tests now also run on Python 3.14, which installs the current Home Assistant

## 1.1.2 - 2026-12-14

- Fahrenheit in the panel: the + and − buttons take the limits and the step from the HeatWise thermostat (41–86 °F, whole degrees in °F; 5–30 °C, half degrees in °C) instead of a fixed 5–30, so they work in homes set to °F. Without a target they start from the room temperature. The "room is behind" mark uses 0.5 °F in °F homes

## 1.1.1 - 2026-12-14

- Fahrenheit: HeatWise now works in homes set to °F. It still thinks in °C and converts at the edges with Home Assistant's own unit conversion: readings from sensors, thermostats and the weather come in from the unit they report in, setpoints go out to thermostats in °F, and the settings are shown and typed in °F (default levels 70 / 64 / 61 / 45 °F). Homes in °C see no change
- Diagnostics leave out the house name, people, notification targets, arrival sensors and who is heading home, so the file can be attached to a public issue
- Taking the main thermostat back from the fallback preset restores only the preset it had before, or *manual* when the thermostat has one. Otherwise HeatWise leaves the preset alone and sends a notification, instead of picking the first other preset (which could be *away* or *boost*)

## 1.1.0 - 2026-12-09

- Smart start learns how the warm-up speed of every room depends on the outdoor temperature: after a few warm-ups on colder and milder days, a cold morning starts the heating earlier than a mild one
- Weather forecast (optional, *House*): with a weather entity that has an hourly forecast, the early start uses the temperature expected when the schedule turns on, the choice between the boiler and the ACs looks at the next hours too (2 by default, *Smart start*), and with a stop-heating temperature the heating stops when every coming hour will be warm enough
- Long absence (optional, *House*): after a number of hours with nobody home (off by default), the house is lowered further, e.g. to 14 °C. Warming up when someone heads home still works, and mould protection still applies
- A room with both an AC and a radiator valve is now warmed early through the valve (the boiler runs for it); the AC still never starts before the schedule

## 1.0.0 - 2026-12-04

First stable release, after a heating season of daily use.

- The repository now passes every Marketplace (HACS) check, including the brand icons shipped with the integration, ready for the default list
- No changes to the integration itself since 0.9.5

## 0.9.5 - 2026-12-04

- Run log like a spreadsheet: filters for the period (today, yesterday, 7 days, 30 days, everything), the device and what it ran for, and a total row (runs, burn time, gas, electricity, cost) for what the filters show
- Safety fallback: no longer applied on every shutdown by default, since a restart looks the same (new option to turn it on). When HeatWise finds the main thermostat in the fallback preset (e.g. its own program, set by hand or by a watchdog), it takes it back to manual

## 0.9.4 - 2026-12-04

- Run log: sorting by any column other than the time lists the runs of all days together (with the date on each row), so the most expensive or longest runs can be found across days

## 0.9.3 - 2026-12-03

- Gas use without a smart plug: a flame sensor (OpenTherm, ems-esp, ebusd or the boiler's own integration) for the burner time, a modulation sensor (%) to weigh the gas and a hot water sensor to count the tap water exactly. As a last resort the burner time can come from the main thermostat's "heating"
- Safety when HeatWise is not in charge: on shutdown of Home Assistant, when control is switched off or when HeatWise is removed, the main thermostat can be set to a fixed temperature or to one of its presets (e.g. its own program), which is restored when HeatWise is back
- The panel now reloads by itself whenever its file changes, even within the same version
- Fix: no deprecation warning about the device link on Home Assistant versions where device info is a dataclass
- Run log: today is shown open and every earlier day folded into one line with its totals (tap to open); sort by any column; filter by device

## 0.9.2 - 2026-12-03

- Run log in the panel: every run of the boiler and of each AC, with the exact start and stop of every burn, how long it ran, what for (heating, hot water, the rooms that asked), the gas or electricity and the cost. Pauses shorter than 10 minutes count as the same run; the last 500 runs are kept

## 0.9.1 - 2026-12-01

- Fix: at night (eco), with nobody home or with a window open, a cool room with a radiator valve no longer turns the main thermostat up above the house target. Before, a kitchen at 18.7 °C at night turned the house up to 20.5 °C
- New setting in *House*: night temperature. Between two times (00:00–06:00 by default) eco is lowered to it
- New setting in *House*: morning temperature. Between two times (05:00–09:00 by default) comfort is capped at it, for a short morning before leaving

## 0.9.0 - 2026-11-22

- Heating efficiency: burner hours for heating per heating degree-day, as a sensor and in the weekly report against last week, so weeks with different weather can be compared
- Button to send the weekly report now
- Reminder to read the gas meter (every 14 days by default, 0 turns it off)

## 0.8.5 - 2026-11-19

- New setting in *House*: the highest temperature the main thermostat may be turned up to when a room with a radiator valve needs heat. Without valves on the other radiators, heating a cold valve room warms the whole house; with this limit the valve room stays a little cooler instead
- New settings in *Air conditioner and prices*: how far below its target a room starts its AC (0.5 °C) and how far above it stops it (0.3 °C; 0 stops right at the target)
- New option: heat with the AC once per schedule period. When a room reaches its target, its AC stays off until the next period of its schedule

## 0.8.4 - 2026-11-19

- Airing advice: with an outdoor humidity sensor, HeatWise compares the water in the air inside and outside and sends "good time to air" when a room is above 60 % and the outside air is clearly drier (at most every 6 hours, 8:00–22:00, when someone is home). It goes to the window alert targets too. The rooms are also shown in the decision sensor (`good_time_to_air`)
- New setting in *Air conditioner and prices*: what the rest of the house is kept at while the ACs heat (before: always the away temperature)
- The humidity wait for mould protection survives a restart of Home Assistant; before, every restart started the 2 hours over
- After Home Assistant starts, HeatWise waits up to 2 minutes for the outdoor, house and boiler sensors before its first decision, instead of choosing the boiler for a minute because the outdoor temperature was not known yet

## 0.8.3 - 2026-11-18

- An air conditioner is no longer started in the last 30 minutes of a comfort period (e.g. coming home at 22:40 with comfort until 23:00); one that is already running keeps going until the end

## 0.8.2 - 2026-11-18

- Fix: a radiator valve whose room needs heat is set 1 °C above the target until the room sensor reaches it. Valves open only well below their own setpoint, so before the boiler could run for a room whose valve stayed closed
- A room keeps asking for heat until it reaches its target, instead of stopping 0.3 °C below it

## 0.8.1 - 2026-11-18

- Mould protection in a room heated only by air conditioners now only sends the message to air the room; it no longer keeps the room warm, so no AC is started at night

## 0.8.0 - 2026-11-18

- Protection against mould: give a room (or the house) a humidity sensor and, after hours of high humidity (65 % for 2 h by default), HeatWise sends a message to air the room and keeps it at least 19 °C until the humidity is 3 % lower, even when nobody is home. All four values can be changed in *Smart start*
- The message goes to the window alert targets too, so whoever is home can open the window

## 0.7.6 - 2026-11-18

- A room with radiator valves that needs heat now really starts the boiler: the main thermostat is asked for a little more than it reads (at most 1.5 °C above the room's target), because it usually sits in another, warmer room. This also works while the ACs heat other rooms

## 0.7.5 - 2026-11-18

- Fix: turning *HeatWise control* off, removing HeatWise, or removing a room now switches off the air conditioners HeatWise had switched on, instead of leaving them heating at the boosted setpoint
- HeatWise has its own icon and logo in Home Assistant 2026.3+ (light and dark)
- Bug report and idea forms on GitHub, in English and Romanian

## 0.7.4 - 2026-11-18

- New option *Also send the window alerts to*: notify services that get only the window messages, e.g. the phone of someone else at home, while the main targets keep getting every message

## 0.7.3 - 2026-11-18

- Fix: once the early start begins it now lasts until the schedule turns to comfort. Before, it stopped as soon as the room touched comfort and the main thermostat jumped between comfort and eco every few minutes

## 0.7.2 - 2026-11-18

- Fix: the early start before the schedule no longer turns on air conditioners (it started a bedroom AC at 4 in the morning). ACs warm a room in minutes, so they start at the schedule; the early start is for the boiler and radiator valves

## 0.7.1 - 2026-11-17

- Fix: the gas (and hot water) of a burner run still in progress was lost when Home Assistant restarted, e.g. after an update. It is now booked when Home Assistant stops, and every 5 minutes during a long run

## 0.7.0 - 2026-11-17

- Gas meter reading typed in by hand: a field in the panel and a `Gas meter reading` entity. Every reading corrects the gas estimate right away, without waiting for the supplier. An older index still shown by the supplier's sensor is ignored instead of being taken for a new meter
- Hot water counted apart: on a combi boiler, burner time while the main thermostat is not calling for heat is hot water. New hot water gas and cost sensors for today, this month and this year; the heating cost and the weekly report leave it out
- Gas counted by the plug power: a burn at a higher power than usual (the fan of a modulating boiler spins faster when it burns more) counts proportionally more. Meter readings calibrate against this weighted time
- Open windows guessed from a fast temperature drop (0.8 °C in 10 minutes by default), without window sensors. The room goes to frost protection until it warms up again, at most 30 minutes, with a notification. Uses room sensors and the wall thermostat only, never a valve's or an AC's own reading
- Valves that copy the main thermostat now close when their room has an open window

## 0.6.1 - 2026-11-15

- Rooms are linked to the house device the way Home Assistant 2026.11 expects (`via_device_id`), removing the deprecation warning

## 0.6.0 - 2026-11-15

- Warm on time: HeatWise learns how fast every room warms up and starts comfort early, so the room is warm when the schedule turns to comfort
- Coming home: with Proximity distance sensors the house goes back to comfort while someone is heading home
- Notifications to any notify service: window opened, a thermostat, valve or AC that stopped responding, and a weekly report on Sunday at 19:00 with gas, AC electricity and cost
- Language option for HeatWise only (automatic, English, Romanian), used by the panel, the decision texts and the notifications

## 0.5.1 - 2026-11-14

- Upgrading from 0.3/0.4: the gas already counted now fills this month and this year, with its cost, instead of starting from zero

## 0.5.0 - 2026-11-14

- Consumption and cost for today, this month and this year: gas (m³ and money), AC electricity while heating (kWh and money, from the ACs' power sensors) and the total cost of heating
- Costs are booked with the price in force at the time, so a price change does not rewrite the past
- Panel: "Consumption and cost" table with today / this month / this year
- New per-room option: AC power sensors

## 0.4.0 - 2026-11-14

- New "Boiler and air conditioner" page at setup and in Configure: boiler type, maximum heating power and efficiency, AC heating capacity and power input or energy class, all from the datasheet and all optional
- The cost comparison and the first guess of gas per burner hour use those numbers; anything left empty gets an average for that kind of device
- The heat source and gas sensors show which values are in use and where they came from

## 0.3.0 - 2026-11-13

- Gas use and cost: estimated from the burner time (m³ per burner hour), with sensors for today, the running total (Energy dashboard) and today's cost
- Learns the real m³ per burner hour from a gas meter index sensor (supplier integration or pulse counter); a meter replacement only resets the baseline
- Panel: gas today tile with the cost

## 0.2.1 - 2026-11-13

- Panel: fewer time labels on the chart on phones so they do not overlap
- README: screenshots of the panel

## 0.2.0 - 2026-11-13

- New HeatWise panel in the sidebar: the house and every room with temperatures, targets and presets, why HeatWise decided what it did, the heat source, burner time, the AC/gas cost comparison and a 24 hour chart. Switch between "in control" and "observe only" from it. English and Romanian

## 0.1.3 - 2026-11-12

- The away delay starts only when someone actually leaves home; an empty house at start-up is away right away

## 0.1.1 - 2026-11-12

- Fix: the "Air conditioner and prices" options page did not open
- Use the native climate temperature properties on Home Assistant 2026.11+

## 0.1.0 - 2026-11-12

First release.

- House with an optional main thermostat, schedule, presence, windows and comfort / eco / away / frost levels
- Zones with radiator valves (TRV), air conditioners, room sensor, windows and their own schedule
- Hybrid heating: picks the boiler or the air conditioners by price (gas vs electricity and the AC efficiency at the outdoor temperature) or by an outdoor threshold
- AC regulated on the room sensor, only the units HeatWise switched on are switched off by it; a person's manual use is respected
- Boiler demand from rooms with valves, valves that copy the main thermostat
- Manual changes kept for a set time or until the next schedule step
- Stop heating when it is warm outside
- Burner on / runtime today from a smart plug on the boiler
- Observe-only mode: shows what it would do without touching any device
- Decision sensor that explains every choice, English and Romanian
