<?php
require_once __DIR__ . '/../config/cors.php';
header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "POST") {
    http_response_code(405);
    exit(json_encode(["success" => false, "message" => "Method not allowed."]));
}

$data = json_decode(file_get_contents("php://input"), true);

$type = $data["detection_type"] ?? "";
$source = trim($data["source_name"] ?? "");
$processingTime = $data["processing_time_ms"] ?? null;
$counts = $data["counts"] ?? [];

$allowedTypes = ["image", "video", "live"];
$allowedClasses = ["bus", "car", "motor"];

if (!in_array($type, $allowedTypes, true)) {
    http_response_code(422);
    exit(json_encode(["success" => false, "message" => "Invalid detection type."]));
}

foreach ($allowedClasses as $class) {
    $value = $counts[$class] ?? null;

    if (!is_int($value) || $value < 0) {
        http_response_code(422);
        exit(json_encode(["success" => false, "message" => "Invalid vehicle counts."]));
    }
}

if ($processingTime !== null &&
    (!is_int($processingTime) || $processingTime < 0)) {
    http_response_code(422);
    exit(json_encode(["success" => false, "message" => "Invalid processing time."]));
}

$total = array_sum($counts);

try {
    $db = (new Database())->connect();
    $db->beginTransaction();

    $code = "VS-" . strtoupper(bin2hex(random_bytes(6)));

    $stmt = $db->prepare(
        "INSERT INTO detection_sessions
         (session_code, detection_type, source_name, total_vehicles, processing_time_ms)
         VALUES (:code, :type, :source, :total, :time)"
    );

    $stmt->execute([
        ":code" => $code,
        ":type" => $type,
        ":source" => $source ?: null,
        ":total" => $total,
        ":time" => $processingTime
    ]);

    $sessionId = $db->lastInsertId();

    $detail = $db->prepare(
        "INSERT INTO detection_results
         (session_id, vehicle_type, vehicle_count)
         VALUES (:session, :type, :count)"
    );

    foreach ($allowedClasses as $class) {
        $detail->execute([
            ":session" => $sessionId,
            ":type" => $class,
            ":count" => $counts[$class]
        ]);
    }

    $db->commit();

    http_response_code(201);
    echo json_encode([
        "success" => true,
        "message" => "Detection history saved successfully.",
        "id" => $sessionId,
        "session_code" => $code
    ]);

} catch (Throwable $e) {
    if (isset($db) && $db->inTransaction()) {
        $db->rollBack();
    }

    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to save detection history."
    ]);
}
