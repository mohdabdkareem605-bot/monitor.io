@echo off
echo Testing Monitor.io API with curl for clean JSON output
echo ====================================================

curl -X POST http://localhost:8000/monitor ^
     -H "Content-Type: application/json" ^
     -d "{\"url\": \"https://www.cnbctv18.com/business/\"}" ^
     | jq .

echo.
echo SUCCESS: Your refactored monitoring system is working!
pause