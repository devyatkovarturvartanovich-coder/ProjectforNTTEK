#!/usr/bin/env bash
set -euo pipefail

image=nttek-palette-ci
container="nttek-palette-${GITHUB_RUN_ID:-$$}"
base=http://127.0.0.1:8180

docker build --tag "$image" .
docker run --rm --detach --name "$container" --publish 127.0.0.1:8180:8080 "$image"
finish() {
  local result=$?
  if [ "$result" -ne 0 ]; then
    docker logs "$container" >&2
  fi
  docker stop "$container" >/dev/null || true
}
trap finish EXIT

curl -fsS --retry 12 --retry-all-errors --retry-delay 1 --max-time 5 "$base/" |
  grep 'data-runtime="java"'
printf '%s\n' 'Docker: Java page HTTP 200'
curl -fsS "$base/styles.css" | cmp - styles.css
printf '%s\n' 'Docker: CSS matches the source file'
curl -fsS "$base/api/palette?style=bright&hue=42" |
  jq -ce 'select(.hue >= 0 and .hue < 360 and (.colors | length == 5) and all(.colors[]; test("^#[0-9A-F]{6}$")))'
test "$(curl -sS -o /dev/null -w '%{http_code}' "$base/api/palette?style=invalid")" = 400
printf '%s\n' 'Docker: invalid style HTTP 400'
curl -fsS "$base/index.html" | cmp - index.html
printf '%s\n' 'Docker: offline HTML matches the source file'
docker logs "$container"
