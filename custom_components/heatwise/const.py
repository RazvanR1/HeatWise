"""Constants for HeatWise."""

from __future__ import annotations

DOMAIN = "heatwise"
PLATFORMS = ["climate", "sensor", "binary_sensor", "switch", "number", "button"]

HOUSE_ZONE_ID = "house"

# House settings (config entry data/options)
CONF_NAME = "name"
CONF_BOILER = "boiler_entity"
CONF_HOUSE_SENSOR = "house_temp_sensor"
CONF_HOUSE_HUMIDITY = "house_humidity_sensor"
CONF_ZONE_HUMIDITY = "humidity_sensor"
CONF_MOULD = "mould_protection"
CONF_MOULD_RH = "mould_humidity"
CONF_MOULD_HOURS = "mould_hours"
CONF_MOULD_TEMP = "mould_min_temp"
DEFAULT_MOULD_RH = 65.0
DEFAULT_MOULD_HOURS = 2.0
DEFAULT_MOULD_TEMP = 19.0
MOULD_HYSTERESIS = 3.0
CONF_MOULD_COLD = "mould_cold_temp"  # below this, a damp room is at risk even under the humidity limit
DEFAULT_MOULD_COLD = 16.0
MOULD_COLD_RH_MARGIN = 5.0  # "damp" for a cold room: this much under the humidity limit
CONF_HUMIDITY_WATCH = "humidity_watch"  # humidity sensors of rooms HeatWise does not heat
WATCH_PREFIX = "watch:"  # key of a watched room: the prefix and its humidity sensor
CONF_OUTDOOR_HUMIDITY = "outdoor_humidity_sensor"
CONF_VENTILATE = "ventilation_advice"
VENT_MIN_RH = 60.0  # suggest airing only when a room is this humid
VENT_MIN_DIFF = 2.0  # g/m³ drier outside than inside before airing is worth it
VENT_COOLDOWN_HOURS = 6
VENT_HOURS = (8, 22)  # local hours in which a hint may be sent
CONF_BOILER_WHILE_AC = "boiler_while_ac"
CONF_VALVE_CEILING = "valve_rooms_house_max"
CONF_AC_START_BELOW = "ac_start_below"
CONF_AC_STOP_ABOVE = "ac_stop_above"
CONF_AC_ONCE = "ac_once_per_period"
CONF_METER_REMINDER = "meter_reminder_days"
CONF_NIGHT_TEMP = "night_temp"
CONF_NIGHT_START = "night_start"
CONF_NIGHT_END = "night_end"
DEFAULT_NIGHT_START = "00:00:00"
DEFAULT_NIGHT_END = "06:00:00"
CONF_MORNING_TEMP = "morning_temp"
CONF_MORNING_START = "morning_start"
CONF_MORNING_END = "morning_end"
DEFAULT_MORNING_START = "05:00:00"
DEFAULT_MORNING_END = "09:00:00"
DEFAULT_METER_REMINDER = 14  # 0: off
HDD_BASE = 18.0  # heating degree-days are counted below this outdoor temperature
DEFAULT_AC_START_BELOW = 0.5
DEFAULT_AC_STOP_ABOVE = 0.3
CONF_OUTDOOR = "outdoor_sensor"
CONF_PERSONS = "persons"
CONF_AWAY_DELAY = "away_delay"
CONF_SCHEDULE = "schedule_entity"
CONF_WINDOWS = "window_sensors"
CONF_COMFORT = "comfort_temp"
CONF_ECO = "eco_temp"
CONF_AWAY = "away_temp"
CONF_FROST = "frost_temp"
CONF_WARM_OFF = "warm_off_threshold"
CONF_OVERRIDE_MINUTES = "override_minutes"
CONF_LANGUAGE = "language"

# Open window guessed from a fast temperature drop
CONF_WINDOW_DETECT = "window_detect"
CONF_WINDOW_DROP = "window_drop"
CONF_WINDOW_DROP_MINUTES = "window_drop_minutes"
CONF_WINDOW_HOLD = "window_hold_minutes"
LANG_AUTO = "auto"
LANGUAGES = (LANG_AUTO, "en", "ro", "de", "fr", "hu", "it", "es", "pl", "nl")

# Smart start: preheat before the schedule, warm up when someone heads home
CONF_PREHEAT = "preheat"
CONF_PREHEAT_MAX = "preheat_max_minutes"
CONF_COAST = "optimal_stop"
CONF_COAST_MAX = "optimal_stop_max_minutes"
CONF_COAST_MARGIN = "optimal_stop_margin"
CONF_ARRIVAL_SENSORS = "arrival_sensors"
CONF_ARRIVAL_KM = "arrival_km"
CONF_NEARBY_KM = "nearby_km"  # nobody home but someone this close: eco instead of away
CONF_WORKDAY = "workday_sensor"
CONF_SCHEDULE_OFFDAY = "schedule_offday"  # used instead of the schedule when the workday sensor is off

