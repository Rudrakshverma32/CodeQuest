#!/usr/bin/env bash
# Local companion only. Run from the directory containing events.txt.
set -u
set -o pipefail
export LC_ALL=C
file=./events.txt
[[ -r $file ]] || { printf 'Missing %s\n' "$file" >&2; exit 1; }
case ${1:-report} in
  report)
    awk -F: '$1=="OK" && $2 ~ /^[A-Z][0-9][0-9]$/ {print $2}' "$file" |
        sort | uniq -c | awk '{print $2, $1}'
    ;;
  failures)
    grep '^FAIL:' "$file"
    rc=$?
    if (( rc==1 )); then printf 'No failures\n'; exit 0; fi
    exit "$rc"
    ;;
  normalize)
    sed 's/^OK:/ACCEPTED:/' "$file"
    ;;
  count)
    count=$(awk -F: '$1=="OK" {n++} END {print n+0}' "$file") || exit 1
    printf 'Successful events %s\n' "$count"
    ;;
  status)
    false | true
    printf 'Pipeline %s, stages %s\n' "$?" "${PIPESTATUS[*]}"
    ;;
  parallel)
    awk -F: '$1=="OK" {n++} END {print "OK",n+0}' "$file" &
    a=$!
    awk -F: '$1=="FAIL" {n++} END {print "FAIL",n+0}' "$file" &
    b=$!
    wait "$a"; ra=$?
    wait "$b"; rb=$?
    (( ra==0 && rb==0 ))
    ;;
  *) printf 'Use report, failures, normalize, count, status or parallel\n' >&2; exit 2 ;;
esac
