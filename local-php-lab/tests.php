<?php
declare(strict_types=1);
require __DIR__ . '/returns.php';
$tests = [
    'T:1,C:1' => '79800 2 0 0',
    'T:3,T:2,C:1' => '129700 2 1 0',
    'C:1,C:1,T:1' => '79800 2 1 0',
    'bad,,T:0,C:01,' => '0 0 0 5',
    'T:1,T:2,T:1' => '99800 2 1 0',
    'C:2,T:2,,X:1' => '99800 1 1 2',
    'T:1,T:2,C:1,X:5' => '79800 2 1 1',
    '' => '0 0 0 1'
];
foreach ($tests as $batch => $expected) {
    $r = audit($batch);
    if ($r['report'] !== $expected || $r['refund'] + 49900*$r['balance']['T'] + 29900*$r['balance']['C'] !== 129700) {
        throw new RuntimeException("Bad audit for $batch");
    }
}
echo "Passed 8 batches and value checks\n";
