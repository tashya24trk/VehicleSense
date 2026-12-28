
<?php

class Database
{
    private $host = "127.0.0.1";
    private $db_name = "vehiclesense";
    private $username = "root";
    private $password = "";

    public function connect()
    {
        $connection = null;

        try {
            $connection = new PDO(
                "mysql:host={$this->host};dbname={$this->db_name};charset=utf8mb4",
                $this->username,
                $this->password
            );

            $connection->setAttribute(
                PDO::ATTR_ERRMODE,
                PDO::ERRMODE_EXCEPTION
            );

            $connection->setAttribute(
                PDO::ATTR_DEFAULT_FETCH_MODE,
                PDO::FETCH_ASSOC
            );

        } catch (PDOException $e) {
            error_log("Database connection error: " . $e->getMessage());
            throw new RuntimeException("Database connection failed.");
        }

        return $connection;
    }
}
