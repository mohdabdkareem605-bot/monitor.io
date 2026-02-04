# Monitor.io User Guide

## Overview

Monitor.io is a powerful and simple website monitoring system designed to track changes on web pages and extract structured data. It's optimized for automation tools like n8n and provides immediate results without complex setup.

### Key Features
- **URL-Only Requests**: Simple HTTP requests with just a URL
- **Configuration-Based**: All website settings managed in `config.yaml`
- **Smart Extraction**: CSS selectors and multi-field data extraction
- **Change Detection**: Only returns newly added content items
- **Anti-Bot Protection Bypass**: Advanced headers to access protected websites
- **Immediate Results**: Real-time processing without background jobs

---

## Quick Start

### 1. Start the Server
```bash
python main.py
```
The server will start on `http://localhost:8000` by default.

### 2. Make Your First Request
```bash
curl -X POST http://localhost:8000/monitor \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.cnbctv18.com/business/"}'
```

### 3. View Results
The API will return a JSON response with newly detected content items.

---

## API Endpoints

### 🔍 Monitor Endpoint
**`POST /monitor`**

Monitor a website for changes and return newly added items.

#### Request Format
```json
{
  "url": "https://example.com"
}
```

#### Response Format
```json
{
  "url": "https://example.com",
  "timestamp": "2025-08-16T04:51:44.441626",
  "new_items": [
    {
      "index": 0,
      "text": "Article title and content",
      "html": "<div>Raw HTML content</div>",
      "href": "https://example.com/article-link",
      "extracted_at": "2025-08-16T04:51:44.404290",
      "title": "Extracted article title",
      "url": "https://example.com/article-url", 
      "category": "Business",
      "date": "15 Aug 2025",
      "summary": "Article summary"
    }
  ],
  "total_items": 25,
  "changed": true,
  "previous_fingerprint": "abc123...",
  "current_fingerprint": "def456..."
}
```

#### Response Fields
- **`new_items`**: Array of newly detected content items
- **`total_items`**: Total items currently on the website
- **`changed`**: Boolean indicating if any changes were detected
- **`fingerprint`**: Hash for change detection

#### Error Response (404)
```json
{
  "detail": {
    "error": "WEBSITE_NOT_CONFIGURED",
    "message": "Website URL 'https://example.com' is not configured in config.yaml",
    "timestamp": "2025-08-16T04:47:39.803342",
    "url": "https://example.com"
  }
}
```

### ❤️ Health Check
**`GET /health`**

Check if the service is running.

#### Response
```json
{
  "status": "healthy",
  "timestamp": "2025-08-16T04:46:45.870571",
  "version": "1.0.0"
}
```

### 📊 Statistics
**`GET /stats`**

Get system statistics and database information.

#### Response
```json
{
  "total_websites": 2,
  "total_items": 47,
  "oldest_website": "2025-08-15T10:30:00.000000",
  "last_update": "2025-08-16T04:51:44.441626",
  "database_path": "monitor.db"
}
```

---

## Configuration

### Website Configuration (`config.yaml`)

All monitored websites are configured in the `predefined_websites` section:

```yaml
predefined_websites:
  - name: "CNBCTV18 Business"
    url: "https://www.cnbctv18.com/business/"
    css_selector: "article.jsx-95506e352219bddb.story-item"
    multi_selector:
      main: "article.jsx-95506e352219bddb.story-item"
      mappings:
        title: "h2[class*=\"story-title\"]"
        url: "@href"
        category: "span[class*=\"story-cat\"]"
        date: "span.story-date > time"
        summary: "p[class*=\"story-desc\"]"
        text: "text"
    description: "Monitor CNBCTV18 business news articles"
```

### Configuration Fields

#### Required Fields
- **`name`**: Human-readable name for the website
- **`url`**: Exact URL to monitor (must match request URL)
- **`css_selector`**: CSS selector for extracting content
- **`description`**: Brief description of what's being monitored

#### Optional Fields
- **`multi_selector`**: Advanced extraction configuration
  - **`main`**: Main container CSS selector
  - **`mappings`**: Field mappings for structured data extraction

### Multi-Selector Mappings

Extract specific fields from each content item:

