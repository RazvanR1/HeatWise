"""Voice: HeatWise sentences for Assist and intents for AI agents."""

from datetime import timedelta

import pytest
from hassil.intents import Intents, WildcardSlotList
from hassil.recognize import recognize_all
from homeassistant.components import conversation
from homeassistant.core import Context, HomeAssistant
from homeassistant.helpers import intent
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from custom_components.heatwise import engine, voice
from custom_components.heatwise.const import DOMAIN, HOUSE_ZONE_ID

BOILER = "climate.boiler"
TRV = "climate.bedroom_trv"

# (sentence, kind, mode or period, target or room) per language
SAMPLES = {
    "en": [
        ("Set the house to eco", "set", "eco", "the house"),
        ("switch the bedroom to comfort mode", "set", "comfort", "the bedroom"),
        ("Set heating to away", "set", "away", "heating"),
        ("boost mode in the bedroom", "set", "boost", "the bedroom"),
        ("How much did the heating cost this month?", "cost", "month", None),
        ("what was the heating cost today", "cost", "today", None),
        ("How is the heating in the bedroom", "status", None, "the bedroom"),
        ("what is heatwise doing", "status", None, None),
    ],
    "ro": [
        ("Pune casa pe eco", "set", "eco", "casa"),
        ("Treci dormitorul pe confort", "set", "comfort", "dormitorul"),
        ("Pune încălzirea pe plecat", "set", "away", "încălzirea"),
        ("Cât a costat încălzirea luna asta?", "cost", "month", None),
        ("cat a costat incalzirea azi", "cost", "today", None),
        ("Cum merge încălzirea în dormitor", "status", None, "dormitor"),
        ("ce face heatwise", "status", None, None),
    ],
    "de": [
        ("Stell das Haus auf Eco", "set", "eco", "das Haus"),
        ("Schalte die Heizung auf Abwesend", "set", "away", "die Heizung"),
        ("Wie viel hat die Heizung diesen Monat gekostet", "cost", "month", None),
        ("Wie läuft die Heizung im Schlafzimmer", "status", None, "Schlafzimmer"),
    ],
    "fr": [
        ("Mets la maison en éco", "set", "eco", "la maison"),
        ("Combien a coûté le chauffage ce mois-ci", "cost", "month", None),
        ("Comment va le chauffage dans la chambre", "status", None, "la chambre"),
    ],
    "hu": [
        ("Állítsd a házat eco", "set", "eco", "a házat"),
        ("Mennyibe került a fűtés ebben a hónapban", "cost", "month", None),
        ("Mit csinál a heatwise", "status", None, None),
    ],
    "it": [
        ("Metti la casa in eco", "set", "eco", "la casa"),
        ("Quanto è costato il riscaldamento questo mese", "cost", "month", None),
        ("Come va il riscaldamento nella camera", "status", None, "camera"),
    ],
    "es": [
        ("Pon la casa en eco", "set", "eco", "la casa"),
        ("Cuánto ha costado la calefacción este mes", "cost", "month", None),
        ("Cómo va la calefacción en el dormitorio", "status", None, "el dormitorio"),
    ],
    "pl": [
        ("Ustaw dom na eko", "set", "eco", "dom"),
        ("Ile kosztowało ogrzewanie w tym miesiącu", "cost", "month", None),
        ("Jak działa ogrzewanie w sypialni", "status", None, "sypialni"),
    ],
    "nl": [
        ("Zet het huis op eco", "set", "eco", "het huis"),
        ("Hoeveel heeft de verwarming deze maand gekost", "cost", "month", None),
        ("Hoe gaat het met de verwarming in de slaapkamer", "status", None, "de slaapkamer"),
    ],
}


def _intents() -> Intents:
    """The sentences compiled the way Home Assistant compiles sentence triggers."""
    data = {
        "language": "en",
        "intents": {kind: {"data": [{"sentences": voice.sentences(kind)}]} for kind in ("set", "cost", "status")},
    }
    intents = Intents.from_dict(data)
    for name in ("target", "room"):
        intents.slot_lists[name] = WildcardSlotList(name)
    return intents


