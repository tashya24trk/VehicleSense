# VehicleSense v2 — YOLOv8 Vehicle Detection & Tracking

VehicleSense is a vehicle detection and tracking application powered by **YOLOv8** and **ByteTrack**. It supports image, video, and live-camera detection for three vehicle classes: bus, car, and motor.

## Features

- Image detection
- Video detection and tracking
- Live-camera detection
- Vehicle tracking using ByteTrack
- Virtual-line crossing and vehicle counting
- Dashboard analytics and charts
- Vehicle database management (CRUD)
- Detection history management (CRUD)
- MySQL database integration
- CSV export
- Annotated video download
- Optional MobileNetV2 model comparison

## Tech Stack

| Component | Technology |
|---|---|
| Object Detection | YOLOv8 |
| Object Tracking | ByteTrack |
| Backend | Python, Flask |
| Database API | PHP |
| Database | MySQL |
| Local Environment | Laragon |
| Frontend | HTML, CSS, JavaScript |
| Optional Model | MobileNetV2 |

## Project Structure

```text
VehicleSense/
├── api/
│   ├── config/
│   │   ├── cors.php
│   │   └── database.php
│   ├── history/
│   ├── vehicles/
│   └── test_connection.php
├── database/
│   └── vehiclesense.sql
├── static/
│   ├── index.html
│   └── ...
├── app.py
├── requirements.txt
├── vehiclesense_yolov8.pt
├── yolov8n.pt
└── README.md
```

## Requirements

Before running VehicleSense, install:

- Python 3.10 or compatible version supported by the installed dependencies
- Laragon
- MySQL
- PHP
- Git

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/tashya24trk/VehicleSense.git
cd VehicleSense
```

### 2. Set Up Laragon

1. Install and open Laragon.
2. Start Apache and MySQL.
3. Make sure both services are running.

### 3. Set Up the Database

1. Open HeidiSQL or phpMyAdmin.
2. Create a database named `vehiclesense`, or import the supplied SQL file directly.
3. Import:

```text
database/vehiclesense.sql
```

The database contains these tables:

- `vehicles`
- `detection_sessions`
- `detection_results`

The SQL file includes the table structures, relationships, and sample detection records.

### 4. Configure the Database Connection

Open:

```text
api/config/database.php
```

Adjust the database connection settings to match your local Laragon installation.

Example local configuration:

```php
$host = "127.0.0.1";
$dbname = "vehiclesense";
$username = "root";
$password = "";
```

Use the credentials configured on your own computer.

### 5. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure YOLOv8 Model

Place the fine-tuned model in the project root:

```text
vehiclesense_yolov8.pt
```

Alternatively, set the `YOLO_MODEL` environment variable to your model path.

Without the fine-tuned model, the application falls back to `yolov8n.pt` with COCO filtering for bus, car, and motorcycle.

### 7. Run the Application

Start the Flask application:

```bash
python app.py
```

Open the application:

[http://localhost:5000](http://localhost:5000)

Keep Laragon's Apache and MySQL services running while using the application, since the PHP API and database require them.

## GPU / CPU Configuration

The application automatically selects CUDA when available; otherwise, it uses CPU.

You can manually configure the device:

```powershell
$env:DEVICE="cpu"
```

Or:

```powershell
$env:DEVICE="cuda:0"
```

For NVIDIA GPUs, install a compatible CUDA-enabled PyTorch build before installing the remaining dependencies.

CPU defaults to a smaller input size (480) for better performance. You can change it:

```powershell
$env:IMGSZ="640"
```

For CPU-based video processing, use frame skipping between 2 and 5.

## Fine-tuning YOLOv8

The expected class order is:

1. bus
2. car
3. motor

Example training script:

```python
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

model.train(
    data="data.yaml",
    epochs=80,
    imgsz=640
)
```

After training, the best weights are usually located at:

```text
runs/detect/train/weights/best.pt
```

Rename the file to:

```text
vehiclesense_yolov8.pt
```

If your dataset uses different class names, adjust the `ALIAS` mapping in `app.py`.

## Optional MobileNetV2 Comparison

The application supports an optional MobileNetV2 comparison.

To enable it:

1. Install TensorFlow.
2. Place `vehiclesense_best.keras` next to `app.py`, or configure `MODEL_PATH`.

Without the model, the comparison option remains hidden.

## Notes

- Live-camera access requires localhost or HTTPS.
- Only one live detection session is supported per server.
- Draw a virtual line on the preview to enable line-crossing counting.
- In/Out direction depends on which side of the line a vehicle crosses from.
- Large videos are processed through background jobs.
- Annotated video output is stored temporarily on the server.

## Collaboration

Contributions and improvements are welcome.

For collaborative development, create a separate branch before making changes and submit a Pull Request to the `main` branch.

## License

This project is currently available as a public GitHub repository.