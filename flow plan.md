# Indian Stock Market News Monitoring Agent - Flow Plan

## 🎯 Overview
This flow monitors Indian financial websites for new articles, analyzes their relevance to stock market investors, and provides actionable insights. Each website has its own dedicated workflow running on different schedules.

---

## 🏗️ Architecture Strategy

### **Multiple Workflows Approach**
- **One workflow per website** (MoneyControl, Economic Times, Business Today, etc.)
- **Different monitoring intervals** based on website importance
- **Independent processing** prevents one website's issues from affecting others
- **Scalable design** - easy to add new websites

### **Database: Google Sheets (Single Table)**
- **One comprehensive table** with all workflow data:
  - Session tracking and article processing
  - Investment relevance analysis
  - Workflow status and completion tracking

---

## 📋 Complete Workflow (18 Nodes per Website)

```
Trigger → Initialize → Monitor API → Track Input → Article State → Wait → 
Firecrawl → Content State → Relevance AI → Track Relevance → Gate Check → 
Classification AI → Search Gate → Perplexity Search → Final State → 
Impact Analysis → Log Results → Save to Sheets → Track Completion
```

---

## 🔄 Detailed Flow Explanation

### **Phase 1: Initialization & Monitoring**

#### **Node 1: Schedule Trigger**
- **Purpose**: Starts the workflow at regular intervals
- **Configuration**: 
  - MoneyControl: Every 30 minutes
  - Economic Times: Every 60 minutes
  - Business Today: Every 120 minutes
- **Output**: Workflow activation signal

#### **Node 2: Initialize State**
- **Purpose**: Creates session tracking and sets website context
- **Action**: Creates unique session ID and sets website URL
- **State Created**:
  ```json
  {
    "website_url": "https://www.cnbctv18.com/business/",
    "session_id": "mc_1703123456_1",
    "processing_status": "initialized",
    "started_at": "2024-01-01T10:00:00Z"
  }
  ```
// each websites will have seperate workflow, this workflow is for "https://www.cnbctv18.com/business/"


#### **Node 3: Monitor.io API Call**
- **Purpose**: Checks for new articles on the website
- **Action**: Sends request to monitoring.io with website URL and timestamp
- **Input**: Website URL from state
- **Output**: List of new articles found
- **Example Response**:
  ```json
  {
    "website": "https://www.cnbctv18.com/business/",
    "new_articles": [
      {
        "article_id": "mc_001",
        "title": "RBI announces new monetary policy",
        "url": "https://https://www.cnbctv18.com/business//news/rbi-policy-2024",
        "published_at": "2024-01-01T09:30:00Z"
      }
    ]
  }
  ```
// the articles can be more than one, here only one example is taken to show the demo. each article will be processed separately and sequentially.

#### **Node 4: Track Input Statistics**
- **Purpose**: Records article discovery metrics
- **Action**: Updates Google Sheets with articles found
- **Metrics Tracked**: Articles received , timestamp, session ID

---

### **Phase 2: Content Extraction**

#### **Node 5: Update Article State**
- **Purpose**: Adds article details to processing state
- **Action**: Combines initial state with article information
- **Updated State**:
  ```json
  {
    "website_url": "https://www.cnbctv18.com/business/",
    "session_id": "mc_1703123456_1", 
    "processing_status": "article_loaded",
    "article_id": "mc_001",
    "title": "RBI announces new monetary policy",
    "url": "https://www.cnbctv18.com/business/rbi-policy-2024",
    "published_at": "2024-01-01T09:30:00Z"
  }
  ```

#### **Node 6: Wait Node**
- **Purpose**: Rate limiting to prevent API overload
- **Action**: Pauses execution for 2 seconds
- **Why Needed**: Firecrawl API has rate limits

#### **Node 7: Firecrawl API Call**
- **Purpose**: Extracts clean content from article URL
- **Action**: Scrapes the article and converts to markdown
- **Input**: Article URL from state
- **Output**: Clean article content in markdown format
- **Example Output**: "The Reserve Bank of India today announced changes to the repo rate..."

