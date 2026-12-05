import argparse
import http.client
import csv
from datetime import datetime
from urllib.error import URLError
from urllib.request import urlopen
from time import monotonic, sleep

import cv2
import numpy as np


def read_frames(response):
    # Each MJPEG part starts with a boundary followed by headers.
    boundary = response.headers.get_param("boundary")
    if not boundary:
        raise ValueError("The response has no MJPEG boundary.")

    marker = b"--" + boundary.encode("ascii")
    while True:
        line = response.readline()
        if not line:
            raise EOFError("The camera closed the stream.")

        line = line.rstrip(b"\r\n")
        if line == marker + b"--":
            return
        if line != marker:
            continue

        headers = http.client.parse_headers(response)
        length = int(headers.get("Content-Length", "0"))
        if length <= 0:
            raise ValueError("The camera sent an invalid frame length.")

        jpeg = response.read(length)
        if len(jpeg) != length:
            raise EOFError("The stream ended partway through a JPEG frame.")
        yield jpeg


def main():
    parser = argparse.ArgumentParser(description="Display an ESP32-CAM MJPEG stream.")
    parser.add_argument("url", help="Camera stream URL, including port and /stream")
    parser.add_argument("--no-display", action="store_true")
    args = parser.parse_args()

    interruptions = 0
    window_open = False
    run_start = monotonic()
    csv_path = f"stream_{datetime.now():%Y%m%d_%H%M%S_%f}.csv"
    csv_file = open(csv_path, "x", newline="", encoding="utf-8")
    writer = csv.writer(csv_file)

    try:        
        writer.writerow([
            "elapsed_s", "event", "window_s", "frames", "jpeg_bytes",
            "received_fps", "avg_jpeg_kib", "jpeg_payload_mbps",
            "interruptions", "detail",
        ])
        csv_file.flush()
        print(f"Logging to {csv_path}", flush=True)


        
        while True:
            try:
                print(f"Connecting to {args.url}", flush=True)
                with urlopen(args.url, timeout=5) as response:
                    window_start = monotonic()
                    previous_frame_time = None
                    received_frames = 0
                    jpeg_bytes = 0
                    overlay = "Collecting metrics..."

                    for jpeg in read_frames(response):
                        now = monotonic()
                        if previous_frame_time is None:
                            print("Receiving JPEG frames.", flush=True)
                        else:
                            gap_ms = (now - previous_frame_time) * 1000
                            if gap_ms >= 500:
                                print(f"Long frame arrival gap: {gap_ms:.0f} ms")

                        previous_frame_time = now
                        received_frames += 1
                        jpeg_bytes += len(jpeg)
                        elapsed = now - window_start

                        if elapsed >= 2.0:
                            print(
                                f"Received FPS: {received_frames / elapsed:.1f} | "
                                f"Avg JPEG: {jpeg_bytes / received_frames / 1024:.2f} KiB | "
                                f"JPEG payload: {jpeg_bytes * 8 / elapsed / 1_000_000:.3f} Mbps",
                                flush=True,
                            )
                            writer.writerow([
                                f"{now - run_start:.3f}", "sample",
                                f"{elapsed:.3f}", received_frames, jpeg_bytes,
                                f"{received_frames / elapsed:.3f}",
                                f"{jpeg_bytes / received_frames / 1024:.3f}",
                                f"{jpeg_bytes * 8 / elapsed / 1_000_000:.6f}",
                                interruptions, "",
                            ])
                            csv_file.flush()
                            overlay = (
                                f"{received_frames / elapsed:.1f} FPS | "
                                f"{jpeg_bytes * 8 / elapsed / 1_000_000:.3f} Mbps JPEG | "
                                f"{jpeg_bytes / received_frames / 1024:.1f} KiB avg"
                            )
                            window_start = now
                            received_frames = 0
                            jpeg_bytes = 0

                        if args.no_display:
                            continue

                        frame = cv2.imdecode(
                            np.frombuffer(jpeg, dtype=np.uint8), cv2.IMREAD_COLOR
                        )
                        if frame is None:
                            print("Skipping an unreadable JPEG frame.")
                            continue

                        preview = cv2.resize(frame, None, fx=2, fy=2)
                        cv2.rectangle(preview, (0, 0), (preview.shape[1], 58), (20, 20, 20), -1)
                        cv2.putText(
                            preview, overlay, (10, 23),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA,
                        )
                        cv2.putText(
                            preview, f"Interruptions: {interruptions}", (10, 46),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA,
                        )
                        cv2.imshow("ESP32-CAM MJPEG", preview)
                        window_open = True
                        if cv2.waitKey(1) & 0xFF == ord("q"):
                            return

                    raise EOFError("The camera ended the stream.")

            except (OSError, http.client.HTTPException, EOFError) as error:
                interruptions += 1
                writer.writerow([
                    f"{monotonic() - run_start:.3f}", "interruption",
                    "", "", "", "", "", "", interruptions, str(error),
                ])
                csv_file.flush()
                print(
                    f"Interruption #{interruptions}: {error}. Retrying in 2 seconds.",
                    flush=True,
                )
                if window_open:
                    cv2.destroyAllWindows()
                    window_open = False
                sleep(2)

    except KeyboardInterrupt:
        print("\nStopped by user.")
    finally:
        csv_file.close()
        if window_open:
            cv2.destroyAllWindows()
if __name__ == "__main__":
    main()