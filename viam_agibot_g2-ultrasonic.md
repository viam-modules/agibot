# Models viam:agibot:g2-ultrasonic and viam:agibot:g2-ultrasonic-camera

One of the ultrasonic radars around the G2's chassis, from the GDK's
`UltrasonicRadar.get_latest_ultrasonic_radar`. G2-Genie has eight, ids 0 to 7. Like the
`viam:ultrasonic` module, configure one component per radar:

- `viam:agibot:g2-ultrasonic` is a `sensor` that reports the radar's distance.
- `viam:agibot:g2-ultrasonic-camera` is a `camera` whose point cloud holds one point, the distance
  out along the camera frame's +z. Give it a frame on the base, pointing where the radar points, and
  obstacle avoidance (for example `viam-labs:avoidance-base`, or the nav stack) can use it as a range
  sensor. With no echo the cloud is empty.

The GDK does not say where each id sits on the chassis. To find out, put a hand in front of one
radar at a time and watch which one's distance drops.

## Configuration

Both models take the same attribute:

| Attribute | Type | Required | Description |
|-----------|------|----------|-------------|
| `id`      | int  | Yes      | The radar's id in the GDK, 0 to 7 on G2-Genie |

A camera for a radar on the front of the chassis, facing forward. The base frame has +y forward and
+x right; the frame's orientation vector (`ov_degrees` x, y, z) is the direction the radar faces:

```json
{
  "name": "ultrasonic-front",
  "api": "rdk:component:camera",
  "model": "viam:agibot:g2-ultrasonic-camera",
  "attributes": { "id": 0 },
  "frame": {
    "parent": "base",
    "translation": { "x": 0, "y": 330, "z": 150 },
    "orientation": { "type": "ov_degrees", "value": { "x": 0, "y": 1, "z": 0, "th": 0 } }
  }
}
```

## Readings (sensor)

| Reading    | Meaning |
|------------|---------|
| `distance` | Distance to the nearest object, in meters. `null` when the radar has no echo (the GDK reports 65535 mm) or reports a fault. |
| `fault`    | The radar's fault state; 0 is normal |

## Point cloud (camera)

`GetPointCloud` returns a PCD with the point `(0, 0, distance)` in meters, or no points when the radar
has no echo or reports a fault. The camera has no images.
