"""Every language is complete: config flow, entities, reasons, messages, months and panel."""

import json
import re
from pathlib import Path

import pytest

from custom_components.heatwise import engine
from custom_components.heatwise.const import LANG_AUTO, LANGUAGES
from custom_components.heatwise.smart import MESSAGES, MONTHS, _num, month_name, notify_text

ROOT = Path(__file__).parent.parent / "custom_components" / "heatwise"
LANGS = [lang for lang in LANGUAGES if lang != LANG_AUTO]
PLACEHOLDER = re.compile(r"\{\w*\}")


def _flat(data, prefix=""):
    if isinstance(data, dict):
        out = {}
        for key, value in data.items():
            out.update(_flat(value, f"{prefix}.{key}" if prefix else key))
        return out
    return {prefix: data}


STRINGS = _flat(json.loads((ROOT / "strings.json").read_text()))


@pytest.mark.parametrize("lang", LANGS)
def test_translation_file_matches_strings(lang: str) -> None:
    data = _flat(json.loads((ROOT / "translations" / f"{lang}.json").read_text()))
    assert data.keys() == STRINGS.keys()
    for key, text in STRINGS.items():
        assert sorted(PLACEHOLDER.findall(data[key])) == sorted(PLACEHOLDER.findall(text)), key
    assert set(json.loads((ROOT / "translations" / f"{lang}.json").read_text())["selector"]["language"]["options"]) == set(LANGUAGES)


@pytest.mark.parametrize("lang", LANGS)
def test_reasons_messages_and_months(lang: str) -> None:
    assert engine.REASONS[lang].keys() == engine.REASONS["en"].keys()
    assert MESSAGES[lang].keys() == MESSAGES["en"].keys()
    for key, text in MESSAGES["en"].items():
        assert sorted(PLACEHOLDER.findall(MESSAGES[lang][key])) == sorted(PLACEHOLDER.findall(text)), key
    assert len(MONTHS[lang]) == 12


@pytest.mark.parametrize("lang", LANGS)
def test_panel_has_the_language(lang: str) -> None:
    js = (ROOT / "frontend" / "heatwise-panel.js").read_text()
    block = js[js.index("const STR = {"):js.index("const ICONS")]
    keys = {}
    for name, body in re.findall(r"^  (\w+): \{\n(.*?)^  \},", block, re.M | re.S):
        keys[name] = set(re.findall(r"^    (\w+):", body, re.M))
    assert keys[lang] == keys["en"]


@pytest.mark.parametrize("lang", LANGS)
def test_card_has_the_language(lang: str) -> None:
    js = (ROOT / "frontend" / "heatwise-card.js").read_text()
    block = js[js.index("const STR = {"):js.index("const PRESETS")]
    keys = {}
    for name, body in re.findall(r"^  (\w+): \{\n(.*?)^  \},", block, re.M | re.S):
        keys[name] = set(re.findall(r"(\w+):", body))
    assert keys[lang] == keys["en"]


def test_local_formats() -> None:
    assert month_name("2026-11", "hu") == "2026. november"
    assert month_name("2026-11", "es") == "noviembre de 2026"
    assert month_name("2026-11", "de") == "November 2026"
    assert _num(1234.5, "de") == "1.234,5"
    assert _num(1234.5, "fr") == "1 234,5"
    assert _num(1234.5, "en") == "1,234.5"
    assert notify_text("window", "de", zone="Küche") == "Fenster offen in Küche."
    assert engine.explain("away", "it") == "Nessuno in casa"
