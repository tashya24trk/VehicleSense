<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");
require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "PUT") {
    http_response_code(405);
    echo json_encode([
        "success" => false,
        "message" => "Method not allowed."
    ]);
    exit;
}

$data = json_decode(file_get_contents("php://input"), true);

$id = filter_var($data["id"] ?? null, FILTER_VALIDATE_INT);
$type = $data["vehicle_type"] ?? "";
$name = trim($data["vehicle_name"] ?? "");
$description = trim($data["description"] ?? "");

$allowedTypes = ["bus", "car", "motor"];

if (!$id || !in_array($type, $allowedTypes, true) || $name === "") {
    http_response_code(422);
    echo json_encode([
        "success" => false,
        "message" => "Invalid vehicle data."
    ]);
    exit;
}

try {
    $database = new Database();
    $db = $database->connect();

    $stmt = $db->prepare(
        "UPDATE vehicles
         SET vehicle_type = :type,
             vehicle_name = :name,
             description = :description
         WHERE id = :id"
    );

    $stmt->execute([
        ":type" => $type,
        ":name" => $name,
        ":description" => $description,
        ":id" => $id
    ]);

    if ($stmt->rowCount() === 0) {
        $check = $db->prepare(
            "SELECT id FROM vehicles WHERE id = :id"
        );
        $check->execute([":id" => $id]);

        if (!$check->fetch()) {
            http_response_code(404);
            echo json_encode([
                "success" => false,
                "message" => "Vehicle not found."
            ]);
            exit;
        }
    }

    echo json_encode([
        "success" => true,
        "message" => "Vehicle updated successfully."
    ]);

} catch (Throwable $e) {
    http_response_code(500);
    echo json_encode([
        "success" => false,
        "message" => "Failed to update vehicle."
    ]);
}
