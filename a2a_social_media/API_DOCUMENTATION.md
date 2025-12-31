# Content Orchestrator API Documentation

## Base URL
```
http://localhost:8001
```

## Endpoints

### 1. Process Content
**Endpoint:** `POST /process`

Process content through the orchestrator agent. The orchestrator will automatically delegate to the appropriate sub-agent based on the task type.

---

## Request Structure

### Headers
```
Content-Type: application/json
```

### Request Body Schema
```json
{
  "content": "string (required)",
  "task_type": "string (optional, default: 'summarize')"
}
```

### Parameters
| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| `content` | string | Yes | - | The text content to be processed |
| `task_type` | string | No | "summarize" | Type of task to perform (e.g., "summarize") |

### Example Request
```json
{
  "content": "Artificial intelligence (AI) is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals. Leading AI textbooks define the field as the study of intelligent agents: any device that perceives its environment and takes actions that maximize its chance of successfully achieving its goals.",
  "task_type": "summarize"
}
```

---

## Response Structure

### Success Response (200 OK)
```json
{
  "status": "string",
  "result": "string",
  "agent_used": "string"
}
```

### Response Fields
| Field | Type | Description |
|-------|------|-------------|
| `status` | string | Status of the request ("success" or "error") |
| `result` | string | The processed content/result from the agent |
| `agent_used` | string | Name of the orchestrator agent used |

### Example Success Response
```json
{
  "status": "success",
  "result": "AI is machine-demonstrated intelligence that perceives environments and takes goal-oriented actions, as studied through intelligent agents.",
  "agent_used": "content_orchestrator"
}
```

### Error Response (500 Internal Server Error)
```json
{
  "detail": "Error processing content: <error message>"
}
```

---

## Integration Examples

### 1. Frontend (JavaScript/Fetch)

```javascript
async function processContent(content, taskType = 'summarize') {
  try {
    const response = await fetch('http://localhost:8001/process', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        content: content,
        task_type: taskType
      })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    console.log('Result:', data.result);
    return data;
    
  } catch (error) {
    console.error('Error processing content:', error);
    throw error;
  }
}

// Usage
processContent('Your long text here...', 'summarize')
  .then(result => console.log(result))
  .catch(error => console.error(error));
```

### 2. Frontend (React/TypeScript)

```typescript
interface ContentRequest {
  content: string;
  task_type?: string;
}

interface ContentResponse {
  status: string;
  result: string;
  agent_used: string;
}

const processContent = async (
  content: string, 
  taskType: string = 'summarize'
): Promise<ContentResponse> => {
  const response = await fetch('http://localhost:8001/process', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      content,
      task_type: taskType
    } as ContentRequest)
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Failed to process content');
  }

  return response.json();
};

// Usage in a React component
import { useState } from 'react';

function ContentProcessor() {
  const [result, setResult] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (content: string) => {
    setLoading(true);
    try {
      const response = await processContent(content);
      setResult(response.result);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    // Your component JSX
  );
}
```

### 3. Frontend (Axios)

```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8001';

async function processContent(content, taskType = 'summarize') {
  try {
    const response = await axios.post(`${API_BASE_URL}/process`, {
      content: content,
      task_type: taskType
    });

    return response.data;
  } catch (error) {
    if (error.response) {
      // Server responded with error
      console.error('Error:', error.response.data.detail);
    } else if (error.request) {
      // No response received
      console.error('No response from server');
    } else {
      console.error('Error:', error.message);
    }
    throw error;
  }
}

// Usage
processContent('Your text here...', 'summarize')
  .then(data => {
    console.log('Status:', data.status);
    console.log('Result:', data.result);
    console.log('Agent:', data.agent_used);
  })
  .catch(error => console.error(error));
```

### 4. Microservice (Python/Requests)

```python
import requests
from typing import Dict, Optional

API_BASE_URL = "http://localhost:8001"

def process_content(
    content: str, 
    task_type: str = "summarize"
) -> Dict:
    """
    Process content through the orchestrator API.
    
    Args:
        content: Text content to process
        task_type: Type of task (default: "summarize")
    
    Returns:
        Dict containing status, result, and agent_used
    
    Raises:
        requests.exceptions.RequestException: If API call fails
    """
    url = f"{API_BASE_URL}/process"
    
    payload = {
        "content": content,
        "task_type": task_type
    }
    
    try:
        response = requests.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30  # 30 second timeout
        )
        response.raise_for_status()  # Raise exception for 4xx/5xx
        
        return response.json()
        
    except requests.exceptions.RequestException as e:
        print(f"Error calling API: {e}")
        raise

# Usage
if __name__ == "__main__":
    content = "Your long text content here..."
    
    try:
        result = process_content(content, "summarize")
        print(f"Status: {result['status']}")
        print(f"Result: {result['result']}")
        print(f"Agent: {result['agent_used']}")
    except Exception as e:
        print(f"Failed to process content: {e}")
```

