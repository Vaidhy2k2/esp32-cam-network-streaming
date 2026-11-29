
# ESP32-CAM Network Streaming

A practical embedded camera project demonstrating live video streaming over Wi-Fi using HTTP MJPEG.

This project is part of my Engineering Notes series, exploring embedded camera systems, video pipelines, and network streaming.
![ESP32-CAM Network Streaming](media/project-overview.png)
## Project Overview

The ESP32-CAM captures JPEG frames and delivers them through an HTTP streaming server. The live video feed can be accessed using a web browser on devices connected to the same local network.

## Hardware and Software

- AI-Thinker ESP32-CAM
- USB programming module
- 2.4 GHz Wi-Fi network
- Arduino IDE
- Espressif ESP32 Arduino framework
- Laptop and smartphone

## System Architecture

    Camera Sensor
         |
    ESP32 Camera Driver
         |
    JPEG Frame Buffer (PSRAM)
         |
    HTTP MJPEG Server
         |
    Wi-Fi / TCP/IP
         |
    Laptop / Mobile Browser

## Technical Implementation

- Camera initialization and configuration
- JPEG frame capture
- PSRAM-based frame buffering
- Wi-Fi connectivity
- HTTP multipart MJPEG streaming
- Browser-based video playback

## Network Endpoints

| Service | Port | Endpoint |
|---------|------|----------|
| Camera Web Interface | 80 | / |
| Live Video Stream | 81 | /stream |

## Getting Started

1. Install the ESP32 board package in Arduino IDE.
2. Open firmware/CameraWebServer/CameraWebServer.ino.
3. Select AI Thinker ESP32-CAM.
4. Configure your Wi-Fi credentials.
5. Compile and upload the firmware.
6. Open Serial Monitor at 115200 baud.
7. Obtain the camera IP address.
8. Access the stream using:

       http://<ESP32_IP>:81/stream

## Testing and Validation

- Camera initialization: Successful
- PSRAM initialization: Successful
- Wi-Fi connectivity: Successful
- HTTP streaming server: Operational
- Laptop browser streaming: Verified
- Mobile browser streaming: Verified

## Hardware Setup and Live Demonstration

### ESP32-CAM Hardware

AI-Thinker ESP32-CAM connected to a USB programming
module for firmware development and power supply.

<img src="media/hardware-setup.jpg" width="350" alt="ESP32-CAM hardware setup">

### Live Streaming - Laptop and Mobile

The HTTP MJPEG stream was successfully accessed
from a laptop and smartphone connected to the
same local Wi-Fi network.

#### Laptop Browser

![Laptop Live Stream](media/laptop-stream.png)

#### Mobile Browser

<img src="media/mobile-stream.jpg" width="280" alt="Mobile browser live stream">

### Serial Monitor and Server Initialization

The serial logs confirm PSRAM initialization,
Wi-Fi connectivity and HTTP server startup.

- Web interface: Port 80
- Streaming server: Port 81
- Stream endpoint: /stream

![Serial Monitor Logs](media/serial-logs.png)


## Engineering Observations

During initial testing, intermittent Wi-Fi connectivity and high network latency affected streaming stability.

Moving the ESP32-CAM closer to the Wi-Fi router improved stream delivery.

This experiment highlighted the importance of network conditions alongside camera configuration and frame processing in embedded video streaming systems.

## Limitations

- Streaming performance depends on Wi-Fi link quality.
- MJPEG uses independently compressed JPEG frames.
- Frame rate depends on resolution, JPEG quality,
  processing time and available network bandwidth.
- Quantitative latency and frame-rate measurements
  have not yet been recorded.
- Intended for local network testing, not secure
  public internet deployment.

## Future Improvements

- Frame-rate and bandwidth measurements
- Streaming latency analysis
- Dynamic resolution and JPEG quality adjustment
- Comparison with RTSP/RTP-based streaming
- Exploration of adaptive streaming techniques

## Source and Attribution

This implementation is based on Espressif's official
Arduino ESP32 CameraWebServer example.

Upstream source:
https://github.com/espressif/arduino-esp32/tree/master/libraries/ESP32/examples/Camera/CameraWebServer

The project focuses on board configuration, hardware
validation, network streaming and troubleshooting.

Original source-code copyright and licensing notices
must be retained.

## Author

Vaidyanathan

Embedded Systems | Embedded Linux | Firmware Development
