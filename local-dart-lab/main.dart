import 'dart:io';

import 'kiosk.dart';

void main(List<String> args) {
  final input = args.isEmpty ? stdin.readLineSync() : args.single;
  if (input == null || !RegExp(r'^[!-~]+$').hasMatch(input)) {
    stderr.writeln('Enter one printable ASCII token without spaces.');
    exitCode = 2;
    return;
  }
  print(Kiosk.simulate(input));
}
