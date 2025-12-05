$regulation = @"
This regulation applies to all digital service providers, web agencies, software development companies, and technology consultancies operating within Morocco or serving Moroccan clients. Organizations must comply within 90 days of the effective date.

Article 2: Change Management Requirements

2.1 Mandatory Change Approval Timelines
All infrastructure changes must receive written approval at least 72 hours before implementation. Emergency changes are permitted only for system outages affecting more than 50 percent of users or active security breaches.
"@

$body = @{
    new_regulation_text = $regulation
    date_of_law = "2025-12-05"
} | ConvertTo-Json -Depth 10

Write-Host "Sending request to API..." -ForegroundColor Yellow
Write-Host "Regulation text:" -ForegroundColor Cyan
Write-Host $regulation
Write-Host "`n" -ForegroundColor Yellow

try {
    $response = Invoke-WebRequest -Uri http://127.0.0.1:8000/analyze_regulation `
      -Method POST `
      -Headers @{ "Content-Type" = "application/json" } `
      -Body $body `
      -UseBasicParsing

    Write-Host "=== API Response (200 OK) ===" -ForegroundColor Green
    $jsonResponse = $response.Content | ConvertFrom-Json
    $jsonResponse | ConvertTo-Json -Depth 20
    
    Write-Host "`n=== Summary ===" -ForegroundColor Cyan
    Write-Host "Regulation ID: $($jsonResponse.regulation_id)" -ForegroundColor White
    Write-Host "Date Processed: $($jsonResponse.date_processed)" -ForegroundColor White
    Write-Host "Total Risks Flagged: $($jsonResponse.total_risks_flagged)" -ForegroundColor Yellow
    
    if ($jsonResponse.risks.Count -gt 0) {
        Write-Host "`nRisks Details:" -ForegroundColor Cyan
        foreach ($risk in $jsonResponse.risks) {
            Write-Host "`n  Policy ID: $($risk.policy_id)"
            Write-Host "  Severity: $($risk.severity)" -ForegroundColor Red
            Write-Host "  Divergence: $($risk.divergence_summary)"
            Write-Host "  Recommendation: $($risk.recommendation)"
        }
    }
}
catch {
    Write-Host "Error: $_" -ForegroundColor Red
}
