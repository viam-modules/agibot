"""Sensor model for the G2 chassis's ultrasonic radars, from ``agibot_gdk.UltrasonicRadar``.

The GDK returns ``{"timestamp_ns", "ultrasonic_radar_datas": [{"id", "distance_mm", "fault_state"}]}``.
G2-Genie has eight, ids 0 to 7. A sensor with no echo reads 65535 mm.
"""

from typing import Any, ClassVar, Dict, List, Mapping, Optional, Sequence

from typing_extensions import Self
from viam.components.sensor import Sensor
from viam.proto.app.robot import ComponentConfig
from viam.proto.common import ResourceName
from viam.resource.base import ResourceBase
from viam.resource.easy_resource import EasyResource
from viam.utils import SensorReading, struct_to_dict

from . import gdk

NO_ECHO_MM = 65535


def _ids(attrs: Mapping[str, Any]) -> Optional[List[int]]:
    raw = attrs.get("ids")
    if raw is None:
        return None
    if (
        not isinstance(raw, (list, tuple))
        or not raw
        or any(isinstance(i, bool) or not isinstance(i, (int, float)) or i < 0 or i != int(i) for i in raw)
    ):
        raise ValueError(f"ids must be a non-empty list of sensor ids (0, 1, ...), got {raw!r}")
    return [int(i) for i in raw]


def readings(data: Any, ids: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """``distance_m_<id>`` (None with no echo or a fault), ``fault_<id>``, the nearest distance and the timestamp."""
    out: Dict[str, Any] = {}
    nearest = None
    for d in gdk.get(data, "ultrasonic_radar_datas") or []:
        i = int(gdk.get(d, "id"))
        if ids is not None and i not in ids:
            continue
        mm = int(gdk.get(d, "distance_mm", NO_ECHO_MM))
        fault = int(gdk.get(d, "fault_state", 0))
        m = None if fault or mm >= NO_ECHO_MM else mm / 1000.0
        out[f"distance_m_{i}"] = m
        out[f"fault_{i}"] = fault
        if m is not None and (nearest is None or m < nearest):
            nearest = m
    out["min_distance_m"] = nearest
    out["timestamp_ns"] = int(gdk.get(data, "timestamp_ns", 0))
    return out


class G2Ultrasonic(Sensor, EasyResource):
    MODEL: ClassVar[Any] = "viam:agibot:g2-ultrasonic"

    def __init__(self, name: str):
        super().__init__(name)
        self.ids: Optional[List[int]] = None

    @classmethod
    def new(cls, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]) -> Self:
        s = cls(config.name)
        s.reconfigure(config, dependencies)
        return s

    @classmethod
    def validate_config(cls, config: ComponentConfig):
        _ids(struct_to_dict(config.attributes))
        return [], []

    def reconfigure(self, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]):
        self.ids = _ids(struct_to_dict(config.attributes))

    async def get_readings(
        self, *, extra: Optional[Mapping[str, Any]] = None, timeout: Optional[float] = None, **kwargs
    ) -> Mapping[str, SensorReading]:
        return readings(await gdk.call("UltrasonicRadar", "get_latest_ultrasonic_radar"), self.ids)
