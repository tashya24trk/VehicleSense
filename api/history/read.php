<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

try {
    $db = (new Database())->connect();

    $id = filter_input(INPUT_GET, "id", FILTER_VALIDATE_INT);

    $sql = "
        SELECT
            s.id,
            s.session_code,
            s.detection_type,
            s.source_name,
            s.total_vehicles,
            s.processing_time_ms,
            s.created_at,
            r.vehicle_type,
            r.vehicle_count
        FROM detection_sessions s
        LEFT JOIN detection_results r
            ON s.id = r.session_id
    ";

    if ($id !== null && $id !== false) {
        $sql .= " WHERE s.id = :id";
    }

    $sql .= " ORDER BY s.created_at DESC, r.id ASC";

    $stmt = $db->prepare($sql);

    if ($id !== null && $id !== false) {
        $stmt->execute([":id" => $id]);
    } else {
        $stmt->execute();
    }

    $rows = $stmt->fetchAll();
    $sessions = [];

    foreach ($rows as $row) {
        $sid = $row["id"];

        if (!isset($sessions[$sid])) {
            $sessions[$sid] = [
                "id" => $sid,
                "session_code" => $row["session_code"],
                "detection_type" => $row["detection_type"],
                "source_name" => $row["source_name"],
                "total_vehicles" => $row["total_vehicles"],
                "processing_time_ms" => $row["processing_time_ms"],
                "created_at" => $row["created_at"],
                "counts" => []
            ];
        }

        if ($row["vehicle_type"] !== null) {
            $sessions[$sid]["counts"][$row["vehicle_type"]] =
                (int) $row["vehicle_count"];
        }
    }

    echo json_encode([
        "success" => true,
        "data" => array_values($sessions)
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to retrieve detection history."
    ]);
}
