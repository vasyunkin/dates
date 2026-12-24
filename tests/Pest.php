<?php

require_once __DIR__ . '/../rrrfer/php/lessons_example/diff_dates_finished/storage.php';

pest()->beforeEach(function () {
    date_default_timezone_set('Etc/GMT-7');
    $_GET = [];
    $_SERVER['PHP_SELF'] = '/index.php';
})->in('unit');

const SAVED_QUERY = [
    'saved' => ['2024-01-01,2024-01-31', '2024-02-28,2024-03-01'],
];

const SAVED_RECORDS = [
    ['date_from' => '2024-01-01', 'date_to' => '2024-01-31', 'diff' => 30],
    ['date_from' => '2024-02-28', 'date_to' => '2024-03-01', 'diff' => 2],
];
