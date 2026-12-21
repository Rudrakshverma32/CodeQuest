class Kiosk {
  static const price = 3, stock = 3, limit = 10;
  int _sales = 0, _credit = 0, _refunds = 0, _rejects = 0, _invalid = 0;

  int get sales => _sales;
  int get credit => _credit;
  int get refunds => _refunds;
  int get rejects => _rejects;
  int get invalid => _invalid;

  String get report => '$sales $credit $refunds $rejects $invalid';

  void accept(String command) {
    switch (command) {
      case '1' || '5':
        final amount = int.parse(command);
        if (_credit + amount <= limit) {
          _credit += amount;
        } else {
          _rejects++;
        }
      case 'T':
        if (_credit >= price && _sales < stock) {
          _sales++;
          _credit -= price;
        } else {
          _rejects++;
        }
      case 'R':
        _refunds += _credit;
        _credit = 0;
      default:
        _invalid++;
    }
  }

  static String simulate(String events) {
    final kiosk = Kiosk();
    for (final command in events.split('')) {
      kiosk.accept(command);
    }
    return kiosk.report;
  }
}
