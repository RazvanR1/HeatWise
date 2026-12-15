"""Voice: HeatWise sentences for Assist, in every HeatWise language.

Two ways in, sharing the same answers:

* sentences for Home Assistant's own voice assistant, registered like the
  sentence triggers of automations ("set the house to eco", "how much did the
  heating cost this month", "how is the heating in the bedroom");
* intents with a description, which AI conversation agents (OpenAI, Claude,
  Gemini, Ollama...) offer to the model as tools.

Every sentence has a fixed HeatWise word in it (a mode, "heating", "HeatWise"),
so it never takes a sentence away from Home Assistant's built-in ones such as
"set the living room to 21 degrees".
"""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Any

import voluptuous as vol
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import intent

from . import engine
from .const import DOMAIN, HOUSE_ZONE_ID
from .smart import _num
from .units import from_celsius, ha_unit, unit_symbol

_LOGGER = logging.getLogger(__name__)

_DATA = f"{DOMAIN}_voice"
INTENT_SET_MODE = "HeatWiseSetMode"
INTENT_COST = "HeatWiseHeatingCost"
INTENT_STATUS = "HeatWiseStatus"
PERIODS = ("today", "month", "year")

# Per language: the words for each mode, the house and each period (all lower
# case, without punctuation), the sentence templates and the answers.
# In the templates <mode>, <house> and <period> stand for those words, {target}
# and {room} for any name.
VOICE: dict[str, dict[str, Any]] = {
    "en": {
        "modes": {
            "schedule": ["schedule", "program", "automatic", "auto"],
            "comfort": ["comfort"],
            "eco": ["eco", "economy"],
            "away": ["away"],
            "boost": ["boost"],
        },
        "house": ["house", "home", "heating", "heatwise", "whole house"],
        "periods": {"today": ["today"], "year": ["this year", "year"], "month": ["this month", "month"]},
        "set": [
            "(set|put|switch|turn) [the] {target} (to|on|in|into) [the] <mode> [mode]",
            "(set|put|switch|turn) [the] <house> (to|on|in|into) [the] <mode> [mode]",
            "<mode> mode (in|for|on) [the] {target}",
            "<mode> mode for [the] <house>",
        ],
        "cost": [
            "how much (did|does|has) [the] heating cost[ed] [me|us] [so far] [<period>]",
            "what (is|was|has been) [the] heating cost [so far] [<period>]",
            "[the] heating cost [so far] [<period>]",
        ],
        "status": [
            "how is [the] heating [doing] [(in|for) [the] {room}]",
            "what is heatwise doing [(in|for) [the] {room}]",
            "heating status [(in|for|of) [the] {room}]",
        ],
        "articles": ["the"],
        "reply": {
            "mode": "{name} is now on {mode}.",
            "cost": "Heating has cost {value} {period}.",
            "cost_period": {"today": "today", "month": "this month", "year": "this year"},
            "status": "{name}: {temp}, target {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise is off here.",
            "no_room": "I don't know a HeatWise room called {room}.",
            "no_house": "HeatWise is not set up yet.",
        },
    },
    "ro": {
        "modes": {
            "schedule": ["program", "programul", "automat"],
            "comfort": ["confort"],
            "eco": ["eco", "economic"],
            "away": ["plecat", "absent", "plecare"],
            "boost": ["boost", "turbo"],
        },
        "house": ["casa", "casă", "toată casa", "încălzirea", "incalzirea", "heatwise"],
        "periods": {
            "today": ["azi", "astăzi", "astazi"],
            "year": ["anul acesta", "anul ăsta", "anul asta", "anul"],
            "month": ["luna aceasta", "luna asta", "luna"],
        },
        "set": [
            "(pune|setează|seteaza|trece|treci|schimbă|schimba|comută|comuta) {target} (pe|în|in) [modul] <mode>",
            "(pune|setează|seteaza|trece|treci|schimbă|schimba|comută|comuta) <house> (pe|în|in) [modul] <mode>",
            "[modul] <mode> (în|in|pentru|la) {target}",
        ],
        "cost": [
            "(cât|cat) (a costat|costă|costa|ne-a costat|m-a costat) (încălzirea|incalzirea|căldura|caldura) [<period>]",
            "(cât|cat) am (plătit|platit|dat) pe (încălzire|incalzire|căldură|caldura) [<period>]",
            "costul (încălzirii|incalzirii) [<period>]",
        ],
        "status": [
            "cum (merge|e|este|stă|sta) (încălzirea|incalzirea) [(în|in|din) {room}]",
            "ce face heatwise [(în|in|din) {room}]",
            "starea (încălzirii|incalzirii) [(în|in|din) {room}]",
        ],
        "articles": [],
        "reply": {
            "mode": "{name} e acum pe {mode}.",
            "cost": "Încălzirea a costat {value} {period}.",
            "cost_period": {"today": "azi", "month": "luna aceasta", "year": "anul acesta"},
            "status": "{name}: {temp}, ținta {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise e oprit aici.",
            "no_room": "Nu știu o cameră HeatWise numită {room}.",
            "no_house": "HeatWise nu e configurat încă.",
        },
    },
    "de": {
        "modes": {
            "schedule": ["zeitplan", "programm", "automatik", "automatisch"],
            "comfort": ["komfort"],
            "eco": ["eco", "spar", "sparmodus"],
            "away": ["abwesend", "abwesenheit"],
            "boost": ["boost"],
        },
        "house": ["haus", "das haus", "heizung", "die heizung", "heatwise"],
        "periods": {
            "today": ["heute"],
            "year": ["dieses jahr", "in diesem jahr", "jahr"],
            "month": ["diesen monat", "in diesem monat", "monat"],
        },
        "set": [
            "(stell|stelle|schalte|setze|setz) {target} (auf|in) [den] <mode> [modus]",
            "(stell|stelle|schalte|setze|setz) <house> (auf|in) [den] <mode> [modus]",
            "<mode> modus (in|im|für) {target}",
        ],
        "cost": [
            "wie viel hat die heizung [<period>] gekostet",
            "was hat die heizung [<period>] gekostet",
            "wie hoch sind die heizkosten [<period>]",
            "heizkosten [<period>]",
        ],
        "status": [
            "wie läuft die heizung [(in|im) {room}]",
            "was macht heatwise [(in|im) {room}]",
            "heizungsstatus [(in|im|für) {room}]",
        ],
        "articles": ["der", "die", "das", "den", "dem"],
        "reply": {
            "mode": "{name} ist jetzt auf {mode}.",
            "cost": "Die Heizung hat {period} {value} gekostet.",
            "cost_period": {"today": "heute", "month": "diesen Monat", "year": "dieses Jahr"},
            "status": "{name}: {temp}, Ziel {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise ist hier aus.",
            "no_room": "Ich kenne keinen HeatWise-Raum namens {room}.",
            "no_house": "HeatWise ist noch nicht eingerichtet.",
        },
    },
    "fr": {
        "modes": {
            "schedule": ["planning", "programme", "automatique", "auto"],
            "comfort": ["confort"],
            "eco": ["éco", "eco", "économie", "economie"],
            "away": ["absence", "absent"],
            "boost": ["boost"],
        },
        "house": ["maison", "la maison", "chauffage", "le chauffage", "heatwise"],
        "periods": {
            "today": ["aujourd'hui", "aujourdhui"],
            "year": ["cette année", "cette annee", "année", "annee"],
            "month": ["ce mois-ci", "ce mois", "mois"],
        },
        "set": [
            "(mets|mettre|passe|passer|règle|regle) {target} (en|sur) [mode] <mode>",
            "(mets|mettre|passe|passer|règle|regle) <house> (en|sur) [mode] <mode>",
            "mode <mode> (dans|pour) {target}",
        ],
        "cost": [
            "combien (a coûté|a coute|coûte|coute) le chauffage [<period>]",
            "quel est le coût du chauffage [<period>]",
            "coût du chauffage [<period>]",
        ],
        "status": [
            "comment va le chauffage [(dans|pour) {room}]",
            "que fait heatwise [(dans|pour) {room}]",
            "état du chauffage [(dans|pour|de) {room}]",
        ],
        "articles": ["le", "la", "les", "l'"],
        "reply": {
            "mode": "{name} est maintenant en {mode}.",
            "cost": "Le chauffage a coûté {value} {period}.",
            "cost_period": {"today": "aujourd'hui", "month": "ce mois-ci", "year": "cette année"},
            "status": "{name} : {temp}, consigne {target}. {why}",
            "status_off": "{name} : {temp}, HeatWise est arrêté ici.",
            "no_room": "Je ne connais pas de pièce HeatWise appelée {room}.",
            "no_house": "HeatWise n'est pas encore configuré.",
        },
    },
    "hu": {
        "modes": {
            "schedule": ["ütemezés", "ütemezésre", "program", "programra", "automata"],
            "comfort": ["komfort", "komfortra", "komfort módba"],
            "eco": ["eco", "ecora", "eco módba", "takarékos", "takarékosra"],
            "away": ["távol", "távollét", "távollétre"],
            "boost": ["boost", "boostra"],
        },
        "house": ["ház", "a ház", "házat", "a házat", "fűtés", "a fűtés", "fűtést", "a fűtést", "heatwise"],
        "periods": {
            "today": ["ma"],
            "year": ["ebben az évben", "idén"],
            "month": ["ebben a hónapban", "a hónapban", "hónapban"],
        },
        "set": [
            "(állítsd|kapcsold|tedd) {target} <mode>",
            "(állítsd|kapcsold|tedd) <house> <mode>",
            "<mode> (mód|módba) {target}",
        ],
        "cost": [
            "mennyibe került a fűtés [<period>]",
            "[<period>] mennyibe került a fűtés",
            "mennyi volt a fűtés [<period>]",
            "fűtési költség [<period>]",
        ],
        "status": [
            "hogy áll a fűtés [{room}]",
            "mit csinál a heatwise [{room}]",
            "fűtés állapota [{room}]",
        ],
        "articles": ["a", "az"],
        "reply": {
            "mode": "{name} most {mode} módban van.",
            "cost": "A fűtés {period} {value} volt.",
            "cost_period": {"today": "ma", "month": "ebben a hónapban", "year": "idén"},
            "status": "{name}: {temp}, cél {target}. {why}",
            "status_off": "{name}: {temp}, a HeatWise itt ki van kapcsolva.",
            "no_room": "Nem ismerek {room} nevű HeatWise szobát.",
            "no_house": "A HeatWise még nincs beállítva.",
        },
    },
    "it": {
        "modes": {
            "schedule": ["programma", "automatico"],
            "comfort": ["comfort"],
            "eco": ["eco", "economia", "risparmio"],
            "away": ["assenza", "fuori casa"],
            "boost": ["boost"],
        },
        "house": ["casa", "la casa", "riscaldamento", "il riscaldamento", "heatwise"],
        "periods": {
            "today": ["oggi"],
            "year": ["quest'anno", "questanno", "anno"],
            "month": ["questo mese", "mese"],
        },
        "set": [
            "(metti|imposta|passa) {target} (in|su|a) [modalità] <mode>",
            "(metti|imposta|passa) <house> (in|su|a) [modalità] <mode>",
            "modalità <mode> (in|per|nel|nella) {target}",
        ],
        "cost": [
            "quanto (è costato|e costato|costa|ha costato) il riscaldamento [<period>]",
            "qual è il costo del riscaldamento [<period>]",
            "costo del riscaldamento [<period>]",
        ],
        "status": [
            "come va il riscaldamento [(in|nel|nella|per) {room}]",
            "cosa fa heatwise [(in|nel|nella|per) {room}]",
            "stato del riscaldamento [(in|nel|nella|per) {room}]",
        ],
        "articles": ["il", "lo", "la", "l'", "i", "gli", "le"],
        "reply": {
            "mode": "{name} ora è in {mode}.",
            "cost": "Il riscaldamento è costato {value} {period}.",
            "cost_period": {"today": "oggi", "month": "questo mese", "year": "quest'anno"},
            "status": "{name}: {temp}, obiettivo {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise è spento qui.",
            "no_room": "Non conosco una stanza HeatWise chiamata {room}.",
            "no_house": "HeatWise non è ancora configurato.",
        },
    },
    "es": {
        "modes": {
            "schedule": ["horario", "programa", "automático", "automatico"],
            "comfort": ["confort"],
            "eco": ["eco", "económico", "economico", "ahorro"],
            "away": ["ausente", "ausencia", "fuera de casa"],
            "boost": ["boost"],
        },
        "house": ["casa", "la casa", "calefacción", "calefaccion", "la calefacción", "la calefaccion", "heatwise"],
        "periods": {
            "today": ["hoy"],
            "year": ["este año", "este ano", "año", "ano"],
            "month": ["este mes", "mes"],
        },
        "set": [
            "(pon|poner|cambia|cambiar|establece) {target} (en|a) [modo] <mode>",
            "(pon|poner|cambia|cambiar|establece) <house> (en|a) [modo] <mode>",
            "modo <mode> (en|para) {target}",
        ],
        "cost": [
            "(cuánto|cuanto) (ha costado|costó|costo|cuesta) la (calefacción|calefaccion) [<period>]",
            "(cuál|cual) es el coste de la (calefacción|calefaccion) [<period>]",
            "coste de la (calefacción|calefaccion) [<period>]",
        ],
        "status": [
            "(cómo|como) va la (calefacción|calefaccion) [(en|del|de la) {room}]",
            "(qué|que) hace heatwise [(en|del|de la) {room}]",
            "estado de la (calefacción|calefaccion) [(en|del|de la) {room}]",
        ],
        "articles": ["el", "la", "los", "las"],
        "reply": {
            "mode": "{name} está ahora en {mode}.",
            "cost": "La calefacción ha costado {value} {period}.",
            "cost_period": {"today": "hoy", "month": "este mes", "year": "este año"},
            "status": "{name}: {temp}, objetivo {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise está apagado aquí.",
            "no_room": "No conozco ninguna habitación HeatWise llamada {room}.",
            "no_house": "HeatWise aún no está configurado.",
        },
    },
    "pl": {
        "modes": {
            "schedule": ["harmonogram", "harmonogramu", "program", "automatyczny"],
            "comfort": ["komfort", "komfortowy", "komfortu"],
            "eco": ["eko", "eco", "ekonomiczny"],
            "away": ["poza domem", "nieobecność", "nieobecnosc"],
            "boost": ["boost"],
        },
        "house": ["dom", "ogrzewanie", "heatwise"],
        "periods": {
            "today": ["dziś", "dzis", "dzisiaj"],
            "year": ["w tym roku", "rok"],
            "month": ["w tym miesiącu", "w tym miesiacu", "miesiąc", "miesiac"],
        },
        "set": [
            "(ustaw|przełącz|przelacz|włącz|wlacz) {target} (na|w) [tryb] <mode>",
            "(ustaw|przełącz|przelacz|włącz|wlacz) <house> (na|w) [tryb] <mode>",
            "tryb <mode> (w|dla) {target}",
        ],
        "cost": [
            "ile (kosztowało|kosztowalo|kosztuje) ogrzewanie [<period>]",
            "jaki jest koszt ogrzewania [<period>]",
            "koszt ogrzewania [<period>]",
        ],
        "status": [
            "jak (działa|dziala) ogrzewanie [(w|dla) {room}]",
            "co robi heatwise [(w|dla) {room}]",
            "stan ogrzewania [(w|dla) {room}]",
        ],
        "articles": [],
        "reply": {
            "mode": "{name}: teraz tryb {mode}.",
            "cost": "Ogrzewanie kosztowało {value} {period}.",
            "cost_period": {"today": "dziś", "month": "w tym miesiącu", "year": "w tym roku"},
            "status": "{name}: {temp}, cel {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise jest tu wyłączony.",
            "no_room": "Nie znam pokoju HeatWise o nazwie {room}.",
            "no_house": "HeatWise nie jest jeszcze skonfigurowany.",
        },
    },
    "nl": {
        "modes": {
            "schedule": ["schema", "programma", "automatisch"],
            "comfort": ["comfort"],
            "eco": ["eco", "zuinig", "spaarstand"],
            "away": ["afwezig", "weg"],
            "boost": ["boost"],
        },
        "house": ["huis", "het huis", "verwarming", "de verwarming", "heatwise"],
        "periods": {
            "today": ["vandaag"],
            "year": ["dit jaar", "jaar"],
            "month": ["deze maand", "maand"],
        },
        "set": [
            "(zet|schakel|stel) {target} (op|in|naar) [de] <mode> [stand|modus]",
            "(zet|schakel|stel) <house> (op|in|naar) [de] <mode> [stand|modus]",
            "<mode> (stand|modus) (in|voor) {target}",
        ],
        "cost": [
            "hoeveel heeft de verwarming [<period>] gekost",
            "wat heeft de verwarming [<period>] gekost",
            "wat kost de verwarming [<period>]",
            "verwarmingskosten [<period>]",
        ],
        "status": [
            "hoe gaat het met de verwarming [(in|op) {room}]",
            "wat doet heatwise [(in|op) {room}]",
            "status van de verwarming [(in|op|van) {room}]",
        ],
        "articles": ["de", "het"],
        "reply": {
            "mode": "{name} staat nu op {mode}.",
            "cost": "De verwarming heeft {period} {value} gekost.",
            "cost_period": {"today": "vandaag", "month": "deze maand", "year": "dit jaar"},
            "status": "{name}: {temp}, doel {target}. {why}",
            "status_off": "{name}: {temp}, HeatWise staat hier uit.",
            "no_room": "Ik ken geen HeatWise-kamer met de naam {room}.",
            "no_house": "HeatWise is nog niet ingesteld.",
        },
    },
}

