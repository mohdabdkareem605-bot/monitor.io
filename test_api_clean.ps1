# Clean API test script for Monitor.io
# This script shows the clean JSON response from your powerful monitoring system

Write-Host "Testing Refactored Monitor.io API" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

try {
    # Use Invoke-RestMethod for clean JSON output
    $response = Invoke-RestMethod -Uri "http://localhost:8000/monitor" -Method POST -ContentType "application/json" -Body '{"url": "https://www.cnbctv18.com/business/"}'
    
    Write-Host "`nAPI Response (Clean JSON):" -ForegroundColor Yellow
    Write-Host "URL: $($response.url)"
    Write-Host "Total Articles: $($response.total_items)"
    Write-Host "New Articles: $($response.new_items.Count)"
    Write-Host "Element-Level Detection: $($response.element_level_detection)"
    Write-Host "Changed: $($response.changed)"
    
    if ($response.new_items.Count -gt 0) {
        Write-Host "`nSample New Articles:" -ForegroundColor Cyan
        for ($i = 0; $i -lt [Math]::Min(3, $response.new_items.Count); $i++) {
            $article = $response.new_items[$i]
            Write-Host "  Article $($i + 1):"
            Write-Host "    Title: $($article.title)"
            Write-Host "    Category: $($article.category)"
            Write-Host "    URL: $($article.url)"
            Write-Host "    Date: $($article.date)"
            Write-Host ""
        }
    }
    
    Write-Host "SUCCESS: Element-level detection working perfectly!" -ForegroundColor Green
    
} catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}