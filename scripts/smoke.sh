#!/usr/bin/env bash
# Usage: ./scripts/smoke.sh BASE_URL [EXPECTED_REGION]
DIR="$(cd "$(dirname "$0")" && pwd)"; source "$DIR/smoke_lib.sh"
check "health" 200 "$BASE/health"
check "version" 200 "$BASE/version"; contains "version has region" '"region"'
[[ -n "$2" ]] && contains "region is $2" "\"region\":\"$2\""
check "bench standard" 200 "$BASE/bench?work=standard"; contains "bench serverMs" serverMs
check "unknown profile" 400 "$BASE/bench?work=extreme"
check "metrics summary" 200 "$BASE/metrics-summary"
finish
