<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "DELETE") {
    http_response_code(405);
    echo json_encode([
        "success" => false,
        "message" => "Method not allowed."
    ]);
    exit;
}

$data = json_decode(file_get_contents("php://input"), true);
$id = filter_var($data["id"] ?? null, FILTER_VALIDATE_INT);

if (!$id) {
    http_response_code(422);
    echo json_encode([
        "success" => false,
        "message" => "Valid vehicle ID is required."
    ]);
    exit;
}

try {
    $database = new Database();
    $db = $database->connect();

    $stmt = $db->prepare(
        "DELETE FROM vehicles WHERE id = :id"
    );

    $stmt->execute([":id" => $id]);

    if ($stmt->rowCount() === 0) {
        http_response_code(404);
        echo json_encode([
            "success" => false,
            "message" => "Vehicle not found."
        ]);
        exit;
    }

    echo json_encode([
        "success" => true,
        "message" => "Vehicle deleted successfully."
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to delete vehicle."
    ]);
}