# Notifications
CONF_NOTIFY = "notify_targets"
CONF_NOTIFY_WINDOW_TARGETS = "notify_window_targets"
CONF_NOTIFY_WINDOW = "notify_window"
CONF_NOTIFY_OFFLINE = "notify_offline"
CONF_NOTIFY_BATTERY = "notify_battery"
CONF_WEEKLY_REPORT = "weekly_report"
CONF_MONTHLY_REPORT = "monthly_report"

# Hybrid / prices
CONF_HYBRID_MODE = "hybrid_mode"
CONF_AC_THRESHOLD = "ac_threshold"
CONF_AC_MIN_OUTDOOR = "ac_min_outdoor"
CONF_AC_OFFSET = "ac_offset"
CONF_GAS_PRICE_ENTITY = "gas_price_entity"
CONF_GAS_PRICE = "gas_price"
CONF_EL_PRICE_ENTITY = "electricity_price_entity"
CONF_EL_PRICE = "electricity_price"
TOTAL_METRICS = ("ac_kwh", "ac_cost", "gas_cost", "dhw_m3", "dhw_cost", "heater_kwh", "heater_cost")
CONF_EL_TARIFF = "electricity_tariff"  # time of use: "07:00-22:00=1.20; 22:00-07:00=0.75"
CONF_EL_PRICE_OFFDAY = "electricity_price_offday"  # whole-day price on weekends and holidays
CONF_BOILER_EFFICIENCY = "boiler_efficiency"
CONF_COP_AT_7 = "cop_at_7"

# Equipment (from the datasheet / energy label, all optional)
CONF_BOILER_MODEL = "boiler_model"
CONF_BOILER_TYPE = "boiler_type"
CONF_BOILER_POWER_KW = "boiler_power_kw"
CONF_BOILER_EFFICIENCY_PCT = "boiler_efficiency_pct"
CONF_AC_MODEL = "ac_model"
CONF_AC_HEAT_W = "ac_heat_w"
CONF_AC_INPUT_W = "ac_input_w"
CONF_AC_ENERGY_CLASS = "ac_energy_class"

# Boiler power plug
CONF_BOILER_POWER = "boiler_power_sensor"
CONF_BURNER_THRESHOLD = "burner_threshold"
CONF_FLAME_SENSOR = "flame_sensor"  # binary sensor, on while the burner burns (OpenTherm, ems-esp, ebusd)
CONF_MODULATION_SENSOR = "modulation_sensor"  # % of burner power: weighs the gas
CONF_HOT_WATER_SENSOR = "hot_water_sensor"  # binary sensor, on while the boiler heats tap water
CONF_BURNER_FROM_THERMOSTAT = "burner_from_thermostat"  # last resort: the thermostat says "heating"
BURNER_PLUG = "plug"
BURNER_FLAME = "flame"
BURNER_THERMOSTAT = "thermostat"
CONF_FALLBACK = "fallback_mode"
CONF_FALLBACK_TEMP = "fallback_temp"
CONF_FALLBACK_PRESET = "fallback_preset"
CONF_FALLBACK_ON_STOP = "fallback_on_shutdown"
FALLBACK_KEEP = "keep"
FALLBACK_TEMP = "temperature"
FALLBACK_PRESET = "preset"
CONF_GAS_METER = "gas_meter_entity"
CONF_GAS_RATE = "gas_rate"
CONF_GAS_KWH_PER_M3 = "gas_kwh_per_m3"
CONF_GAS_BY_POWER = "gas_by_power"
CONF_SPLIT_HOT_WATER = "split_hot_water"

# Zones
CONF_ZONES = "zones"
CONF_ZONE_ID = "zone_id"
CONF_ZONE_NAME = "zone_name"
CONF_ZONE_SENSOR = "temp_sensor"
CONF_ZONE_TRVS = "trvs"
CONF_ZONE_ACS = "acs"
CONF_ZONE_FOLLOW_BOILER = "trv_follow_boiler"
CONF_ZONE_AC_POWER = "ac_power_sensors"
CONF_ZONE_TRV_CALIBRATE = "trv_calibrate"
CONF_ZONE_TRV_EXERCISE = "trv_exercise"
# Electric heaters (a generic_thermostat or any climate entity around a heater)
CONF_ZONE_ELECTRIC = "electric_heaters"  # the room's "valves" are electric heaters
CONF_ZONE_HEATER_POWER = "heater_power_sensors"  # their plugs (W)
CONF_ZONE_HEATER_WATTS = "heater_watts"  # rated power of each heater, without plugs
ELECTRIC_PLATFORMS = ("generic_thermostat",)  # climate platforms that are always electric

# Consumption periods
PERIODS = ("today", "month", "year")
STORED_PERIODS = ("today", "week", "month", "year")
AC_POWER_MAX_GAP_SECONDS = 900

