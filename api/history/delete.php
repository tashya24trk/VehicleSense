<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "DELETE") {
    http_response_code(405);
    exit(json_encode(["success" => false, "message" => "Method not allowed."]));
}

$data = json_decode(file_get_contents("php://input"), true);
$id = filter_var($data["id"] ?? null, FILTER_VALIDATE_INT);

if (!$id) {
    http_response_code(422);
    exit(json_encode(["success" => false, "message" => "Valid history ID is required."]));
}

try {
    $db = (new Database())->connect();

    $stmt = $db->prepare(
        "DELETE FROM detection_sessions WHERE id = :id"
    );

    $stmt->execute([":id" => $id]);

    if ($stmt->rowCount() === 0) {
        http_response_code(404);
        exit(json_encode(["success" => false, "message" => "History not found."]));
    }

    echo json_encode([
        "success" => true,
        "message" => "Detection history deleted successfully."
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to delete detection history."
    ]);
}
