<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

try {
    $database = new Database();
    $db = $database->connect();

    $id = filter_input(INPUT_GET, "id", FILTER_VALIDATE_INT);

    if ($id !== null && $id !== false) {
        $stmt = $db->prepare(
            "SELECT * FROM vehicles WHERE id = :id"
        );
        $stmt->execute([":id" => $id]);
        $result = $stmt->fetch();

        if (!$result) {
            http_response_code(404);
            echo json_encode([
                "success" => false,
                "message" => "Vehicle not found."
            ]);
            exit;
        }

        echo json_encode([
            "success" => true,
            "data" => $result
        ]);
    } else {
        $stmt = $db->query(
            "SELECT * FROM vehicles ORDER BY created_at DESC"
        );

        echo json_encode([
            "success" => true,
            "data" => $stmt->fetchAll()
        ]);
    }

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to retrieve vehicles."
    ]);
}