### 5. Microservice (Python/aiohttp - Async)

```python
import aiohttp
import asyncio
from typing import Dict

API_BASE_URL = "http://localhost:8001"

async def process_content_async(
    content: str,
    task_type: str = "summarize"
) -> Dict:
    """
    Asynchronously process content through the orchestrator API.
    """
    url = f"{API_BASE_URL}/process"
    
    payload = {
        "content": content,
        "task_type": task_type
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"}
        ) as response:
            if response.status != 200:
                error = await response.json()
                raise Exception(f"API Error: {error.get('detail')}")
            
            return await response.json()

# Usage
async def main():
    content = "Your text content here..."
    
    try:
        result = await process_content_async(content)
        print(f"Result: {result['result']}")
    except Exception as e:
        print(f"Error: {e}")

# Run
asyncio.run(main())
```

### 6. Microservice (Node.js/Express)

```javascript
const express = require('express');
const axios = require('axios');

const app = express();
const ORCHESTRATOR_API = 'http://localhost:8001';

app.use(express.json());

app.post('/api/process', async (req, res) => {
  const { content, taskType = 'summarize' } = req.body;

  try {
    const response = await axios.post(`${ORCHESTRATOR_API}/process`, {
      content: content,
      task_type: taskType
    });

    res.json({
      success: true,
      data: response.data
    });

  } catch (error) {
    console.error('Orchestrator API error:', error.message);
    res.status(500).json({
      success: false,
      error: error.response?.data?.detail || 'Failed to process content'
    });
  }
});

app.listen(3000, () => {
  console.log('Microservice running on port 3000');
});
```

### 7. cURL Command

```bash
# Basic request
curl -X POST http://localhost:8001/process \
  -H "Content-Type: application/json" \
  -d '{"content": "Your text content here...", "task_type": "summarize"}'

# With pretty-printed output
curl -X POST http://localhost:8001/process \
  -H "Content-Type: application/json" \
  -d '{"content": "Artificial intelligence is transforming the world...", "task_type": "summarize"}' \
  | jq '.'
```

### 8. PowerShell

```powershell
# Using Invoke-RestMethod
$body = @{
    content = "Your text content here..."
    task_type = "summarize"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:8001/process" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"

Write-Host "Status: $($response.status)"
Write-Host "Result: $($response.result)"
Write-Host "Agent: $($response.agent_used)"
```

---

## Additional Endpoints

### Health Check
**Endpoint:** `GET /health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy"
}
```

### Root Info
**Endpoint:** `GET /`

Get API information and available endpoints.

**Response:**
```json
{
  "message": "Content Orchestrator API",
  "endpoints": {
    "/process": "POST - Process content through the orchestrator",
    "/health": "GET - Health check"
  }
}
```

---

## Error Handling

### Common Error Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 422 | Validation Error (invalid request body) |
| 500 | Internal Server Error |

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

### Example Error Scenarios

**Missing required field:**
```json
{
  "detail": [
    {
      "loc": ["body", "content"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

**Processing error:**
```json
{
  "detail": "Error processing content: Agent execution failed"
}
```

---

## Best Practices

1. **Timeout Handling**: Set appropriate timeouts (recommended: 30-60 seconds) as agent processing may take time
2. **Error Handling**: Always wrap API calls in try-catch blocks
3. **Content Length**: For very large content, consider chunking or streaming
4. **Rate Limiting**: Implement rate limiting on the client side if making multiple requests
5. **Environment Variables**: Use environment variables for API base URL in production
6. **CORS**: For frontend applications, ensure CORS is properly configured if API and frontend are on different domains

---

## Environment Configuration

For production deployment, update the base URL:

**Frontend (.env):**
```env
VITE_API_URL=https://your-api-domain.com
# or for React
REACT_APP_API_URL=https://your-api-domain.com
```

**Python Microservice:**
```python
import os
API_BASE_URL = os.getenv("ORCHESTRATOR_API_URL", "http://localhost:8001")
```

**Node.js Microservice:**
```javascript
const API_BASE_URL = process.env.ORCHESTRATOR_API_URL || 'http://localhost:8001';
```
