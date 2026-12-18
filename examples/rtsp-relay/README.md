# ESP32-CAM to VLC over RTSP

The ESP32-CAM captures JPEG frames and serves them as an HTTP MJPEG stream
over a mobile hotspot. FFmpeg on the Windows laptop reads that stream,
encodes it as H.264, and publishes it to MediaMTX. VLC plays the RTSP
stream from MediaMTX on the same laptop.

![Animated signal flow from the ESP32-CAM to VLC](../../media/esp32-rtsp-demo.gif)

## Run the demo

You need the CameraWebServer firmware running on the ESP32-CAM and FFmpeg,
MediaMTX, and VLC on the laptop. Connect the camera and laptop to the same
mobile hotspot. Get the camera's current IP address from the Arduino
Serial Monitor at 115200 baud.

### 1. Start MediaMTX

From the repository root in PowerShell, run the command below. Adjust the
executable path to match where you extracted MediaMTX.

```powershell
& 'D:\vaidy\mediamtx.exe' '.\examples\rtsp-relay\mediamtx.yml'
```

### 2. Publish the camera feed

In a second PowerShell window, enter the camera IP when prompted.

```powershell
$cameraIp = Read-Host 'ESP32-CAM IP address'
ffmpeg -hide_banner -rw_timeout 15000000 -use_wallclock_as_timestamps 1 -i "http://${cameraIp}:81/stream" `
  -an -vf "scale=in_range=pc:out_range=tv,format=yuv420p" `
  -c:v libx264 -preset ultrafast -tune zerolatency -g 15 -fps_mode vfr `
  -f rtsp -rtsp_transport tcp "rtsp://127.0.0.1:8554/esp32cam"
```

### 3. Open the stream in VLC

Once FFmpeg starts publishing and its frame count is rising, press
**Ctrl+N** in VLC and open `rtsp://127.0.0.1:8554/esp32cam`.

FFmpeg uses the camera's hotspot IP to receive MJPEG. VLC uses
`127.0.0.1` because MediaMTX runs on the same laptop and listens only
on its loopback interface.

## Test observations

VLC displayed the live 320 × 240 camera feed. During the recorded run,
FFmpeg published 421 frames over 2 minutes 33 seconds, averaging about
2.7 output frames per second. Earlier attempts had intermittent timeouts
on the camera input.

[Download the VLC playback recording (MP4)](https://github.com/Vaidhy2k2/esp32-cam-network-streaming/releases/tag/rtsp-demo)
