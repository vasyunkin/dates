<?php
declare(strict_types=1);

require __DIR__ . '/storage.php';

/**
 * Расчет разницы между двумя датами.
 * GET /api.php?action=calc&date_from=...&date_to=...
 */
function routeCalc(): void
{
    $dateFromRaw = $_GET['date_from'] ?? '';
    $dateToRaw   = $_GET['date_to'] ?? '';

    if (!is_string($dateFromRaw) || !is_string($dateToRaw)) {
        apiFail('Некорректные параметры запроса');
    }

    $dateFrom = parseDate($dateFromRaw);
    $dateTo   = parseDate($dateToRaw);

    if (!$dateFrom) {
        apiFail('Неверный формат date_from. Ожидается: YYYY-MM-DD');
    }

    if (!$dateTo) {
        apiFail('Неверный формат date_to. Ожидается: YYYY-MM-DD');
    }

    $diff = calculateDiff($dateFromRaw, $dateToRaw);

    echo json_encode([
        'date_from' => $dateFromRaw,
        'date_to'   => $dateToRaw,
        'diff'      => $diff,
    ], JSON_UNESCAPED_UNICODE);
}

/**
 * Получить список сохраненных расчетов.
 * GET /api.php?action=list&saved[]=...&saved[]=...
 */
function routeList(): void
{
    echo json_encode(getSaved(), JSON_UNESCAPED_UNICODE);
}

/**
 * Сохранить новый расчет.
 * POST /api.php?action=save&date_from=...&date_to=...&saved[]=...
 */
function routeSave(): void
{
    $dateFromRaw = $_POST['date_from'] ?? '';
    $dateToRaw   = $_POST['date_to'] ?? '';

    if (!is_string($dateFromRaw) || !is_string($dateToRaw)) {
        apiFail('Некорректные параметры');
    }

    $dateFrom = parseDate($dateFromRaw);
    $dateTo   = parseDate($dateToRaw);

    if (!$dateFrom || !$dateTo) {
        apiFail('Неверный формат даты');
    }

    $diff = calculateDiff($dateFromRaw, $dateToRaw);
    $saved = addSaved($dateFromRaw, $dateToRaw);

    http_response_code(201);
    echo json_encode([
        'date_from' => $dateFromRaw,
        'date_to'   => $dateToRaw,
        'diff'      => $diff,
        'saved'     => $saved,
    ], JSON_UNESCAPED_UNICODE);
}

/**
 * Удалить расчет по индексу.
 * POST /api.php?action=delete&index=...&saved[]=...
 */
function routeDelete(): void
{
    $index = $_POST['index'] ?? null;
    if (!is_int($index) && !is_string($index)) {
        apiFail('Не указан индекс');
    }

    $index = (int)$index;
    $saved = getSaved();

    if (!isset($saved[$index])) {
        apiFail('Запись не найдена');
    }

    unset($saved[$index]);
    $saved = array_values($saved);

    echo json_encode([
        'status' => 'deleted',
        'index'  => $index,
        'saved'  => $saved,
    ], JSON_UNESCAPED_UNICODE);
}

/**
 * Отправить ошибку в формате JSON.
 */
function apiFail(string $message): never
{
    http_response_code(400);
    echo json_encode(['error' => $message], JSON_UNESCAPED_UNICODE);
    exit;
}

/**
 * Маршрутизация — dispatch.
 */
function dispatch(string $action): void
{
    $routes = [
        'calc'   => 'routeCalc',
        'list'   => 'routeList',
        'save'   => 'routeSave',
        'delete' => 'routeDelete',
    ];

    if (!isset($routes[$action])) {
        apiFail('Неизвестное действие: ' . $action);
    }

    $routes[$action]();
}
?>