- **`title`**: Article/item title
- **`url`**: Link URL (use `@href` for href attribute)
- **`category`**: Content category/section
- **`date`**: Publication date
- **`summary`**: Article summary/description
- **`text`**: Full text content
- **Custom fields**: Any field name you want

### Adding New Websites

1. **Find CSS Selectors**: Use browser developer tools to identify selectors
2. **Add to Config**: Add website configuration to `config.yaml`
3. **Restart Server**: Restart to load new configuration
4. **Test**: Make a request to verify extraction

#### Example CSS Selector Discovery
```html
<!-- Website HTML -->
<article class="news-item">
  <h2 class="title">Article Title</h2>
  <p class="summary">Article summary...</p>
  <time class="date">2025-08-16</time>
</article>
```

```yaml
# Configuration
css_selector: "article.news-item"
multi_selector:
  main: "article.news-item"
  mappings:
    title: "h2.title"
    summary: "p.summary"
    date: "time.date"
    text: "text"
```

---

## Usage Examples

### Basic cURL Examples

#### Monitor CNBC Business News
```bash
curl -X POST http://localhost:8000/monitor \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.cnbctv18.com/business/"}'
```

#### Monitor Business Standard News
```bash
curl -X POST http://localhost:8000/monitor \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.business-standard.com/industry/news"}'
```

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Get Statistics
```bash
curl http://localhost:8000/stats
```

### Python Examples

#### Basic Monitoring
```python
import requests

response = requests.post(
    "http://localhost:8000/monitor",
    json={"url": "https://www.cnbctv18.com/business/"},
    headers={"Content-Type": "application/json"}
)

result = response.json()
print(f"Found {len(result['new_items'])} new items")

for item in result['new_items']:
    print(f"- {item['title']}")
```

#### Error Handling
```python
import requests

try:
    response = requests.post(
        "http://localhost:8000/monitor",
        json={"url": "https://unconfigured-site.com"},
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 404:
        error = response.json()
        print(f"Error: {error['detail']['message']}")
    elif response.status_code == 200:
        result = response.json()
        print(f"Success: {len(result['new_items'])} new items")
    
except requests.exceptions.ConnectionError:
    print("Server is not running")
```

### n8n Integration

#### HTTP Request Node Configuration
- **Method**: `POST`
- **URL**: `http://localhost:8000/monitor`
- **Headers**: `Content-Type: application/json`
- **Body**:
```json
{
  "url": "https://www.cnbctv18.com/business/"
}
```

#### Processing Results in n8n
The response will contain an array of `new_items`. You can:
- Filter items by category or date
- Send notifications for new items
- Store items in a database
- Forward to other systems

---

## Understanding Results

### Content Items Structure

Each content item contains:

```json
{
  "index": 0,                                    // Order in extraction
  "text": "Full text content",                   // Extracted text
  "html": "<div>Raw HTML</div>",                // Original HTML
  "href": "https://example.com/link",           // Link URL (if available)
  "extracted_at": "2025-08-16T04:51:44.404290", // Extraction timestamp
  
  // Multi-selector fields (if configured)
  "title": "Article Title",                     // Extracted title
  "url": "https://example.com/article",         // Extracted URL
  "category": "Business",                       // Extracted category
  "date": "15 Aug 2025",                       // Extracted date
  "summary": "Article summary..."               // Extracted summary
}
```

### Change Detection

The system uses fingerprinting to detect changes:

- **`fingerprint`**: Hash of all content on the page
- **`changed`**: `true` if fingerprint changed since last check
- **`new_items`**: Only items that weren't present in the previous check

#### First Run
- All items are considered "new"
- Establishes baseline fingerprint

#### Subsequent Runs
- Only newly added items are returned
- Existing items are filtered out

---

## Server Configuration

### Configuration File (`config.yaml`)

#### Server Settings
```yaml
server:
  host: 0.0.0.0          # Bind address (0.0.0.0 for all interfaces)
  port: 8000              # HTTP port
  debug: false            # Debug mode
  title: "Monitor.io Simplified API"
  version: "1.0.0"
```

#### Monitoring Settings
```yaml
monitoring:
  request_timeout: 30     # HTTP request timeout in seconds
  user_agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
```

