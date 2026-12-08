#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 6 ]; then
  printf 'usage: %s <logfile> <phase> <source> <finding_or_decision> <evidence> <status>\n' "$0" >&2
  exit 2
fi

logfile="$1"
shift

sanitize() {
  local s="$1"
  s="${s//$'\t'/ }"
  s="${s//$'\r'/ }"
  s="${s//$'\n'/ }"
  case "$s" in
    =*|+*) s="'$s" ;;
    -*|@*) s="'$s" ;;
  esac
  printf '%s' "$s"
}

mkdir -p "$(dirname "$logfile")"

if [ ! -s "$logfile" ]; then
  printf 'ts_utc\tphase\tsource\tfinding_or_decision\tevidence\tstatus\n' > "$logfile"
fi

ts_utc="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
phase="$(sanitize "$1")"
source_name="$(sanitize "$2")"
finding="$(sanitize "$3")"
evidence="$(sanitize "$4")"
status="$(sanitize "$5")"

printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
  "$ts_utc" "$phase" "$source_name" "$finding" "$evidence" "$status" >> "$logfile"
