import kotlin.math.abs

data class Report(val fare: Int, val trips: Int, val rejected: Int,
                  val invalid: Int, val openZone: Int?) {
    fun line() = listOf(fare, trips, rejected, invalid, openZone ?: 0).joinToString(" ")
}

fun audit(batch: String): Report {
    var origin: Int? = null
    var fare = 0
    var completed = 0
    var rejected = 0
    var invalid = 0
    for (token in batch.split(',')) {
        if (token.length != 2 || token.first() !in "IO" || token.last() !in '1'..'5') {
            invalid++
            continue
        }
        val zone = token.last().digitToInt()
        val start = origin
        when {
            token.first() == 'I' && start == null -> origin = zone
            token.first() == 'O' && start != null -> {
                fare += 10 + 5 * abs(zone - start)
                completed++
                origin = null
            }
            else -> rejected++
        }
    }
    return Report(fare, completed, rejected, invalid, origin)
}

fun main(args: Array<String>) {
    if ("--test" in args) {
        val cases = mapOf(
            "I1,O4" to "25 1 0 0 0",
            "O1,I2,I5,O3" to "15 1 2 0 0",
            "I3,X,,O6" to "0 0 0 3 3",
            "I2,O2,I5,O1" to "40 2 0 0 0",
            "I1,,O5," to "30 1 0 2 0",
            "O0,I01,o1" to "0 0 0 3 0",
            "I1,I5,O1,O2" to "10 1 2 0 0",
            "" to "0 0 0 1 0"
        )
        for ((input, expected) in cases) check(audit(input).line() == expected) { input }
        for (a in 1..5) for (b in 1..5) {
            val report = audit("I$a,O$b")
            check(report.fare == audit("I$b,O$a").fare)
            check(report.openZone == null && report.trips == 1)
        }
        println("Passed 8 batches and 25 zone pairs")
        return
    }
    generateSequence(::readLine).forEach { println(audit(it).line()) }
}
