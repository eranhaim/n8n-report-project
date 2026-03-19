$ErrorActionPreference = "Stop"
$baseUrl = "http://localhost:5678/webhook/analyze"

Write-Host "=== Test 1: Text Only ===" -ForegroundColor Cyan
$body = Get-Content -Raw "test_text_only.json"
$response = Invoke-RestMethod -Uri $baseUrl -Method POST -Body $body -ContentType "application/json"
$response | ConvertTo-Json -Depth 10 | Tee-Object -FilePath "results/result_text_only.json"
Write-Host ""

Write-Host "=== Test 2: Image Only ===" -ForegroundColor Cyan
$body = Get-Content -Raw "test_image_only.json"
$response = Invoke-RestMethod -Uri $baseUrl -Method POST -Body $body -ContentType "application/json"
$response | ConvertTo-Json -Depth 10 | Tee-Object -FilePath "results/result_image_only.json"
Write-Host ""

Write-Host "=== Test 3: Mixed (Text + Image) ===" -ForegroundColor Cyan
$body = Get-Content -Raw "test_mixed.json"
$response = Invoke-RestMethod -Uri $baseUrl -Method POST -Body $body -ContentType "application/json"
$response | ConvertTo-Json -Depth 10 | Tee-Object -FilePath "results/result_mixed.json"
Write-Host ""

Write-Host "All tests complete. Results saved to results/ folder." -ForegroundColor Green
