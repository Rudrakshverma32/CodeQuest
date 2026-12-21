import 'kiosk.dart';

void main() {
  const cases = {
    '55TTR?': '2 0 4 0 1',
    '515T': '1 3 0 1 0',
    'T': '0 0 0 1 0',
    '55TTT5T': '3 6 0 1 0',
    'RR': '0 0 0 0 0',
    '5R1R': '0 0 6 0 0',
    't0': '0 0 0 0 2',
    '111T': '1 0 0 0 0',
    '55T5R1T': '1 1 7 2 0',
  };
  for (final entry in cases.entries) {
    if (Kiosk.simulate(entry.key) != entry.value) throw StateError(entry.key);
  }
  print('PASS ${cases.length} exact reports');
  var count = 0;
  void visit(String route) {
    if (route.length < 7) {
      for (final c in ['1', '5', 'T', 'R', '?']) {
        visit(route + c);
      }
      return;
    }
    final k = Kiosk();
    var deposits = 0, sales = 0, returned = 0, rejected = 0, invalid = 0;
    for (final c in route.split('')) {
      final balance = deposits - 3 * sales - returned;
      if (c == 'R') {
        returned += balance;
      } else if (c == 'T') {
        if (balance < 3 || sales == 3) {
          rejected++;
        } else {
          sales++;
        }
      } else if (c == '?') {
        invalid++;
      } else {
        final n = int.parse(c);
        if (balance > 10 - n) {
          rejected++;
        } else {
          deposits += n;
        }
      }
      k.accept(c);
      if (k.credit < 0 ||
          k.credit > 10 ||
          k.sales != sales ||
          k.invalid != invalid ||
          k.rejects != rejected ||
          k.refunds != returned ||
          deposits != k.credit + k.refunds + 3 * k.sales) {
        throw StateError('$route failed at $c with ${k.report}');
      }
    }
    count++;
  }

  visit('');
  if (count != 78125) throw StateError('Incomplete test');
  print('PASS $count seven-command routes');
}