# The mode names said back, as the panel shows them.
MODE_NAMES: dict[str, dict[str, str]] = {
    "en": {"schedule": "Schedule", "comfort": "Comfort", "eco": "Eco", "away": "Away", "boost": "Boost"},
    "ro": {"schedule": "Program", "comfort": "Confort", "eco": "Eco", "away": "Plecat", "boost": "Boost"},
    "de": {"schedule": "Zeitplan", "comfort": "Komfort", "eco": "Eco", "away": "Abwesend", "boost": "Boost"},
    "fr": {"schedule": "Planning", "comfort": "Confort", "eco": "Éco", "away": "Absence", "boost": "Boost"},
    "hu": {"schedule": "Ütemezés", "comfort": "Komfort", "eco": "Eco", "away": "Távol", "boost": "Boost"},
    "it": {"schedule": "Programma", "comfort": "Comfort", "eco": "Eco", "away": "Assenza", "boost": "Boost"},
    "es": {"schedule": "Horario", "comfort": "Confort", "eco": "Eco", "away": "Ausente", "boost": "Boost"},
    "pl": {"schedule": "Harmonogram", "comfort": "Komfort", "eco": "Eko", "away": "Poza domem", "boost": "Boost"},
    "nl": {"schedule": "Schema", "comfort": "Comfort", "eco": "Eco", "away": "Afwezig", "boost": "Boost"},
}


