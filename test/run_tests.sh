#!/bin/bash
set -e

BASE_URL="http://localhost:5678/webhook/analyze"

echo "=== Test 1: Text Only ==="
curl -s -X POST "$BASE_URL" \
  -H "Content-Type: application/json" \
  -d @test_text_only.json | tee results/result_text_only.json | python -m json.tool
echo ""

echo "=== Test 2: Image Only ==="
curl -s -X POST "$BASE_URL" \
  -H "Content-Type: application/json" \
  -d @test_image_only.json | tee results/result_image_only.json | python -m json.tool
echo ""

echo "=== Test 3: Mixed (Text + Image) ==="
curl -s -X POST "$BASE_URL" \
  -H "Content-Type: application/json" \
  -d @test_mixed.json | tee results/result_mixed.json | python -m json.tool
echo ""

echo "All tests complete. Results saved to results/ folder."
