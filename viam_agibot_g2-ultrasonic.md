# Model viam:agibot:g2-ultrasonic

Viam `sensor` for the ultrasonic radars around the G2's chassis, from the GDK's
`UltrasonicRadar.get_latest_ultrasonic_radar`. G2-Genie has eight, ids 0 to 7.

The GDK does not say where each id sits on the chassis. To find out, put a hand in front of one
sensor at a time and watch which `distance_m_<id>` drops.

## Readings

| Reading          | Meaning |
|------------------|---------|
| `distance_m_<id>` | Distance to the nearest object, in meters. `null` when the sensor has no echo (the GDK reports 65535 mm) or reports a fault. |
| `fault_<id>`     | The sensor's fault state; 0 is normal |
| `min_distance_m` | The nearest of the `distance_m_<id>` readings, or `null` when none has an echo |
| `timestamp_ns`   | When the chassis took the readings, on the chassis clock |

## Configuration

```json
{
  "ids": [0, 1]
}
```

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `ids`     | list of int | No | Report only these sensors. All of them by default. |
