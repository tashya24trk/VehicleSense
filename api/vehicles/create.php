<?php
require_once __DIR__ . '/../config/cors.php';

header("Content-Type: application/json");

require_once __DIR__ . "/../config/database.php";

if ($_SERVER["REQUEST_METHOD"] !== "POST") {
    http_response_code(405);
    echo json_encode([
        "success" => false,
        "message" => "Method not allowed."
    ]);
    exit;
}

$data = json_decode(file_get_contents("php://input"), true);

$vehicleType = $data["vehicle_type"] ?? "";
$vehicleName = trim($data["vehicle_name"] ?? "");
$description = trim($data["description"] ?? "");

$allowedTypes = ["bus", "car", "motor"];

if (!in_array($vehicleType, $allowedTypes, true) || $vehicleName === "") {
    http_response_code(422);
    echo json_encode([
        "success" => false,
        "message" => "Vehicle type and name are required."
    ]);
    exit;
}

try {
    $database = new Database();
    $db = $database->connect();

    $sql = "INSERT INTO vehicles
            (vehicle_type, vehicle_name, description)
            VALUES (:type, :name, :description)";

    $stmt = $db->prepare($sql);

    $stmt->execute([
        ":type" => $vehicleType,
        ":name" => $vehicleName,
        ":description" => $description
    ]);

    http_response_code(201);

    echo json_encode([
        "success" => true,
        "message" => "Vehicle created successfully.",
        "id" => $db->lastInsertId()
    ]);

} catch (Throwable $e) {
    http_response_code(500);

    echo json_encode([
        "success" => false,
        "message" => "Failed to create vehicle."
    ]);
}
