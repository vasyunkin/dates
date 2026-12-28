<?php
declare(strict_types=1);

require __DIR__ . '/config.php';
require __DIR__ . '/routes.php';

header('Content-Type: application/json; charset=utf-8');

dispatch($_GET['action'] ?? 'calc');
?>