#### **Node 8: Update Content State**
- **Purpose**: Adds extracted content to processing state
- **Action**: Preserves all previous state + adds content
- **Updated State**:
  ```json
  {
    // ... all previous fields
    "processing_status": "content_extracted",
    "extracted_content": "The Reserve Bank of India today announced..."
  }
  ```

---

### **Phase 3: AI Analysis Pipeline**

#### **Node 9: Relevance Analysis (OpenAI)**
- **Purpose**: Determines if article is relevant to Indian stock market investors
- **Action**: AI analyzes content for investment relevance
- **Input**: Extracted content + relevance prompt
- **AI Prompt**: "Analyze if this news affects Indian stock market investors"
- **Output**: 
  ```json
  {
    "relevant": true,
    "confidence": 0.95,
    "reason": "RBI policy directly impacts banking stocks and market sentiment"
  }
  ```

#### **Node 10: Track Relevance Results**
- **Purpose**: Records relevance analysis statistics
- **Action**: Updates Google Sheets with relevance metrics
- **Metrics**: Relevant vs irrelevant articles, confidence scores

#### **Node 11: Relevance Gate (If Node)**
- **Purpose**: Routes flow based on relevance result
- **Condition**: If relevant = true, continue; else stop
- **True Branch**: Proceed to classification
- **False Branch**: Log as irrelevant and end workflow

---

### **Phase 4: Content Classification**

  #### **Node 12: Classification Analysis (OpenAI)**
  - **Purpose**: Categorizes news as company-specific or general market
  - **Action**: AI classifies content and identifies companies
  - **Input**: Article content + classification prompt
  - **AI Prompt**: "Classify as company-specific or general market news. Extract company names."
  - **Output**:
    ```json
    {
      "type": "general-market",
      "companies": "none",
      "sectors": ["banking", "finance"],
      "search_queries": [
        "Which banking stocks are affected by RBI policy changes?",
        "Top Indian banks listed on NSE BSE",
        "Banking sector stock impact from monetary policy"
      ]
    }
    ```
  // if the extracted content of the article explicitly mentioned company then "companies" will be filled with company names. if model decides the filled names are not enough or "companies" = none then AI model will generate search query. model decides the filled names are not enough based on the importance of the news and its severity.


#### **Node 13: Search Query Gate (If Node)**
- **Purpose**: Determines if additional research is needed
- **Condition**: If "search_queries" has any items,then run search queries
using perplexity's api in Node 14: Perplexity Search

---

### **Phase 5: Deep Research (Conditional)**

#### **Node 14: Perplexity Search (Conditional)**
- **Purpose**: If "search_queries" has any items 
- **Action**: run search queries using perplexity's api
- **Input**: Search queries from classification from Node 12
- **Example Queries**: 
  - "Which banking stocks are affected by RBI policy?"
  - "Top Indian banks on NSE BSE"
- **Output**: Detailed research results with company information

#### **Node 15: Update Final State**
- **Purpose**: Combines all analysis results into complete state
- **Action**: Merges classification + search results
- **Final State**:
  ```json
  {
    // ... all previous fields
    "processing_status": "analysis_ready",
    "type": "general-market",
    "companies": "none", 
    "sectors": ["banking", "finance"],
    "result_from_search_queries": "merged result from search queries or entire output generated by perplexity"
    }
  }
  ```

---

### **Phase 6: Final Analysis & Output**

#### **Node 16: Impact Analysis (OpenAI)**
- **Purpose**: Generates final investment insights and recommendations
- **Action**: AI creates comprehensive analysis for investors
- **Input**: Complete state with all collected information
- **AI Prompt**: "Generate final investment analysis with affected stocks, severity, and recommendations"
- **Output**:
  ```json
  {
    "severity": "high",
    "impact_timeframe": "immediate",
    "affected_companies": [
      {"name": "HDFC Bank", "symbol": "NSE:HDFCBANK", "impact": "positive"},
      {"name": "ICICI Bank", "symbol": "NSE:ICICIBANK", "impact": "positive"}
    ],
    "investment_action": "watch",
    "risk_factors": ["Interest rate volatility", "Policy implementation delays"],
    "opportunities": ["Banking sector rally", "Lending growth"],
    "summary": "RBI policy change positively impacts banking stocks. Watch for immediate price movements."
  }
  ```

