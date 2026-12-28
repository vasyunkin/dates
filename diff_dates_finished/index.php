<?php
declare(strict_types=1);

require __DIR__ . '/storage.php';

$diff = null;
$saved = getSaved();
$nextNewYear = (date('Y') + 1) . '-01-01';

// Обработка POST-запросов
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $dateFromRaw = $_POST['date_from'] ?? '';
    $dateToRaw   = $_POST['date_to'] ?? '';

    if (isset($_POST['save'])) {
        redirectWithSaved(addSaved($dateFromRaw, $dateToRaw));
    }

    $dateFrom = parseDate($dateFromRaw);
    $dateTo   = parseDate($dateToRaw);

    if ($dateFrom && $dateTo) {
        $diff = calculateDiff($dateFromRaw, $dateToRaw);
    }
}

// Обработка GET-запроса на удаление
if (isset($_GET['delete'])) {
    $index = (int)$_GET['delete'];
    deleteSaved($index);
}
?>
<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Разница в днях</title>
  <style>
    * {
      margin: 0;
      padding: 0;
      box-sizing: border-box;
    }

    body {
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      min-height: 100vh;
      padding: 2rem;
      color: #333;
    }

    .container {
      max-width: 800px;
      margin: 0 auto;
    }

    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 2rem;
    }

    h1 {
      color: #fff;
      font-size: 2rem;
      font-weight: 600;
      text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }

    h2 {
      color: #fff;
      font-size: 1.5rem;
      margin-bottom: 1rem;
      font-weight: 500;
    }

    .card {
      background: #fff;
      border-radius: 12px;
      padding: 1rem;
      margin-bottom: 2rem;
      box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }

    .form-group {
      margin-bottom: 1.5rem;
    }

    .form-group label {
      display: block;
      margin-bottom: 0.5rem;
      font-weight: 500;
      color: #555;
      font-size: 0.95rem;
    }

    .form-group input {
      width: 100%;
      padding: 0.75rem;
      border: 2px solid #e1e5e9;
      border-radius: 8px;
      font-size: 1rem;
      transition: border-color 0.3s ease;
    }

    .form-group input:focus {
      outline: none;
      border-color: #667eea;
    }

    .form-actions {
      display: flex;
      gap: 1rem;
      margin-top: 1.5rem;
    }

    button {
      padding: 0.75rem 1.5rem;
      border: none;
      border-radius: 8px;
      font-size: 1rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.3s ease;
    }

    button:disabled {
      opacity: 0.5;
      cursor: not-allowed;
    }

    button[name="calc"] {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: #fff;
    }

    button[name="calc"]:hover:not(:disabled) {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }

    button[name="save"] {
      background: #27ae60;
      color: #fff;
    }

    button[name="save"]:hover:not(:disabled) {
      background: #229954;
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(39, 174, 96, 0.4);
    }

    .result {
      background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      color: #fff;
      padding: 1.5rem;
      border-radius: 8px;
      margin-top: 1.5rem;
      font-size: 1.2rem;
      font-weight: 500;
      text-align: center;
      display: none;
    }

    .result.visible {
      display: block;
    }

    .result span {
      font-size: 2rem;
      font-weight: 700;
      display: block;
      margin-top: 0.5rem;
    }

    table {
      width: 100%;
      border-collapse: collapse;
    }

    thead {
      background: #f8f9fa;
    }

    th {
      padding: 1rem;
      text-align: left;
      font-weight: 600;
      color: #555;
      border-bottom: 2px solid #e1e5e9;
      font-size: 0.9rem;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    td {
      padding: 1rem;
      border-bottom: 1px solid #e1e5e9;
    }

    tbody tr {
      transition: background 0.2s ease;
    }

    tbody tr:hover {
      background: #f8f9fa;
    }

    .delete-link {
      color: #e74c3c;
      text-decoration: none;
      font-weight: 500;
      padding: 0.4rem 0.8rem;
      border-radius: 6px;
      transition: all 0.2s ease;
    }

    .delete-link:hover {
      background: #e74c3c;
      color: #fff;
    }

    .empty-state {
      text-align: center;
      color: #999;
      padding: 2rem;
      font-style: italic;
    }

    .help-card {
      background: rgba(255,255,255,0.15);
      border-radius: 12px;
      padding: 1.5rem;
      margin-bottom: 2rem;
      backdrop-filter: blur(10px);
      border: 1px solid rgba(255,255,255,0.2);
    }

    .help-card h3 {
      color: #fff;
      font-size: 1.1rem;
      margin-bottom: 0.75rem;
      font-weight: 600;
    }

    .help-card p {
      color: rgba(255,255,255,0.9);
      font-size: 0.95rem;
      line-height: 1.6;
      margin-bottom: 0.5rem;
    }

    .help-card code {
      background: rgba(0,0,0,0.2);
      padding: 0.2rem 0.5rem;
      border-radius: 4px;
      font-size: 0.9rem;
    }

    .table-wrapper {
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }

    .delete-icon {
      display: none;
    }

    .label-mobile {
      display: none;
    }

    @media (max-width: 600px) {
      body {
        padding: 1rem;
      }

      .header {
        flex-direction: column;
        gap: 1rem;
        align-items: flex-start;
      }

      h1 {
        font-size: 1.5rem;
      }

      .card {
        padding: 1rem;
      }

      .form-actions {
        flex-direction: column;
      }

      .form-actions button {
        width: 100%;
      }

      .result span {
        font-size: 1.5rem;
      }

      .table-wrapper {
              margin: 0.5rem;
            }

      table {
        font-size: 0.85rem;
        min-width: 300px;
      }

      th, td {
        padding: 0.6rem 0.1rem 0.6rem 0.1rem;
      }

      th {
        font-size: 0.75rem;
      }

      th .label-desktop {
        display: none;
      }

      th .label-mobile {
        display: inline !important;
      }

      th:nth-child(4),
      td:nth-child(4) {
        width: 40px;
        text-align: center;
      }

      .delete-icon {
        display: inline-block;
        font-size: 1.2rem;
        line-height: 1;
      }

      .delete-text {
        display: none;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>📅 Разница в днях</h1>
    </div>

    <div class="card">
      <form method="POST">
        <div class="form-group">
          <label for="date_from">Начальная дата</label>
          <input type="date" id="date_from" name="date_from" value="<?= htmlspecialchars($_POST['date_from'] ?: date('Y-m-d')) ?>">
        </div>
        <div class="form-group">
          <label for="date_to">Конечная дата</label>
          <input type="date" id="date_to" name="date_to" value="<?= htmlspecialchars($_POST['date_to'] ?: $nextNewYear) ?>">
        </div>
        <div class="form-actions">
          <button type="submit" name="calc">Рассчитать</button>
          <button type="submit" name="save">Сохранить</button>
        </div>
      </form>

      <?php if ($diff !== null): ?>
        <div class="result visible">
          Разница между датами:
          <span><?= $diff ?> дней</span>
        </div>
      <?php endif; ?>
    </div>

    <div class="card">
      <h2>Сохраненные расчеты</h2>
      <?php if (empty($saved)): ?>
        <div class="empty-state">Нет сохранённых расчётов</div>
      <?php else: ?>
        <div class="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>
                <span class="label-desktop">Начальная дата</span>
                <span class="label-mobile">ОТ</span>
              </th>
              <th>
                <span class="label-desktop">Конечная дата</span>
                <span class="label-mobile">ДО</span>
              </th>
              <th>Разница</th>
              <th>
                <span class="label-desktop">Действие</span>
              </th>
            </tr>
          </thead>
          <tbody>
            <?php foreach ($saved as $index => $item): ?>
            <tr>
              <td><?= htmlspecialchars($item['date_from']) ?></td>
              <td><?= htmlspecialchars($item['date_to']) ?></td>
              <td><?= $item['diff'] ?> дней</td>
              <td>
                <a href="<?= htmlspecialchars(buildUrl(array_merge(array_slice($saved, 0, $index), array_slice($saved, $index + 1)))) ?>" class="delete-link">
                  <span class="delete-icon">🗑</span>
                  <span class="delete-text">Удалить</span>
                </a>
              </td>
            </tr>
            <?php endforeach; ?>
          </tbody>
        </table>
        </div>
      <?php endif; ?>
    </div>

    <div class="help-card">
      <h3>💡 Как сохранить расчёты</h3>
      <p>Все результаты хранятся в адресной строке браузера.</p>
      <p>Чтобы сохранить текущие расчёты — <strong>добавьте страницу в закладки</strong>.</p>
      <p>При следующем открытии закладки все ваши расчёты отобразятся автоматически.</p>
      <p>Например: <code>?saved[]=today,2027-01-01&saved[]=2024-06-01,2024-06-30</code></p>
    </div>
  </div>
</body>
</html>
