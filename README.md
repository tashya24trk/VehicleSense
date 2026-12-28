# VehicleSense v2 (YOLOv8)

Photo, video and live-camera detection of bus / car / motor with tracking, virtual-line counting, charts, CSV export and annotated video download.

## Run
1. `pip install -r requirements.txt`
2. Put your fine-tuned weights next to `app.py` as `vehiclesense_yolov8.pt` (or set `YOLO_MODEL=path/to/best.pt`). Without that file the app falls back to COCO `yolov8n.pt` (filtered to bus/car/motorcycle) and the header badge says so.
3. `python app.py` then open http://localhost:5000

## GPU / CPU
The device is chosen automatically (CUDA if available, otherwise CPU). Force it with `DEVICE=cpu` or `DEVICE=cuda:0`.
For NVIDIA GPUs install a CUDA build of PyTorch first (see pytorch.org), then `pip install -r requirements.txt`.
CPU defaults to a smaller input size (480) for speed; change with `IMGSZ=640`. On CPU, use frame skip 2-5 for videos.

## Fine-tuning (class order must be bus, car, motor)
```python
from ultralytics import YOLO
YOLO("yolov8n.pt").train(data="data.yaml", epochs=80, imgsz=640)  # weights: runs/detect/train/weights/best.pt
```
Rename `best.pt` to `vehiclesense_yolov8.pt`. If your classes are named differently, edit `ALIAS` in `app.py`.

## Optional MobileNetV2 comparison
Install `tensorflow` and place `vehiclesense_best.keras` next to `app.py` (or set `MODEL_PATH`). Otherwise the compare option is hidden.

## Notes
- Live camera needs `localhost` or HTTPS. One live session at a time per server.
- Line crossing: draw a line on the preview; "In/Out" depends on which side the vehicle comes from.
- Large videos are processed on the server in a background job; annotated output is in the system temp folder.
