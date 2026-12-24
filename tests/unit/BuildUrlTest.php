<?php

it('передаёт в URL все записи в исходном порядке', function () {
    $records = [
        ...SAVED_RECORDS,
        ['date_from' => 'today', 'date_to' => '2027-01-01', 'diff' => 10],
    ];

    $url = buildUrl($records);

    $params = explode('&', parse_url($url, PHP_URL_QUERY));
    expect(parse_url($url, PHP_URL_PATH))->toBe('/index.php')
        ->and(array_map('urldecode', $params))->toBe([
            'saved[]=2024-01-01,2024-01-31',
            'saved[]=2024-02-28,2024-03-01',
            'saved[]=today,2027-01-01',
        ]);
});

it('формирует URL без параметров для пустого списка', function () {
    $url = buildUrl([]);

    expect(parse_url($url, PHP_URL_PATH))->toBe('/index.php')
        ->and(parse_url($url, PHP_URL_QUERY) ?? '')->toBe('');
});
