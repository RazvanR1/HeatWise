"""HeatWise binary sensors."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.util import slugify
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import HeatWiseConfigEntry
from typing import Any

from .const import (
    CONF_HOUSE_HUMIDITY,
    CONF_MOULD,
    CONF_PERSONS,
    CONF_ZONE_HUMIDITY,
    CONF_ZONE_ID,
    HOUSE_ZONE_ID,
    WATCH_PREFIX,
)
from .entity import HeatWiseEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: HeatWiseConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    controller = entry.runtime_data
    entities: list[BinarySensorEntity] = []
    if controller.has_power:
        entities.append(BurnerRunningSensor(controller))
    if controller.config.get(CONF_PERSONS):
        entities.append(AnyoneHomeSensor(controller))
    if controller.config.get(CONF_MOULD, True):
        if controller.config.get(CONF_HOUSE_HUMIDITY):
            entities.append(MouldRiskSensor(controller, HOUSE_ZONE_ID))
        entities += [
            MouldRiskSensor(controller, zone[CONF_ZONE_ID])
            for zone in controller.zones
            if zone.get(CONF_ZONE_HUMIDITY)
        ]
        entities += [
            WatchedRoomMouldSensor(controller, eid, name) for eid, name, _temp in controller.watched_rooms()
        ]
    async_add_entities(entities)


class BurnerRunningSensor(HeatWiseEntity, BinarySensorEntity):
    """On while the boiler burns gas (power above the threshold)."""

    _attr_translation_key = "burner_running"
    _attr_device_class = BinarySensorDeviceClass.HEAT

    def __init__(self, controller) -> None:
        super().__init__(controller, HOUSE_ZONE_ID, "burner_running")

    @property
    def is_on(self) -> bool:
        return self.controller.burner_running


class AnyoneHomeSensor(HeatWiseEntity, BinarySensorEntity):
    """Presence as HeatWise sees it (after the away delay)."""

    _attr_translation_key = "anyone_home"
    _attr_device_class = BinarySensorDeviceClass.PRESENCE

    def __init__(self, controller) -> None:
        super().__init__(controller, HOUSE_ZONE_ID, "anyone_home")

    @property
    def is_on(self) -> bool | None:
        return self.controller.anyone_home


class MouldRiskSensor(HeatWiseEntity, BinarySensorEntity):
    """On after hours of damp in a room: too humid, or cold and nearly as humid."""

    _attr_translation_key = "mould_risk"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:water-percent-alert"

    def __init__(self, controller, zone_id: str) -> None:
        super().__init__(controller, zone_id, "mould_risk")
        self._key = zone_id

    @property
    def is_on(self) -> bool:
        return bool(self.controller.mould_risk.get(self._key))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        view = self.controller.humidity_view.get(self._key) or {}
        return {k: v for k, v in view.items() if k not in ("name", "risk")}


class WatchedRoomMouldSensor(MouldRiskSensor):
    """The same for a room HeatWise only watches (kitchen, bathroom…)."""

    _attr_translation_key = "mould_risk_room"

    def __init__(self, controller, humidity_sensor: str, name: str) -> None:
        HeatWiseEntity.__init__(self, controller, HOUSE_ZONE_ID, f"mould_risk_{slugify(humidity_sensor)}")
        self._key = WATCH_PREFIX + humidity_sensor
        self._attr_translation_placeholders = {"room": name}