#### Database Settings
```yaml
database:
  path: "monitor.db"      # SQLite database file path
```

#### Logging Settings
```yaml
logging:
  level: "INFO"           # Log level: DEBUG, INFO, WARNING, ERROR
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: null              # Log file path (null = stdout only)
```

### Environment Variable Overrides

You can override configuration using environment variables:

```bash
export MONITOR_HOST=127.0.0.1
export MONITOR_PORT=9000
export MONITOR_DEBUG=true
export MONITOR_DB_PATH=/custom/path/monitor.db
export MONITOR_REQUEST_TIMEOUT=60
export MONITOR_LOG_LEVEL=DEBUG
export MONITOR_LOG_FILE=/var/log/monitor.log
```

---

## Troubleshooting

### Common Issues

#### 1. Server Not Starting
**Error**: `Address already in use`
**Solution**: Change port in `config.yaml` or kill existing process
```bash
# Find process using port 8000
netstat -ano | findstr :8000
# Kill process by PID
taskkill /PID <pid> /F
```

#### 2. Website Not Configured (404)
**Error**: `Website URL is not configured in config.yaml`
**Solution**: Add the website to `predefined_websites` section and restart server

#### 3. No Items Extracted
**Possible Causes**:
- Wrong CSS selector
- Website structure changed
- Website blocking requests (403 error)

**Solutions**:
- Verify CSS selector in browser developer tools
- Update selector in configuration
- Check if website has anti-bot protection

#### 4. 403 Forbidden Errors
**Solution**: The system includes advanced anti-bot bypass headers, but some sites may still block requests. Check server logs for details.

### Debugging Tips

#### 1. Test CSS Selectors
Use browser developer tools:
1. Right-click on content → Inspect
2. In Console, test selector: `document.querySelectorAll('your-selector')`
3. Verify selector matches desired elements

#### 2. Check Server Logs
Monitor server output for detailed error messages:
```bash
python main.py
# Watch for log messages during requests
```

#### 3. Test with cURL
Test endpoints directly:
```bash
# Test health
curl http://localhost:8000/health

# Test monitoring with verbose output
curl -v -X POST http://localhost:8000/monitor \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### Logs Analysis

Common log messages:

```
INFO - Processing monitor request: https://example.com with selector 'div.content'
INFO - Monitored https://example.com: 5 total items, 2 new
ERROR - Website not configured: https://example.com
ERROR - HTTP error fetching https://example.com: 403 Client Error
```

---

## Best Practices

### 1. Configuration Management
- Keep `config.yaml` in version control
- Use descriptive names for website configurations
- Test selectors thoroughly before deployment
- Document custom field mappings

### 2. Monitoring Frequency
- Don't monitor too frequently (respect website resources)
- Implement delays between requests to same domain
- Consider website update patterns

### 3. Error Handling
- Always check response status codes
- Handle network timeouts gracefully
- Log monitoring failures for investigation
- Implement retry logic for temporary failures

### 4. Data Processing
- Filter `new_items` based on your requirements
- Store monitoring results for historical analysis
- Implement deduplication based on content fingerprints
- Consider data retention policies

### 5. Security
- Run server behind reverse proxy for production
- Implement rate limiting
- Monitor for abuse
- Keep monitoring targets ethical and legal

---

## Advanced Usage

### Custom Field Extraction

Extract any data using CSS selectors:

```yaml
mappings:
  title: "h1, h2, h3"              # Multiple selectors
  price: ".price-value"            # Price data
  rating: ".rating-stars"          # Ratings
  author: ".author-name"           # Author information
  tags: ".tag-list .tag"          # Multiple tags
  image: "img@src"                # Image URLs
  link: "a@href"                  # Link URLs
  custom_field: ".specific-data"   # Any custom data
```

### Complex Selectors

Use advanced CSS selectors:

```yaml
mappings:
  title: "article h2:first-child"                    # First h2 in article
  category: ".meta .category:nth-child(2)"           # Second category
  date: "[data-timestamp]@data-timestamp"            # Data attributes
  content: ".content p:not(.disclaimer)"             # Exclude disclaimers
  link: "a[href*='/articles/']@href"                # Links containing text
