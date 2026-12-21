<?php
declare(strict_types=1);

function audit(string $batch): array
{
    $prices = ['T' => 49900, 'C' => 29900];
    $left = ['T' => 2, 'C' => 1];
    $refund = $accepted = $rejected = $invalid = 0;
    $history = [];
    foreach (explode(',', $batch) as $row) {
        $amount = 0;
        if (!preg_match('/\A([TC]):([1-9])\z/', $row, $parts)) {
            ++$invalid;
            $status = 'Invalid';
        } else {
            [, $sku, $count] = $parts;
            $qty = (int) $count;
            if ($qty > $left[$sku]) {
                ++$rejected;
                $status = 'Rejected';
            } else {
                $left[$sku] -= $qty;
                $amount = $qty * $prices[$sku];
                $refund += $amount;
                ++$accepted;
                $status = 'Accepted';
            }
        }
        $history[] = [$row, $status, $amount];
    }
    return [
        'report' => "$refund $accepted $rejected $invalid",
        'balance' => $left,
        'history' => $history,
        'refund' => $refund
    ];
}

function money(int $paise): string
{
    return sprintf('₹%d.%02d', intdiv($paise, 100), $paise % 100);
}
