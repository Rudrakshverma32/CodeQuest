package main

import (
	"bufio"
	"fmt"
	"os"
	"strconv"
	"strings"
)

type Report struct{ Units, Retries, Conflicts, Invalid int }

func parse(row string) (string, int, bool) {
	id, text, found := strings.Cut(row, "=")
	qty, err := strconv.Atoi(text)
	return id, qty, found && id != "" && err == nil && qty >= 1 && qty <= 99
}

func reconcile(batch string) Report {
	var result Report
	seen := make(map[string]int)
	for _, row := range strings.Split(batch, ",") {
		id, qty, valid := parse(row)
		first, exists := seen[id]
		switch {
		case !valid:
			result.Invalid++
		case !exists:
			seen[id] = qty
			result.Units += qty
		case first == qty:
			result.Retries++
		default:
			result.Conflicts++
		}
	}
	return result
}

func main() {
	scan := bufio.NewScanner(os.Stdin)
	scan.Split(bufio.ScanWords)
	for scan.Scan() {
		r := reconcile(scan.Text())
		fmt.Println(r.Units, r.Retries, r.Conflicts, r.Invalid)
	}
	if err := scan.Err(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
