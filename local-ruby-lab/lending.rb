# frozen_string_literal: true

class LendingDesk
  def initialize
    @active = []
    @waiting = []
    @promotions = @rejected = @invalid = 0
  end

  def apply(event)
    unless event.match?(/\A[+-][A-Z]\z/)
      @invalid += 1
      return 'invalid command'
    end
    id = event[1]
    if event.start_with?('+')
      request(id)
    else
      give_back(id)
    end
  end

  def report
    [label(@active), label(@waiting), @promotions, @rejected, @invalid].join(' ')
  end

  def self.audit(batch)
    desk = new
    events = batch.empty? ? [''] : batch.split(',', -1)
    events.each_with_index do |event, index|
      decision = desk.apply(event)
      yield(index + 1, event, decision, desk.report) if block_given?
    end
    desk.report
  end

  private

  def label(readers)
    readers.empty? ? '-' : readers.join
  end

  def reject(reason)
    @rejected += 1
    reason
  end

  def request(id)
    return reject('duplicate request') if @active.include?(id) || @waiting.include?(id)

    if @active.length < 2
      @active << id
      'borrowed'
    else
      @waiting << id
      'queued'
    end
  end

  def give_back(id)
    return reject('no active loan') unless @active.delete(id)
    return 'returned' if @waiting.empty?

    promoted = @waiting.shift
    @active << promoted
    @promotions += 1
    "returned and promoted #{promoted}"
  end
end

if __FILE__ == $PROGRAM_NAME
  trace = ARGV.delete('--trace')
  STDIN.each_line do |line|
    report = LendingDesk.audit(line.chomp) do |index, event, decision, state|
      warn "#{index}. #{event.inspect} → #{decision} → #{state}" if trace
    end
    puts report
  end
end