#### **Node 17: Log Results**
- **Purpose**: Records complete execution results
- **Action**: Updates Google Sheets with final analysis
- **Data Saved**: Complete processing state, analysis results, performance metrics

#### **Node 18: Save to Sheets & Track Completion**
- **Purpose**: Saves final investor-ready insights and updates statistics
- **Action**: Updates investor dashboard sheet and completion metrics
- **Output**: Analysis available for investor consumption

---

## 📊 Google Sheets Structure (Single Table)

### **Comprehensive Monitoring Table**
| Session ID | Website | Article ID | Title | URL | Is Relevant to Inv. Status | Started At | Completed At |
|------------|---------|------------|-------|-----|---------------------------|------------|--------------|
| cnbc_1703123456_1 | cnbctv18.com | cnbc_001 | RBI Policy Changes | https://... | relevant | 10:00:00 | 10:02:15 |
| cnbc_1703123486_1 | cnbctv18.com | cnbc_002 | Weather Update | https://... | not_relevant | 10:30:00 | 10:30:45 |
| cnbc_1703123516_1 | cnbctv18.com | cnbc_003 | Banking Sector Rally | https://... | relevant | 11:00:00 | 11:02:30 |

**Column Descriptions:**
- **Session ID**: Unique workflow execution identifier
- **Website**: Source website being monitored  
- **Article ID**: Unique identifier for each article
- **Title**: Article headline/title
- **URL**: Direct link to the article
- **Is Relevant to Inv. Status**: Investment relevance (relevant/not_relevant/processing/error)
- **Started At**: When article processing began
- **Completed At**: When analysis finished

---

## ⚡ Flow Characteristics

### **Processing Time**
- **Average per article**: 45-60 seconds
- **Breakdown**:
  - Firecrawl: 15-20 seconds
  - AI Analysis: 20-30 seconds  
  - Sheets Updates: 5-10 seconds

### **Success Metrics**
- **Target Success Rate**: 90%+
- **Expected Daily Volume**: 50-100 articles across all websites
- **Processing Capacity**: Can handle 200+ articles/day

### **Cost Estimation**
- **OpenAI API**: ~$0.10-0.50 per article
- **Firecrawl API**: ~$0.05 per article
- **Perplexity API**: ~$0.02 per search query
- **Total**: ~$0.20-0.60 per completed article

---

## 🚨 Error Handling

### **Built-in Safeguards**
1. **API Timeout Protection**: 30-second timeouts on all external calls
2. **Rate Limiting**: Wait nodes prevent API overload
3. **Validation Checks**: Each node validates input before processing
4. **Error Logging**: All failures recorded in Google Sheets
5. **Graceful Degradation**: Workflow continues even if optional steps fail

### **Recovery Mechanisms**
- **Retry Logic**: Automatic retry for transient failures
- **State Preservation**: Can resume from last successful step
- **Manual Intervention**: Error logs enable manual debugging

---

## 🎯 Success Indicators

### **Operational Success**
- ✅ Workflows run on schedule without manual intervention
- ✅ 90%+ articles processed successfully end-to-end
- ✅ Google Sheets updated with actionable investor insights
- ✅ Processing times remain under 60 seconds per article

### **Business Success**
- ✅ Investors receive timely, relevant market insights
- ✅ Affected stocks accurately identified for each news item
- ✅ Investment recommendations help decision-making
- ✅ System scales to monitor additional websites easily

---

## 🚀 Implementation Plan

### **Week 1: Single Website MVP**
- Build MoneyControl workflow (18 nodes)
- Test end-to-end with 5-10 articles
- Setup Google Sheets integration
- Validate all AI prompts and responses

### **Week 2: Scale to Multiple Websites**
- Create Economic Times workflow
- Create Business Today workflow  
- Setup cross-workflow statistics tracking
- Implement error monitoring

### **Week 3: Production & Optimization**
- Deploy all workflows to production
- Monitor performance and tune schedules
- Optimize AI prompts based on results
- Setup alerting for failures

---

*This flow plan provides a complete blueprint for building a production-ready Indian stock market news monitoring system using n8n, with robust state management, comprehensive tracking, and investor-focused outputs.*