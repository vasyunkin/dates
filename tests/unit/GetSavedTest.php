<?php

it('возвращает пустой список без записей', function () {
    expect(getSaved())->toBe([]);
});

it('сохраняет порядок записей', function () {
    $_GET = SAVED_QUERY;

    expect(getSaved())->toBe(SAVED_RECORDS);
});

it('принимает одиночное значение saved', function () {
    $_GET['saved'] = '2024-01-01,2024-01-31';

    expect(getSaved())->toBe([SAVED_RECORDS[0]]);
});

it('пропускает повреждённую запись между корректными', function ($invalid) {
    $_GET = SAVED_QUERY;
    array_splice($_GET['saved'], 1, 0, [$invalid]);

    expect(getSaved())->toBe(SAVED_RECORDS);
})->with([
    'пустая строка' => [''],
    'одна дата' => ['2024-01-01'],
    'несуществующая дата' => ['2023-02-29,2024-01-31'],
    'вложенный массив' => [['2024-01-01,2024-01-31']],
]);

it('убирает пробелы вокруг дат', function () {
    $_GET['saved'] = [' 2024-01-01 , 2024-01-31 '];

    expect(getSaved())->toBe([SAVED_RECORDS[0]]);
});

it('сохраняет повторяющиеся записи', function () {
    $_GET['saved'] = array_fill(0, 2, '2024-01-01,2024-01-31');

    expect(getSaved())->toBe([SAVED_RECORDS[0], SAVED_RECORDS[0]]);
});

it('пересчитывает разницу между today и прошедшей датой', function () {
    $before = new DateTimeImmutable('today');
    $target = $before->modify('-7 days');
    $dateTo = $target->format('Y-m-d');
    $_GET['saved'] = ["today,$dateTo"];

    $actual = getSaved();

    $after = new DateTimeImmutable('today');
    expect($actual)->toHaveCount(1)
        ->and($actual[0]['date_from'])->toBe('today')
        ->and($actual[0]['date_to'])->toBe($dateTo)
        ->and($actual[0]['diff'])->toBeIn([7, $target->diff($after)->days]);
});
