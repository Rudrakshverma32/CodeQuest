<?php
declare(strict_types=1);
require dirname(__DIR__) . '/returns.php';
function esc(string $s): string {
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}
$input = $_POST['batch'] ?? 'T:1,T:2,C:1,X:5';
if (!is_string($input) || strlen($input) > 500) {
    http_response_code(422);
    exit('Enter up to 500 bytes of text.');
}
$result = audit($input);
?>
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>THREADLY · Returns desk</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:740px;padding:5vw 20px;background:#f7f4ec;color:#203c34;font:16px/1.55 system-ui}header{letter-spacing:.18em;font-weight:800}h1{font:clamp(36px,7vw,56px) Georgia;margin:.5em 0}label{font-weight:650}input,button{font:inherit;padding:12px;border:1px solid #234e42;border-radius:5px}input{width:100%;margin:8px 0 14px;background:white}button{background:#234e42;color:white;cursor:pointer}table{width:100%;border-collapse:collapse;table-layout:fixed}td,th{padding:10px 3px;border-bottom:1px solid #cacabe;text-align:left;overflow-wrap:anywhere}td:last-child,th:last-child{text-align:right}output{display:block;margin:24px 0;padding:18px;background:#e0eadf;font-weight:650}code{font-size:1em}
</style></head>
<body><header>THREADLY / PHP LAB</header><main><h1>Returns desk</h1>
<p>Each batch starts with two tees (T) at ₹499 each and one cap (C) at ₹299. Enter one to nine units per row. A request above the remaining quantity is rejected in full.</p>
<form method="post"><label for="batch">Return rows separated by commas</label><input id="batch" name="batch" maxlength="500" value="<?=esc($input)?>"><button>Calculate refund</button></form>
<output>Refund <?=money($result['refund'])?> · Remaining T <?=$result['balance']['T']?> / C <?=$result['balance']['C']?></output>
<table><thead><tr><th>Row</th><th>Decision</th><th>Refund</th></tr></thead><tbody>
<?php foreach ($result['history'] as [$row,$status,$amount]): ?>
<tr><td><?=esc($row === '' ? '(empty)' : $row)?></td><td><?=$status?></td><td><?=money($amount)?></td></tr>
<?php endforeach ?>
</tbody></table>
<p>Paise / accepted / rejected / invalid<br><code><?=$result['report']?></code></p>
<small>Practice data only. No payment is issued or stored.</small></main></body></html>