INTENTS = _intents()


def test_every_language_has_everything() -> None:
    en = voice.VOICE["en"]
    for lang, data in voice.VOICE.items():
        assert data.keys() == en.keys(), lang
        assert data["modes"].keys() == en["modes"].keys(), lang
        assert data["periods"].keys() == en["periods"].keys(), lang
        assert data["reply"].keys() == en["reply"].keys(), lang
        assert data["reply"]["cost_period"].keys() == en["reply"]["cost_period"].keys(), lang
        assert voice.MODE_NAMES[lang].keys() == voice.MODE_NAMES["en"].keys(), lang
    from custom_components.heatwise.const import LANG_AUTO, LANGUAGES

    assert set(voice.VOICE) == set(LANGUAGES) - {LANG_AUTO}


@pytest.mark.parametrize(
    ("lang", "text", "kind", "what", "slot"),
    [(lang, *sample) for lang, samples in SAMPLES.items() for sample in samples],
)
def test_sentences_match(lang: str, text: str, kind: str, what: str | None, slot: str | None) -> None:
    results = list(recognize_all(text, INTENTS))
    assert results, text
    kinds = {r.intent.name for r in results}
    assert kinds == {kind}, (text, kinds)
    result = results[0]
    if kind == "set":
        target = voice._slot_text(result, "target")
        rest = text if not target else text.lower().replace(target.lower(), " ")
        assert voice.find_mode(rest, lang) == what
        if target is None:
            assert slot is None or voice.is_house(slot, lang)
        else:
            assert voice._strip_articles(target, lang) == voice._strip_articles(slot, lang)
    elif kind == "cost":
        assert voice.find_period(text, lang) == what
    else:
        room = voice._slot_text(result, "room")
        assert (voice._strip_articles(room, lang) if room else None) == (voice._strip_articles(slot, lang) if slot else None)


@pytest.mark.parametrize(
    "text",
    [
        "set the living room to 21 degrees",
        "turn on the kitchen light",
        "what is the temperature in the bedroom",
        "how warm is it in the living room",
        "pune 21 de grade în dormitor",
        "stell das Wohnzimmer auf 21 Grad",
    ],
)
def test_leaves_home_assistant_sentences_alone(text: str) -> None:
    assert not list(recognize_all(text, INTENTS))


def test_house_words_and_modes() -> None:
    assert voice.is_house("the house", "en")
    assert voice.is_house("casa", "ro")
    assert voice.is_house("die Heizung", "de")
    assert not voice.is_house("bedroom", "en")
    assert voice.find_mode("pune casa pe confort", "ro") == "comfort"
    assert voice.find_mode("set the house to schedule", "en") == "schedule"
    assert voice.find_mode("ustaw dom na poza domem", "pl") == "away"
    assert voice.find_period("how much did the heating cost this year", "en") == "year"
    assert voice.find_period("heating cost", "en") == "month"
    assert voice.lang_of("ro-RO") == "ro"
    assert voice.lang_of("ja", "de") == "de"


async def _setup(hass: HomeAssistant) -> MockConfigEntry:
    hass.states.async_set(BOILER, "heat", {"temperature": 21, "current_temperature": 20.4, "min_temp": 5, "max_temp": 30, "hvac_modes": ["off", "heat"]})
    hass.states.async_set(TRV, "heat", {"temperature": 19, "current_temperature": 19.2, "min_temp": 5, "max_temp": 30, "hvac_modes": ["off", "heat"]})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home",
        data={"name": "Home"},
        options={
            "boiler_entity": BOILER, "comfort_temp": 21, "eco_temp": 18, "away_temp": 16, "frost_temp": 7, "language": "en",
            "zones": [{"zone_id": "b1", "zone_name": "Bedroom", "trvs": [TRV]}],
        },
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=10))
    await hass.async_block_till_done()
    return entry


