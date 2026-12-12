<?php
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');

if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    echo json_encode(['ok' => false, 'error' => 'Method not allowed. Use POST.']);
    exit;
}

$raw = file_get_contents('php://input');
$input = json_decode($raw ?: '', true);

if (!is_array($input)) {
    http_response_code(400);
    echo json_encode(['ok' => false, 'error' => 'Invalid JSON payload.']);
    exit;
}

$courses = trim((string)($input['courses'] ?? ''));
$skills = trim((string)($input['skills'] ?? ''));
$interests = trim((string)($input['interests'] ?? ''));
$externalAdvice = trim((string)($input['external_advice'] ?? ''));

if ($courses === '' && $skills === '' && $interests === '') {
    http_response_code(422);
    echo json_encode(['ok' => false, 'error' => 'Please enter at least your courses, skills, or interests.']);
    exit;
}

$venvPython = __DIR__ . DIRECTORY_SEPARATOR . 'venv' . DIRECTORY_SEPARATOR . 'Scripts' . DIRECTORY_SEPARATOR . 'python.exe';
$pythonBin = getenv('PYTHON_BIN') ?: (file_exists($venvPython) ? $venvPython : 'F:\\Python314\\python.exe');
if (!file_exists($pythonBin)) {
    $pythonBin = 'python';
}

$scriptPath = __DIR__ . DIRECTORY_SEPARATOR . 'python_engine' . DIRECTORY_SEPARATOR . 'career_agent.py';
if (!file_exists($scriptPath)) {
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'Python engine script not found.']);
    exit;
}

$payload = json_encode([
    'courses' => $courses,
    'skills' => $skills,
    'interests' => $interests,
    'external_advice' => $externalAdvice,
], JSON_UNESCAPED_UNICODE);

$descriptors = [
    0 => ['pipe', 'r'],
    1 => ['pipe', 'w'],
    2 => ['pipe', 'w'],
];

$env = array_merge(getenv(), [
    'PYTHONIOENCODING' => 'utf-8',
    'PYTHONUTF8' => '1',
]);

$cmd = escapeshellarg($pythonBin) . ' ' . escapeshellarg($scriptPath);
$process = proc_open($cmd, $descriptors, $pipes, __DIR__, $env);

if (!is_resource($process)) {
    http_response_code(500);
    echo json_encode(['ok' => false, 'error' => 'Failed to start Python process.']);
    exit;
}

fwrite($pipes[0], $payload ?: '{}');
fclose($pipes[0]);

$stdout = stream_get_contents($pipes[1]);
$stderr = stream_get_contents($pipes[2]);
fclose($pipes[1]);
fclose($pipes[2]);

$exitCode = proc_close($process);

if ($exitCode !== 0 || !$stdout) {
    http_response_code(500);
    echo json_encode([
        'ok' => false,
        'error' => 'Python execution failed.',
        'details' => trim((string)$stderr),
    ]);
    exit;
}

echo $stdout;