```

### Conditional Extraction

Handle optional fields gracefully:

```yaml
mappings:
  title: "h1, h2, .title"         # Fallback selectors
  date: "time, .date, .timestamp"  # Multiple date formats
  author: ".author, .by-line, .writer"  # Different author fields
```

---

## Integration Examples

### Slack Notifications (n8n)
1. **HTTP Request**: Monitor website
2. **IF Node**: Check if `new_items.length > 0`
3. **Slack Node**: Send notification with new items

### Database Storage (n8n)
1. **HTTP Request**: Monitor website  
2. **Set Node**: Transform data structure
3. **Database Node**: Store new items

### Email Alerts (Python)
```python
import requests
import smtplib
from email.mime.text import MIMEText

# Monitor website
response = requests.post("http://localhost:8000/monitor", 
                        json={"url": "https://example.com"})
result = response.json()

# Send email if new items found
if result['new_items']:
    message = f"Found {len(result['new_items'])} new items:\n\n"
    for item in result['new_items']:
        message += f"- {item['title']}\n"
    
    # Send email (configure SMTP settings)
    msg = MIMEText(message)
    msg['Subject'] = 'Website Monitoring Alert'
    # ... send email
```

---

## Performance Considerations

### Resource Usage
- **Memory**: ~50MB base + content caching
- **CPU**: Low, peaks during HTML parsing
- **Network**: Depends on monitored websites
- **Storage**: SQLite database grows with content

### Scaling
- Single server handles 100+ websites
- Consider multiple instances for heavy loads
- Database can handle millions of content items
- Monitor disk space for database growth

### Optimization Tips
- Use specific CSS selectors (faster parsing)
- Monitor fewer fields if not needed
- Implement monitoring schedules
- Clean old data periodically

---

## API Documentation

### OpenAPI/Swagger
Access interactive API documentation at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Response Status Codes
- **200**: Success - monitoring completed
- **404**: Website not configured
- **500**: Server error (network issues, parsing errors)
- **422**: Invalid request format

---

## Support and Development

### Getting Help
1. Check this user guide
2. Review server logs for error details
3. Test with simple websites first
4. Verify configuration syntax

### Contributing
- Report issues with detailed logs
- Submit configuration examples
- Share successful website patterns
- Suggest feature improvements

---

## Appendix

### Sample Website Configurations

#### News Websites
```yaml
# BBC News
- name: "BBC News"
  url: "https://www.bbc.com/news"
  css_selector: "div[data-testid=\"manchester-card\"]"
  multi_selector:
    main: "div[data-testid=\"manchester-card\"]"
    mappings:
      title: "h2[data-testid=\"card-headline\"]"
      summary: "p[data-testid=\"card-description\"]"
      category: "span[data-testid=\"card-metadata-tag\"]"
      date: "span[data-testid=\"card-metadata-lastupdated\"]"
```

#### E-commerce
```yaml
# Product Listings
- name: "Product Monitor"
  url: "https://example-store.com/products"
  css_selector: ".product-item"
  multi_selector:
    main: ".product-item"
    mappings:
      title: ".product-name"
      price: ".price-current"
      discount: ".price-discount"
      rating: ".rating-value"
      availability: ".stock-status"
      image: ".product-image img@src"
      link: ".product-link@href"
```

#### Forums/Blogs
```yaml
# Forum Posts
- name: "Forum Monitor"
  url: "https://example-forum.com/latest"
  css_selector: ".topic-row"
  multi_selector:
    main: ".topic-row"
    mappings:
      title: ".topic-title a"
      author: ".topic-author"
      replies: ".reply-count"
      date: ".last-post-date"
      link: ".topic-title a@href"
```

### Error Codes Reference

| Code | Error Type | Description | Solution |
|------|------------|-------------|----------|
| WEBSITE_NOT_CONFIGURED | 404 | URL not in config | Add to config.yaml |
| MONITORING_ERROR | 500 | HTTP/parsing error | Check logs, verify URL |
| INTERNAL_ERROR | 500 | Unexpected error | Check server logs |

---

**Happy Monitoring!** 🚀

Monitor.io provides a simple yet powerful way to track website changes. Whether you're monitoring news sites, e-commerce platforms, or any web content, this system gives you immediate, structured results perfect for automation workflows.