DEFAULT_COMFORT = 21.0
DEFAULT_ECO = 18.0
DEFAULT_AWAY = 16.0
DEFAULT_FROST = 7.0
DEFAULT_AWAY_DELAY = 10
DEFAULT_OVERRIDE_MINUTES = 120
DEFAULT_AC_THRESHOLD = 8.0
DEFAULT_AC_MIN_OUTDOOR = -15.0
DEFAULT_AC_OFFSET = 2.0
DEFAULT_BOILER_EFFICIENCY = 0.92
DEFAULT_COP_AT_7 = 3.5
DEFAULT_BURNER_THRESHOLD = 30.0
DEFAULT_GAS_RATE = 1.5
DEFAULT_GAS_KWH_PER_M3 = 10.5
GAS_RATE_MIN = 0.2
GAS_RATE_MAX = 6.0
GAS_CALIBRATION_MIN_HOURS = 3.0
POWER_WEIGHT_MIN = 0.5
POWER_WEIGHT_MAX = 1.6
POWER_REF_HOURS = 10.0  # the reference burner power follows roughly the last 10 burner hours
HOT_WATER_GRACE_SECONDS = 90  # burner time right after a heat call still counts as heating
METER_SOURCE_SENSOR = "sensor"
METER_SOURCE_MANUAL = "manual"

DEFAULT_WINDOW_DROP = 0.8
DEFAULT_WINDOW_DROP_MINUTES = 10
DEFAULT_WINDOW_HOLD = 30
WINDOW_CLOSED_RISE = 0.3
WINDOW_MIN_OPEN_MINUTES = 3

DEFAULT_PREHEAT_MAX = 180
DEFAULT_ARRIVAL_KM = 15.0
DEFAULT_NEARBY_KM = 0  # off
DEFAULT_HEAT_RATE = 1.5  # °C per hour until HeatWise learns the house
HEAT_RATE_MIN = 0.2
HEAT_RATE_MAX = 6.0
HEAT_SESSION_MAX_HOURS = 6.0
HEAT_SAMPLES_KEEP = 30  # warm-ups remembered per room, with the outdoor temperature
HEAT_SAMPLES_MIN = 4  # warm-ups needed before the rate follows the outdoor temperature
HEAT_SAMPLES_SPREAD = 3.0  # °C of outdoor range the warm-ups must cover
HEAT_SLOPE_MAX = 0.3  # at most this much °C/h faster per °C warmer outside

# Optimal stop: a room that will stay warm until comfort ends stops heating early.
# Cooling follows Newton's law, dT/dt = -k (room - outdoor); k (per hour) is learned.
DEFAULT_COAST_MAX = 60  # minutes before the end of comfort, at most
DEFAULT_COAST_MARGIN = 0.5  # °C the room may lose below comfort by the end
COOL_K_MIN = 0.005
COOL_K_MAX = 0.5
COOL_MIN_HOURS = 1.0  # a cool-down shorter than this teaches nothing
COOL_MAX_HOURS = 8.0
COOL_MIN_DROP = 0.3  # °C
COOL_MIN_DIFF = 5.0  # °C between room and outdoor, else the drop is mostly noise
LAG_RISE = 0.2  # °C the room must gain before the heating counts as arrived
LAG_MAX_MINUTES = 120
PREHEAT_FACTOR_MIN = 0.7
PREHEAT_FACTOR_MAX = 1.6
COOL_COMFORT_SLACK = 0.2  # the room must be this close to comfort to stop early

# Weather forecast
CONF_WEATHER = "weather_entity"
CONF_FORECAST_HOURS = "forecast_hours"
DEFAULT_FORECAST_HOURS = 2
FORECAST_REFRESH_MINUTES = 30

# Long absence: a deeper setback after a day or more with nobody home
CONF_LONG_AWAY_HOURS = "long_away_hours"
CONF_LONG_AWAY_TEMP = "long_away_temp"
DEFAULT_LONG_AWAY_HOURS = 0  # off
DEFAULT_LONG_AWAY_TEMP = 14.0
ARRIVAL_MIN_PROGRESS_KM = 1.0
ARRIVAL_LATCH_MINUTES = 45
OFFLINE_MINUTES = 15

# Device care
TRV_OFFSET_MAX = 3.0  # °C a valve setpoint is moved at most to match the room sensor
TRV_OFFSET_SMOOTHING = 0.1  # per evaluation (a minute): follows a change in about 10 minutes
DELIVERY_ATTEMPTS = 5  # a setpoint not shown after this many sends...
DELIVERY_MINUTES = 5  # ...over at least this long is reported
EXERCISE_WEEKDAY = 0  # Monday
EXERCISE_HOUR = 10  # local time
EXERCISE_MINUTES = 5  # the valves stay fully open this long
BATTERY_LOW = 20  # %
BATTERY_OK = 30  # % (a new battery)
REPORT_WEEKDAY = 6  # Sunday
REPORT_HOUR = 19
STARTUP_GRACE_SECONDS = 120  # wait this long for sensors after Home Assistant starts
AC_NO_START_MINUTES = 30  # do not start an AC this close to the end of comfort

EVAL_INTERVAL_SECONDS = 60
DEBOUNCE_SECONDS = 2
OWN_COMMAND_GRACE_SECONDS = 45
WINDOW_DELAY_SECONDS = 60
STORAGE_VERSION = 1

SIGNAL_UPDATE = f"{DOMAIN}_update_{{}}"
