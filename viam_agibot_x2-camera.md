# Model viam:agibot:x2-camera

A Viam `camera` for one of the X2 Ultra's head cameras, from its AimDK ROS 2 topics.

Use `head` for the RGB-D camera as one component with both streams, and `stereo` for the stereo pair as one
component with both images; the other values give one stream each.

| `camera`       | Topics (under `/aima/hal/sensor/`) | Output |
|----------------|------------------------------------|--------|
| `head`         | `rgbd_head_front/rgb_image/compressed` and `depth_image`; falls back to `/x2/depthcam/color/compressed` and `/x2/depthcam/depth_raw/png` | `get_images` returns `color` (JPEG) and `depth` (Viam depth, mm) |
| `rgbd_color`   | `rgbd_head_front/rgb_image[/compressed]`, `rgb_camera_info` | JPEG, 1280×720, 30 Hz |
| `rgbd_depth`   | `rgbd_head_front/depth_image`, `depth_camera_info` | Viam depth (mm), 1280×720 |
| `stereo_left`  | `stereo_head_front_left/rgb_image[/compressed]`, `camera_info` | JPEG, 10 Hz |
| `stereo_right` | `stereo_head_front_right/...` | JPEG, 10 Hz |
| `stereo`       | both stereo cameras | `get_images` returns `stereo_left` and `stereo_right` (JPEG) from the same trigger |
| `rear`         | `rgb_head_rear/...` | JPEG, 10 Hz (mounted rotated 90° on the X2 Ultra -N) |

Color cameras use the robot's compressed stream by default, so frames pass through without re-encoding.
The RGB-D depth and color streams are not hardware aligned or synchronized. `get_properties` reports
intrinsics and distortion from `camera_info`.

With `stereo`, `get_images` returns a left and a right image only when their stamps are within 5 ms, which
means one trigger fired both (the cameras' stamps differ by about 0.1 ms, and frames are 100 ms apart). It
waits up to `timeout_ms` for such a pair and fails if none arrives. Two separate `stereo_left` and
`stereo_right` components cannot promise that: asked at the same moment they often return different frames.
`filter_source_names` with one name returns that side's newest image without waiting for the other.
`captured_at` is the left image's stamp, and `get_properties` reports the left camera's intrinsics. The
images are raw fisheye; the robot does not rectify them.

`get_properties` leaves out a distortion model viam-server has no name for, because viam-server fails the
whole call on one. That covers the stereo and rear cameras' `equidistant` fisheye model. The `info`
command returns the full `camera_info`, including the stereo rectification (`r`, `p`).

With `head`, each stream uses the first of its topics with a message newer than a second, so the camera
keeps working when the robot's Orbbec driver is silent and the `x2-depthcam` service publishes instead
(its depth is a 16-bit PNG in mm). `filter_source_names` picks `color` or `depth`.

AgiBot recommends against subscribing to raw image streams from another computer; keep `compressed`
on unless viam-server runs on the robot's development unit.

## Configuration

```json
{
  "camera": "rgbd_color"
}
```

| Name           | Type   | Inclusion | Description |
|----------------|--------|-----------|-------------|
| `camera`       | string | Optional  | Which camera (default `rgbd_color`). |
| `compressed`   | bool   | Optional  | Use the compressed stream for color cameras (default `true`). |
| `jpeg_quality` | int    | Optional  | JPEG quality when encoding raw frames (default `85`). |
| `timeout_ms`   | float  | Optional  | How long to wait for a frame (default `2000`). |

## DoCommand

`{"command": "info"}` returns the camera's topics and its latest `camera_info`. With `stereo` both are keyed by
`stereo_left` and `stereo_right`.
