require_relative 'lending'

fixtures = {
  '+A,+B,+C,-A' => 'BC - 1 0 0',
  '+A,+B,+C,+D,-C,+C' => 'AB CD 0 2 0',
  '+A,-A' => '- - 0 0 0',
  '+a,,?,+AA,' => '- - 0 0 5',
  '+A,+B,+C,+D,-B,-A' => 'CD - 2 0 0',
  '-Z,+A,+A,-A,+A' => 'A - 0 2 0',
  '+A,+B,+C,-A,+D,-C' => 'BD - 2 0 0',
  '+A,+B,+C,-C,,?' => 'AB C 0 1 2'
}
fixtures.each do |batch, expected|
  actual = LendingDesk.audit(batch)
  raise "#{batch} produced #{actual}" unless actual == expected
end

count = 0
%w[+A +B +C -A -B -C ?].repeated_permutation(5) do |events|
  LendingDesk.audit(events.join(',')) do |_, _, _, state|
    a, w = state.split.first(2).map { |s| s.delete('-').chars }
    raise state if a.size > 2 || (w.any? && a.size != 2)
    raise state unless (a + w).uniq.size == a.size + w.size
  end
  count += 1
end
puts "Passed #{fixtures.size} fixtures and queue invariants on #{count} batches"
