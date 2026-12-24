<?php

it('разбирает корректные календарные даты', function (string $value) {
    expect(parseDate($value)?->format('Y-m-d'))->toBe($value);
})->with(['2000-02-29', '2024-01-01']);

it('отклоняет некорректный ввод', function (string $value) {
    expect(parseDate($value))->toBeNull();
})->with([
    '1900-02-29',
    '2023-02-29',
    '2024-04-31',
    '2024-00-01',
    '2024-13-01',
    '2024-01-00',
    '2024/01/05',
    '2024-01-05 15:30',
    ' 2024-01-05',
    'tomorrow',
    '',
]);

it('определяет сегодня в часовом поясе сервера', function (string $value) {
    $before = date('Y-m-d');

    $actual = parseDate($value)?->format('Y-m-d');

    expect($actual)->toBeIn([$before, date('Y-m-d')]);
})->with(['today', 'TODAY']);
