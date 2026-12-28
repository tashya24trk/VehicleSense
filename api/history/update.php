<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "PUT") {
    http_response_code(405);
    exit(json_encode(["success" => false, "message" => "Method not allowed."]));
}

$data = json_decode(file_get_contents("php://input"), true);

$id = filter_var($data["id"] ?? null, FILTER_VALIDATE_INT);
$type = $data["detection_type"] ?? "";
$source = trim($data["source_name"] ?? "");
$processingTime = $data["processing_time_ms"] ?? null;

if (!$id || !in_array($type, ["image", "video", "live"], true)) {
    http_response_code(422);
    exit(json_encode(["success" => false, "message" => "Invalid history data."]));
}

if ($processingTime !== null &&
    (!is_int($processingTime) || $processingTime < 0)) {
    http_response_code(422);
    exit(json_encode(["success" => false, "message" => "Invalid processing time."]));
}

try {
    $db = (new Database())->connect();

    $stmt = $db->prepare(
        "UPDATE detection_sessions
         SET detection_type = :type,
             source_name = :source,
             processing_time_ms = :time
         WHERE id = :id"
    );

    $stmt->execute([
        ":type" => $type,
        ":source" => $source ?: null,
        ":time" => $processingTime,
        ":id" => $id
    ]);

    $check = $db->prepare(
        "SELECT id FROM detection_sessions WHERE id = :id"
    );
    $check->execute([":id" => $id]);

    if (!$check->fetch()) {
        http_response_code(404);
        exit(json_encode(["success" => false, "message" => "History not found."]));
    }

    echo json_encode([
        "success" => true,
        "message" => "Detection history updated successfully."
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to update detection history."
    ]);
}
