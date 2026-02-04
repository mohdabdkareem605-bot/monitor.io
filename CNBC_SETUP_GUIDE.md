# 🎯 Complete CNBCTV18 Stock Market Monitor Setup

## ONE File - Complete End-to-End Flow

**File**: `complete_cnbc_workflow.json`
**Website**: CNBCTV18 Business (`https://www.cnbctv18.com/business/`)
**Complete Flow**: All 18 nodes from your original plan

## 🚀 Quick Setup (3 Steps)

### Step 1: Start Your Monitor
```bash
python main.py
```
✅ Runs on `http://localhost:8000`

### Step 2: Import Workflow
1. Open n8n
2. Import `complete_cnbc_workflow.json`
3. Set environment variables

### Step 3: Environment Variables
```
FIRECRAWL_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here  
PERPLEXITY_API_KEY=your_key_here
GOOGLE_SHEETS_ID=your_sheet_id_here
```

## 📊 Complete 18-Node Flow

1. **Schedule Trigger** - Every 30 minutes
2. **Initialize State** - Session tracking for CNBC
3. **Monitor API Call** - Calls your local `localhost:8000/monitor`
4. **Track Input Statistics** - Log to Google Sheets
5. **Check Articles Exist** - Validation gate
6. **Split Articles** - Process each article individually
7. **Update Article State** - Extract title, URL, category, summary
8. **Rate Limit Wait** - 2-second pause
9. **Firecrawl Content Extract** - Get full article content
10. **Update Content State** - Merge content into state
11. **Relevance Analysis AI** - GPT-4 determines investment relevance
12. **Relevance Gate** - Filter irrelevant articles
13. **Classification AI** - Categorize and identify companies
14. **Search Query Gate** - Check if research needed
15. **Perplexity Search** - Deep research for company details
16. **Update Final State** - Combine all analysis
17. **Impact Analysis AI** - Generate investment recommendations
18. **Save Investment Analysis** - Store final insights in Google Sheets

## 📋 Google Sheets Structure

### Sheet 1: "Raw Processing Data"
```
Session ID | Website | New Items | Total Items | Status | Timestamp
```

### Sheet 2: "Investment Analysis"  
```
Article ID | Title | URL | Category | Severity | Impact Timeframe | Companies Affected | Investment Action | Risk Factors | Opportunities | Summary | Analysis Date
```

### Sheet 3: "Statistics"
```
Session ID | Website | Article ID | Processing Status | Started At | Completed At | Processing Time | Success | Relevant
```

## 🎯 Expected Output

**Input** (from your monitor):
```json
{
  "new_items": [
    {
      "title": "RBI announces new policy changes",
      "url": "https://www.cnbctv18.com/business/rbi-policy",
      "category": "Banking",
      "summary": "Reserve Bank announces key changes...",
      "date": "2024-01-01"
    }
  ]
}
```

**Output** (to Google Sheets):
```
Article: cnbc_0_1704123456
Title: RBI announces new policy changes
Severity: high
Companies Affected: HDFC Bank (NSE:HDFCBANK), ICICI Bank (NSE:ICICIBANK)
Investment Action: watch
Summary: RBI policy change positively impacts banking stocks. Monitor for immediate price movements.
```

## ✅ Test Your Setup

1. **Test Monitor API**:
```bash
curl -X POST http://localhost:8000/monitor \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.cnbctv18.com/business/"}'
```

2. **Import Workflow**: Import `complete_cnbc_workflow.json` into n8n

3. **Test Execution**: Run single execution to verify all 18 nodes work

4. **Enable Trigger**: Activate cron trigger for automated runs

## 🎉 You're Done!

**One file. Complete flow. CNBCTV18 ready.**

Your Indian stock market monitoring system is now complete with all 18 nodes processing CNBCTV18 business news into actionable investment insights every 30 minutes!