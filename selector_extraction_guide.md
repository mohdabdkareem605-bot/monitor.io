# CSS Selector Extraction Guide

## Real Examples with Screenshots Instructions

### Example 1: News Website (CNBCTV18-style)

**Target**: Article titles, links, categories, dates

**Steps**:
1. Visit `https://www.cnbctv18.com/business/`
2. Right-click on any article headline
3. Click "Inspect"
4. You'll see HTML like:
```html
<article class="jsx-95506e352219bddb story-item">
  <div class="jsx-95506e352219bddb story-meta">
    <div class="jsx-95506e352219bddb article-ttl-div">
      <span class="jsx-95506e352219bddb story-cat">Business</span>
    </div>
    <h2 class="jsx-95506e352219bddb story-title">Article Title Here</h2>
    <span class="jsx-95506e352219bddb story-date">
      <time>Aug 15, 2025</time>
    </span>
  </div>
</article>
```

**Extracted Selectors**:
- **Main container**: `article.jsx-95506e352219bddb.story-item`
- **Title**: `h2[class*="story-title"]` 
- **Category**: `span[class*="story-cat"]`
- **Date**: `span.story-date > time`

### Example 2: BBC News

**Steps**:
1. Visit `https://www.bbc.com/news`
2. Right-click on a news headline
3. You'll see HTML like:
```html
<div data-testid="manchester-card">
  <h2 data-testid="card-headline">News Title</h2>
  <p data-testid="card-description">News summary...</p>
  <span data-testid="card-metadata-tag">World</span>
  <span data-testid="card-metadata-lastupdated">2 hours ago</span>
</div>
```

**Extracted Selectors**:
- **Main container**: `div[data-testid="manchester-card"]`
- **Title**: `h2[data-testid="card-headline"]`
- **Summary**: `p[data-testid="card-description"]`
- **Category**: `span[data-testid="card-metadata-tag"]`

## Common Selector Patterns

### Class-based Selectors
```css
.story-title          /* Single class */
.story-item .title    /* Nested classes */
.jsx-123abc.story     /* Multiple classes */
```

### Attribute-based Selectors
```css
[data-testid="headline"]           /* Exact match */
[class*="story"]                   /* Contains */
[href^="https://"]                 /* Starts with */
[src$=".jpg"]                      /* Ends with */
```

### Hierarchy Selectors
```css
article > h2                       /* Direct child */
.container h2                      /* Descendant */
h2 + p                            /* Adjacent sibling */
h2 ~ span                         /* General sibling */
```

## Testing Your Selectors

### Browser Console Method
```javascript
// Test if selector finds elements
document.querySelectorAll('your-selector')

// Count how many elements found
document.querySelectorAll('your-selector').length

// Get text content of first match
document.querySelector('your-selector').textContent
```

### Visual Highlighting
```javascript
// Highlight all matching elements
document.querySelectorAll('your-selector').forEach(el => {
  el.style.border = '2px solid red';
});
```

## Selector Quality Tips

### ✅ Good Selectors
- **Stable**: Use data attributes (`data-testid`) when available
- **Specific**: Target the exact content you want
- **Concise**: Not overly long or complex

### ❌ Avoid These
- **Position-dependent**: `div:nth-child(3)` (breaks when layout changes)
- **Style-dependent**: Selectors based on styling classes
- **Too generic**: `div`, `span`, `p` without qualifiers

## Multi-Selector Strategy

### Step 1: Find the Container
First, identify the repeating container for each item:
```css
article.story-item    /* Each news article */
div.post-card        /* Each blog post */
tr.data-row          /* Each table row */
```

### Step 2: Find Field Selectors
Within each container, find selectors for each field:
```css
h2.title             /* Title within container */
.author-name         /* Author within container */
time[datetime]       /* Date within container */
```

### Step 3: Test Container Selection
```javascript
// Should return multiple items (articles, posts, etc.)
document.querySelectorAll('article.story-item')
```

### Step 4: Test Field Extraction
```javascript
// Test title extraction from first container
document.querySelector('article.story-item h2.title').textContent
```

## Handling Dynamic Content

### For AJAX/JavaScript-loaded Content
1. Wait for content to load completely
2. Look for elements that appear after page load
3. Use `setInterval` to check when content appears:
```javascript
const checkContent = setInterval(() => {
  const elements = document.querySelectorAll('your-selector');
  if (elements.length > 0) {
    console.log('Content loaded!', elements);
    clearInterval(checkContent);
  }
}, 1000);
```

### For Single Page Applications (React, Vue, Angular)
- Look for `data-testid` attributes (most reliable)
- Avoid class names that look auto-generated (`jsx-123abc`)
- Use structural selectors when possible