def _alt(words: list[str]) -> str:
    return "(" + "|".join(sorted(set(words), key=len, reverse=True)) + ")"


def sentences(kind: str) -> list[str]:
    """Every language's sentence templates of one kind, with the words filled in."""
    out: list[str] = []
    for data in VOICE.values():
        modes = _alt([w for words in data["modes"].values() for w in words])
        house = _alt(data["house"])
        period = _alt([w for words in data["periods"].values() for w in words])
        for template in data[kind]:
            out.append(template.replace("<mode>", modes).replace("<house>", house).replace("<period>", period))
    return out


def _norm(text: str) -> str:
    """Lower case, no accents, no punctuation, single spaces."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def _has(text: str, word: str) -> bool:
    return re.search(rf"(?<!\w){re.escape(_norm(word))}(?!\w)", _norm(text)) is not None


def lang_of(language: str | None, fallback: str = "en") -> str:
    lang = (language or "").split("-")[0].split("_")[0].lower()
    if lang in VOICE:
        return lang
    return fallback if fallback in VOICE else "en"


def find_mode(text: str, lang: str) -> str | None:
    """The mode said in the text: the longest word wins, the language spoken first."""
    for code in [lang] + [c for c in VOICE if c != lang]:
        found = [
            (len(word), mode)
            for mode, words in VOICE[code]["modes"].items()
            for word in words
            if _has(text, word)
        ]
        if found:
            return max(found)[1]
    return None


def find_period(text: str, lang: str) -> str:
    """today, month or year; this month when nothing is said."""
    for code in [lang] + [c for c in VOICE if c != lang]:
        for period, words in VOICE[code]["periods"].items():
            if any(_has(text, w) for w in words):
                return period
    return "month"


def _strip_articles(text: str, lang: str) -> str:
    words = _norm(text).split()
    articles = {_norm(a) for a in VOICE[lang]["articles"]}
    while words and words[0] in articles:
        words.pop(0)
    return " ".join(words)


def is_house(text: str | None, lang: str) -> bool:
    if not text:
        return True
    said = _strip_articles(text, lang)
    return any(said == _strip_articles(w, lang) for code in VOICE for w in VOICE[code]["house"])


def _controllers(hass: HomeAssistant) -> list:
    return [
        entry.runtime_data
        for entry in hass.config_entries.async_loaded_entries(DOMAIN)
        if getattr(entry, "runtime_data", None) is not None
    ]


def find_zone(hass: HomeAssistant, name: str | None, lang: str) -> tuple[Any, str] | None:
    """(controller, zone id) of a room or house by name; the first house when no name."""
    controllers = _controllers(hass)
    if not controllers:
        return None
    if is_house(name, lang):
        return controllers[0], HOUSE_ZONE_ID
    said = _strip_articles(name or "", lang)
    candidates: list[tuple[int, Any, str]] = []
    for controller in controllers:
        options = [(HOUSE_ZONE_ID, controller.name)] + [
            (zid, controller.zone_name(zid)) for zid in [z["zone_id"] for z in controller.zones]
        ]
        for zid, zname in options:
            own = _strip_articles(zname, lang)
            if not own:
                continue
            if own == said:
                candidates.append((3, controller, zid))
            elif re.search(rf"(?<!\w){re.escape(own)}(?!\w)", said) or re.search(rf"(?<!\w){re.escape(said)}(?!\w)", own):
                candidates.append((2, controller, zid))
            elif min(len(own), len(said)) >= 4 and (said.startswith(own) or own.startswith(said)):
                # "dormitorul" for "Dormitor", "bedrooms" for "Bedroom"
                candidates.append((1, controller, zid))
    if not candidates:
        return None
    best = max(c[0] for c in candidates)
    _, controller, zid = next(c for c in candidates if c[0] == best)
    return controller, zid


def _temp(hass: HomeAssistant, value: float | None, lang: str) -> str:
    if value is None:
        return "–"
    unit = ha_unit(hass)
    return f"{_num(from_celsius(value, unit), lang)} {unit_symbol(unit)}"


# ------------------------------------------------------------------ answers
def answer_set_mode(hass: HomeAssistant, lang: str, mode: str | None, target: str | None) -> str:
    reply = VOICE[lang]["reply"]
    found = find_zone(hass, target, lang)
    if found is None:
        return reply["no_house"] if not _controllers(hass) else reply["no_room"].format(room=target)
    controller, zid = found
    if mode not in engine.PRESETS:
        mode = engine.PRESET_SCHEDULE
    controller.set_preset(zid, mode)
    return reply["mode"].format(name=controller.zone_name(zid), mode=MODE_NAMES[lang][mode])


def answer_cost(hass: HomeAssistant, lang: str, period: str) -> str:
    reply = VOICE[lang]["reply"]
    controllers = _controllers(hass)
    if not controllers:
        return reply["no_house"]
    total = sum(c.heating_cost(period) for c in controllers)
    currency = hass.config.currency or ""
    value = f"{_num(total, lang, 2)} {currency}".strip()
    return reply["cost"].format(value=value, period=reply["cost_period"][period])


def answer_status(hass: HomeAssistant, lang: str, room: str | None) -> str:
    reply = VOICE[lang]["reply"]
    found = find_zone(hass, room, lang)
    if found is None:
        return reply["no_house"] if not _controllers(hass) else reply["no_room"].format(room=room)
    controller, zid = found
    name = controller.zone_name(zid)
    temp = _temp(hass, controller.room_temperature(zid), lang)
    if not controller.enabled.get(zid, True):
        return reply["status_off"].format(name=name, temp=temp)
    plan = controller.plan
    target = None
    if plan is not None:
        if zid == HOUSE_ZONE_ID:
            state = controller.zone_states.get(HOUSE_ZONE_ID)
            target = state.override_temp if state is not None and state.override_temp is not None else plan.boiler_target
        elif (zp := plan.zones.get(zid)) is not None:
            target = zp.target
    why = _why(controller, zid, lang)
    return reply["status"].format(name=name, temp=temp, target=_temp(hass, target, lang), why=why).strip()


def _why(controller: Any, zid: str, lang: str) -> str:
    """The reason, in the language spoken (the panel keeps the HeatWise language)."""
    plan = controller.plan
    if plan is None:
        return ""
    if zid == HOUSE_ZONE_ID:
        parts = [engine.explain(plan.house_reason, lang)]
        if controller.has_ac:
            parts.append(engine.explain(plan.source_reason, lang))
        if not controller.control_enabled:
            parts.append(engine.explain("observing", lang))
        return " · ".join(parts)
    zp = plan.zones.get(zid)
    return engine.explain(zp.reason, lang) if zp else ""


# --------------------------------------------- Home Assistant's own assistant
def _slot_text(result: Any, name: str) -> str | None:
    entity = getattr(result, "entities", {}).get(name)
    if entity is None:
        return None
    text = entity.text if isinstance(getattr(entity, "text", None), str) else entity.value
    return str(text).strip() or None


def _register_triggers(hass: HomeAssistant) -> list:
    try:
        from homeassistant.components.conversation.agent_manager import get_agent_manager
    except ImportError:  # pragma: no cover - Home Assistant without Assist
        return []
    try:  # up to 2026.11: the sentences and the callback in one TriggerDetails
        from homeassistant.components.conversation.trigger import TriggerDetails
    except ImportError:  # 2026.12 and newer: register_trigger(sentences, callback)
        TriggerDetails = None

    def language(user_input: Any) -> str:
        controllers = _controllers(hass)
        return lang_of(user_input.language, controllers[0].language if controllers else "en")

    async def on_set(user_input: Any, result: Any) -> str:
        lang = language(user_input)
        target = _slot_text(result, "target")
        text = user_input.text
        if target:
            text = re.sub(re.escape(target), " ", text, flags=re.I)
        return answer_set_mode(hass, lang, find_mode(text, lang), target)

    async def on_cost(user_input: Any, result: Any) -> str:
        lang = language(user_input)
        return answer_cost(hass, lang, find_period(user_input.text, lang))

    async def on_status(user_input: Any, result: Any) -> str:
        lang = language(user_input)
        return answer_status(hass, lang, _slot_text(result, "room"))

    manager = get_agent_manager(hass)

    def register(kind: str, handler: Any):
        if TriggerDetails is None:
            return manager.register_trigger(sentences(kind), handler)
        return manager.register_trigger(TriggerDetails(sentences(kind), handler))

    return [register("set", on_set), register("cost", on_cost), register("status", on_status)]


# ------------------------------------------- intents for AI conversation agents
class _Handler(intent.IntentHandler):
    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    def _lang(self, intent_obj: intent.Intent) -> str:
        controllers = _controllers(self.hass)
        return lang_of(intent_obj.language, controllers[0].language if controllers else "en")

    def _speak(self, intent_obj: intent.Intent, text: str) -> intent.IntentResponse:
        response = intent_obj.create_response()
        response.async_set_speech(text)
        return response


class SetModeHandler(_Handler):
    intent_type = INTENT_SET_MODE
    description = (
        "Sets the HeatWise heating mode (schedule, comfort, eco, away or boost) "
        "of the whole house or of one HeatWise room. Leave room empty for the house."
    )

    @property
    def slot_schema(self) -> dict:
        return {vol.Required("mode"): vol.In(engine.PRESETS), vol.Optional("room"): str}

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        slots = self.async_validate_slots(intent_obj.slots)
        room = slots.get("room", {}).get("value")
        lang = self._lang(intent_obj)
        return self._speak(intent_obj, answer_set_mode(self.hass, lang, slots["mode"]["value"], room))


class CostHandler(_Handler):
    intent_type = INTENT_COST
    description = "Tells how much heating (gas and air conditioners) has cost today, this month or this year, from HeatWise."

    @property
    def slot_schema(self) -> dict:
        return {vol.Optional("period"): vol.In(PERIODS)}

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        slots = self.async_validate_slots(intent_obj.slots)
        period = slots.get("period", {}).get("value", "month")
        return self._speak(intent_obj, answer_cost(self.hass, self._lang(intent_obj), period))


class StatusHandler(_Handler):
    intent_type = INTENT_STATUS
    description = (
        "Tells the temperature, the HeatWise target and what HeatWise is doing and why, "
        "for the whole house or one HeatWise room. Leave room empty for the house."
    )

    @property
    def slot_schema(self) -> dict:
        return {vol.Optional("room"): str}

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        slots = self.async_validate_slots(intent_obj.slots)
        room = slots.get("room", {}).get("value")
        return self._speak(intent_obj, answer_status(self.hass, self._lang(intent_obj), room))


@callback
def async_setup_voice(hass: HomeAssistant) -> None:
    """Register the sentences and intents once, for every HeatWise house."""
    if _DATA in hass.data:
        return
    for handler in (SetModeHandler(hass), CostHandler(hass), StatusHandler(hass)):
        intent.async_register(hass, handler)
    try:
        unsubs = _register_triggers(hass)
    except Exception:  # noqa: BLE001 - voice must never stop the heating
        _LOGGER.exception("HeatWise voice sentences could not be registered")
        unsubs = []
    hass.data[_DATA] = unsubs


@callback
def async_remove_voice(hass: HomeAssistant) -> None:
    unsubs = hass.data.pop(_DATA, None)
    if unsubs is None:
        return
    for unsub in unsubs:
        unsub()
    for intent_type in (INTENT_SET_MODE, INTENT_COST, INTENT_STATUS):
        intent.async_remove(hass, intent_type)
