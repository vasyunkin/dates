<?php
declare(strict_types=1);

/**
 * Строгий разбор даты в формате YYYY-MM-DD. Поддерживает "today".
 */
function parseDate(string $value): ?DateTime
{
    if (strtolower($value) === 'today') {
        return new DateTime();
    }

    $date = DateTime::createFromFormat('Y-m-d', $value);
    if (!$date) {
        return null;
    }

    $errors = DateTime::getLastErrors();
    if ($errors && ($errors['error_count'] > 0 || $errors['warning_count'] > 0)) {
        return null;
    }

    return $date;
}

/**
 * Рассчитать разницу между двумя датами.
 */
function calculateDiff(string $dateFrom, string $dateTo): int
{
    $from = parseDate($dateFrom);
    $to   = parseDate($dateTo);

    if (!$from || !$to) {
        return 0;
    }

    return $from->diff($to)->days;
}

/**
 * Получить сохранённые расчеты из GET-параметра.
 * Формат: ?saved[]=2024-01-01,2024-12-31&saved[]=2024-06-01,2024-06-30
 */
function getSaved(): array
{
    $raw = $_GET['saved'] ?? [];
    if (!is_array($raw)) {
        $raw = [$raw];
    }

    $saved = [];
    foreach ($raw as $item) {
        if (!is_string($item) || $item === '') {
            continue;
        }
        $parts = explode(',', $item);
        if (count($parts) !== 2) {
            continue;
        }

        $dateFrom = parseDate(trim($parts[0]));
        $dateTo   = parseDate(trim($parts[1]));

        if ($dateFrom && $dateTo) {
            $diff = $dateFrom->diff($dateTo)->days;
            $saved[] = [
                'date_from' => trim($parts[0]),
                'date_to'   => trim($parts[1]),
                'diff'      => $diff,
            ];
        }
    }

    return $saved;
}

/**
 * Добавить запись в сохранённые.
 */
function addSaved(string $dateFrom, string $dateTo): array
{
    $from = parseDate($dateFrom);
    $to   = parseDate($dateTo);

    if (!$from || !$to) {
        return getSaved();
    }

    $today = date('Y-m-d');
    if ($dateFrom === $today) {
        $dateFrom = 'today';
    }
    if ($dateTo === $today) {
        $dateTo = 'today';
    }

    $saved = getSaved();
    $saved[] = [
        'date_from' => $dateFrom,
        'date_to'   => $dateTo,
        'diff'      => calculateDiff($dateFrom, $dateTo),
    ];
    return $saved;
}

/**
 * Построить URL с GET-параметром saved.
 */
function buildUrl(array $saved): string
{
    $url = $_SERVER['PHP_SELF'];
    $params = [];
    foreach ($saved as $item) {
        $params[] = 'saved[]=' . urlencode($item['date_from'] . ',' . $item['date_to']);
    }
    return $url . '?' . implode('&', $params);
}

/**
 * Перенаправить на URL с обновлённым saved.
 */
function redirectWithSaved(array $saved): never
{
    header('Location: ' . buildUrl($saved));
    exit;
}

/**
 * Удалить расчет по индексу — перенаправление.
 */
function deleteSaved(int $index): never
{
    $saved = getSaved();
    if (!isset($saved[$index])) {
        $url = buildUrl($saved);
        header('Location: ' . $url);
        exit;
    }

    unset($saved[$index]);
    $saved = array_values($saved);

    $url = buildUrl($saved);
    header('Location: ' . $url);
    exit;
}
?>
