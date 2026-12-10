"""Static frontend resource registration for HA Bolletta."""
from __future__ import annotations

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_register_frontend(hass: HomeAssistant) -> None:
    """Serve both cards and their generated legacy configuration modules."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("frontend_registered"):
        return

    www = Path(__file__).parent / "www"
    assets = (
        ("bolletta-card.js", "/bolletta/bolletta-card.js"),
        ("bolletta-gas-card.js", "/bolletta/bolletta-gas-card.js"),
        ("legacy-electricity-config.js", "/bolletta/legacy-electricity-config.js"),
        ("legacy-gas-config.js", "/bolletta/legacy-gas-config.js"),
    )
    missing = [name for name, _ in assets if not (www / name).is_file()]
    if missing:
        raise FileNotFoundError(
            "HA Bolletta frontend build assets are missing: " + ", ".join(missing)
        )

    await hass.http.async_register_static_paths([
        StaticPathConfig(url, str(www / filename), cache_headers=False)
        for filename, url in assets
    ])
    domain_data["frontend_registered"] = True