async def _say(hass: HomeAssistant, text: str, language: str = "en") -> str:
    result = await conversation.async_converse(hass, text, None, Context(), language=language)
    return result.response.speech["plain"]["speech"]


async def test_assist_sentences(hass: HomeAssistant) -> None:
    assert await async_setup_component(hass, "homeassistant", {})
    assert await async_setup_component(hass, "conversation", {})
    entry = await _setup(hass)
    controller = entry.runtime_data
    hass.config.currency = "RON"

    assert await _say(hass, "Set the house to eco") == "Home is now on Eco."
    assert controller.preset_of(HOUSE_ZONE_ID) == "eco"
    assert await _say(hass, "switch the bedroom to comfort mode") == "Bedroom is now on Comfort."
    assert controller.preset_of("b1") == "comfort"
    assert await _say(hass, "Treci bucătăria pe plecat", "ro") == "Nu știu o cameră HeatWise numită bucătăria."
    assert await _say(hass, "set the bedrooms to eco") == "Bedroom is now on Eco."
    assert await _say(hass, "Pune casa pe program", "ro") == "Home e acum pe Program."
    assert controller.preset_of(HOUSE_ZONE_ID) == "schedule"

    controller.period_values.setdefault("month", {})["gas_cost"] = 0.0
    assert await _say(hass, "How much did the heating cost this month?") == "Heating has cost 0.00 RON this month."
    assert await _say(hass, "Cât a costat încălzirea azi?", "ro") == "Încălzirea a costat 0,00 RON azi."

    status = await _say(hass, "how is the heating in the bedroom")
    assert status.startswith("Bedroom: 19.2 °C, target ")
    # HeatWise is set to English, the reason follows the language spoken
    zone_reason = controller.plan.zones["b1"].reason
    status = await _say(hass, "cum merge încălzirea în bedroom", "ro")
    assert status.endswith(engine.explain(zone_reason, "ro"))

    await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert voice._DATA not in hass.data
    assert voice.INTENT_SET_MODE not in {h.intent_type for h in intent.async_get(hass)}


async def test_intents_for_ai_agents(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    hass.config.currency = "EUR"
    response = await intent.async_handle(
        hass, "test", voice.INTENT_SET_MODE, {"mode": {"value": "away"}, "room": {"value": "bedroom"}}, language="en"
    )
    assert response.speech["plain"]["speech"] == "Bedroom is now on Away."
    assert entry.runtime_data.preset_of("b1") == "away"
    response = await intent.async_handle(hass, "test", voice.INTENT_COST, {"period": {"value": "year"}}, language="de")
    assert response.speech["plain"]["speech"] == "Die Heizung hat dieses Jahr 0,00 EUR gekostet."
    response = await intent.async_handle(hass, "test", voice.INTENT_STATUS, {}, language="en")
    assert response.speech["plain"]["speech"].startswith("Home: ")
    with pytest.raises(intent.InvalidSlotInfo):
        await intent.async_handle(hass, "test", voice.INTENT_SET_MODE, {"mode": {"value": "party"}}, language="en")


async def test_newer_trigger_api(hass: HomeAssistant, monkeypatch) -> None:
    """Home Assistant 2026.12 takes the sentences and the callback as two arguments."""
    import sys

    from homeassistant.components.conversation import trigger as trigger_module

    calls = []

    class Manager:
        def register_trigger(self, sentences, trigger_callback):
            calls.append((sentences, trigger_callback))
            return lambda: None

    monkeypatch.delattr(trigger_module, "TriggerDetails", raising=False)
    agent_manager = sys.modules["homeassistant.components.conversation.agent_manager"]
    monkeypatch.setattr(agent_manager, "get_agent_manager", lambda _hass: Manager())
    unsubs = voice._register_triggers(hass)
    assert len(unsubs) == 3
    assert [c[0] for c in calls] == [voice.sentences(k) for k in ("set", "cost", "status")]
