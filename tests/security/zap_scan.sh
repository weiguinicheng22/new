#!/bin/bash
# OWASP ZAP Automated Security Scan Script
# Automates active scanning of the News Management System backend API.
#
# Prerequisites:
#   docker pull zaproxy/zap-stable
#
# Usage:
#   chmod +x zap_scan.sh
#   ./zap_scan.sh [target_url] [output_dir]
#
# Examples:
#   ./zap_scan.sh http://localhost:8088 reports/zap
#   ./zap_scan.sh http://localhost:8088 reports/zap --api-only

set -e

TARGET_URL="${1:-http://localhost:8088}"
OUTPUT_DIR="${2:-reports/zap}"
EXTRA_ARGS="${3:-}"

echo "╔══════════════════════════════════════════════════════════════╗"
echo "║     OWASP ZAP — Automated Security Scan                     ║"
echo "║     Target:  $TARGET_URL"
echo "║     Output:  $OUTPUT_DIR"
echo "║     Args:    $EXTRA_ARGS"
echo "╚══════════════════════════════════════════════════════════════╝"

mkdir -p "$OUTPUT_DIR"

# Determine if target is API-only or includes frontend
if echo "$EXTRA_ARGS" | grep -q "\--api-only"; then
    OPENAPI_URL="${TARGET_URL}/v3/api-docs"
    echo "[*] Checking OpenAPI spec at $OPENAPI_URL ..."
    if curl -s "$OPENAPI_URL" > "$OUTPUT_DIR/openapi.json"; then
        echo "[+] OpenAPI spec downloaded"
        FORMAT="-f openapi"
        TARGET="$OUTPUT_DIR/openapi.json"
    else
        echo "[!] OpenAPI spec not available, falling back to spider crawl"
        FORMAT=""
        TARGET="$TARGET_URL"
    fi
else
    FORMAT=""
    TARGET="$TARGET_URL"
fi

echo "[*] Starting ZAP baseline scan (quick pass) ..."
docker run --rm --network host \
    -v "$(pwd)/$OUTPUT_DIR:/zap/wrk" \
    zaproxy/zap-stable zap-baseline.py \
    -t "$TARGET" \
    $FORMAT \
    -r baseline_report.html \
    -d || echo "[!] Baseline scan completed with warnings (review alerts)"

echo "[*] Starting ZAP full active scan (deep pass) ..."
docker run --rm --network host \
    -v "$(pwd)/$OUTPUT_DIR:/zap/wrk" \
    zaproxy/zap-stable zap-full-scan.py \
    -t "$TARGET" \
    $FORMAT \
    -r full_scan_report.html \
    -d || echo "[!] Full scan completed with findings (review alerts)"

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║  Scan complete! Reports available at:                       ║"
echo "║    $OUTPUT_DIR/baseline_report.html"
echo "║    $OUTPUT_DIR/full_scan_report.html"
echo "╚══════════════════════════════════════════════════════════════╝"
