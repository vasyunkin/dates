<?php

it('считает календарные дни', function (string $from, string $to, int $expected) {
    $actual = calculateDiff($from, $to);

    expect($actual)->toBe($expected);
})->with([
    ['2024-01-01', '2024-01-31', 30],
    ['2024-01-31', '2024-01-01', 30],
    ['2024-01-31', '2024-02-01', 1],
    ['2024-02-28', '2024-03-01', 2],
    ['2023-02-28', '2023-03-01', 1],
    ['2024-12-31', '2025-01-01', 1],
    ['2024-01-01', '2025-01-01', 366],
]);

it('учитывает смену времени в Нью-Йорке', function (string $from, string $to) {
    date_default_timezone_set('America/New_York');

    $actual = calculateDiff($from, $to);

    expect($actual)->toBe(2);
})->with([
    ['2024-03-09', '2024-03-11'],
    ['2024-11-02', '2024-11-04'],
]);

it('считает разницу с текущей датой', function (int $offset) {
    $today = new DateTimeImmutable('today');
    $target = $today->modify("$offset days");

    $actual = calculateDiff($today->format('Y-m-d'), $target->format('Y-m-d'));

    expect($actual)->toBe(abs($offset));
})->with(['сегодня' => 0, 'завтра' => 1, 'вчера' => -1]);

it('возвращает ноль для двух значений today', function () {
    // Arrange
    $expected = 0;

    // Act
    $actual = calculateDiff('today', 'today');

    // Assert
    expect($actual)->toBe($expected);
});
