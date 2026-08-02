"""WiZ utils."""

from pywizlight import BulbType, wizlight
from pywizlight.bulb import PilotParser
from pywizlight.bulblibrary import BulbClass

from .const import DEFAULT_NAME


def zone_parser(device: wizlight, zone: int | None = None) -> PilotParser | None:
    """Return the PilotParser for a zone (1-based), or the primary parser.

    pywizlight >= 0.6.4 stores state as a per-head list for dual-head
    devices; index 0 is the primary head (zone 1) and index 1 is the
    secondary head (zone 2).
    """
    state = device.state
    index = zone - 1 if zone is not None else 0
    if isinstance(state, list):
        return state[index] if len(state) > index else None
    # pywizlight <= 0.6.3 single-parser fallback
    return state if index == 0 else None


def _short_mac(mac: str) -> str:
    """Get the short mac address from the full mac."""
    return mac.replace(":", "").upper()[-6:]


def name_from_bulb_type_and_mac(bulb_type: BulbType, mac: str) -> str:
    """Generate a name from bulb_type and mac."""
    if bulb_type.bulb_type == BulbClass.RGB:
        if bulb_type.white_channels == 2:
            description = "RGBWW Tunable"
        else:
            description = "RGBW Tunable"
    else:
        description = bulb_type.bulb_type.value
    return f"{DEFAULT_NAME} {description} {_short_mac(mac)}"
