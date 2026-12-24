<?php

it('добавляет расчёт к существующим записям', function () {
    $_GET = SAVED_QUERY;
    $record = ['date_from' => '2024-06-01', 'date_to' => '2024-06-30', 'diff' => 29];

    $actual = addSaved($record['date_from'], $record['date_to']);

    expect($actual)->toBe([...SAVED_RECORDS, $record]);
});

it('отклоняет пустую дату без потери записей', function () {
    $_GET = SAVED_QUERY;

    $actual = addSaved('2024-01-01', '');

    expect($actual)->toBe(SAVED_RECORDS);
});

it('позволяет повторно сохранить расчёт', function () {
    $_GET = SAVED_QUERY;

    $actual = addSaved('2024-01-01', '2024-01-31');

    expect($actual)->toBe([...SAVED_RECORDS, SAVED_RECORDS[0]]);
});

it('заменяет сегодняшние даты на today при сохранении', function () {
    $today = date('Y-m-d');

    $actual = addSaved($today, $today);

    expect($actual)->toBe([
        ['date_from' => 'today', 'date_to' => 'today', 'diff' => 0],
    ]);
});
