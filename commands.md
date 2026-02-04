● API Testing Commands

  Here are clean commands to test your powerful monitoring API:

  PowerShell (Clean JSON Output)

  Invoke-RestMethod -Uri "http://localhost:8000/monitor" -Method POST -ContentType "application/json" -Body
  '{"url": "https://www.cnbctv18.com/business/"}' | ConvertTo-Json -Depth 10

  curl (Cross-platform)

  curl -X POST http://localhost:8000/monitor \
    -H "Content-Type: application/json" \
    -d '{"url": "https://www.cnbctv18.com/business/"}' \
    | jq .

  curl (Windows Command Prompt)

curl -X POST http://localhost:8000/monitor -H "Content-Type: application/json" -d "{\"url\":\"https://www.cnbctv18.com/business/\"}"


  Python (One-liner)

  python -c "import requests; print(requests.post('http://localhost:8000/monitor', json={'url': 
  'https://www.cnbctv18.com/business/'}).json())"

  ✶ Insight ─────────────────────────────────────
  Recommended: Use the PowerShell Invoke-RestMethod command - it gives you clean JSON output that matches
  exactly what n8n will receive, without the HTML parsing artifacts you saw earlier.

  Expected Output: You'll see structured JSON with new_items array containing complete article data with
  titles, categories, URLs, and dates - proving your element-level detection is working perfectly!
  ─────────────────────────────────────────────────

  Health Check Command

  Invoke-RestMethod -Uri "http://localhost:8000/health" -Method GET

  These commands will show you the clean, structured data that your n8n workflow will receive!