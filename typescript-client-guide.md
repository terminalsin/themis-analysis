# TypeScript Client Implementation Guide

This guide shows how to implement a TypeScript client to interact with the Python Temporal workflows for video analysis.

## Prerequisites

1. **Temporal Server**: Make sure Temporal server is running locally on `localhost:7233`
2. **Python Worker**: The Python worker must be running to process workflows
3. **Node.js**: Install Node.js and npm/yarn

## Setup

### 1. Install Dependencies

```bash
npm init -y
npm install @temporalio/client @temporalio/common
npm install -D typescript @types/node ts-node
```

### 2. TypeScript Configuration

Create `tsconfig.json`:

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "module": "commonjs",
    "lib": ["ES2020"],
    "outDir": "./dist",
    "rootDir": "./src",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true
  },
  "include": ["src/**/*"],
  "exclude": ["node_modules", "dist"]
}
```

### 3. Package.json Scripts

Add to your `package.json`:

```json
{
  "scripts": {
    "build": "tsc",
    "start": "ts-node src/client.ts",
    "dev": "ts-node --watch src/client.ts"
  }
}
```

## Implementation

### 1. Type Definitions

Create `src/types.ts`:

```typescript
// Data models matching Python Pydantic models
export interface TimelineDetail {
  timestamp: string;
  description: string;
}

export interface PartyDetail {
  party: "self" | "other";
  at_fault: boolean;
}

export interface AccidentReport {
  timeline: TimelineDetail[];
  parties: PartyDetail[];
  resolution: "self-at-fault" | "other-at-fault" | "both_at_fault" | "no-fault";
  resolution_details: string;
}

export interface UploadResult {
  file_id: string;
  file_name: string;
}

export interface AnalysisResult {
  file_id: string;
  report: AccidentReport;
}
```

### 2. Client Implementation

Create `src/client.ts`:

```typescript
import { Client, Connection } from '@temporalio/client';
import { UploadResult, AnalysisResult } from './types';

export class VideoAnalysisClient {
  private client: Client;

  constructor(client: Client) {
    this.client = client;
  }

  /**
   * Create a new client instance
   */
  static async create(address = 'localhost:7233'): Promise<VideoAnalysisClient> {
    const connection = await Connection.connect({ address });
    const client = new Client({ connection });
    return new VideoAnalysisClient(client);
  }

  /**
   * Upload a file to Gemini
   * @param filePath Path to the file to upload
   * @param workflowId Optional unique workflow ID
   * @returns Promise resolving to upload result
   */
  async uploadFile(filePath: string, workflowId?: string): Promise<UploadResult> {
    const handle = await this.client.start('UploadWorkflow', {
      args: [filePath],
      taskQueue: 'video-analysis-queue',
      workflowId: workflowId || `upload-${Date.now()}`,
    });

    return await handle.result() as UploadResult;
  }

  /**
   * Analyze an uploaded file
   * @param fileId The Gemini file ID from upload
   * @param workflowId Optional unique workflow ID
   * @returns Promise resolving to analysis result
   */
  async analyzeFile(fileId: string, workflowId?: string): Promise<AnalysisResult> {
    const handle = await this.client.start('AnalysisWorkflow', {
      args: [fileId],
      taskQueue: 'video-analysis-queue',
      workflowId: workflowId || `analysis-${Date.now()}`,
    });

    return await handle.result() as AnalysisResult;
  }

  /**
   * Upload and analyze a file in sequence
   * @param filePath Path to the file to upload and analyze
   * @returns Promise resolving to analysis result
   */
  async uploadAndAnalyze(filePath: string): Promise<AnalysisResult> {
    // Step 1: Upload the file
    const uploadResult = await this.uploadFile(filePath);
    console.log(`File uploaded with ID: ${uploadResult.file_id}`);

    // Step 2: Analyze the uploaded file
    const analysisResult = await this.analyzeFile(uploadResult.file_id);
    console.log('Analysis completed');

    return analysisResult;
  }

  /**
   * Get workflow status by ID
   */
  async getWorkflowStatus(workflowId: string) {
    const handle = this.client.getHandle(workflowId);
    return await handle.describe();
  }

  /**
   * Cancel a workflow
   */
  async cancelWorkflow(workflowId: string) {
    const handle = this.client.getHandle(workflowId);
    await handle.cancel();
  }
}
```

### 3. Usage Examples

Create `src/examples.ts`:

```typescript
import { VideoAnalysisClient } from './client';

async function basicUploadExample() {
  const client = await VideoAnalysisClient.create();
  
  try {
    // Upload a file
    const uploadResult = await client.uploadFile('./video.mp4');
    console.log('Upload result:', uploadResult);
    
  } catch (error) {
    console.error('Upload failed:', error);
  }
}

async function basicAnalysisExample() {
  const client = await VideoAnalysisClient.create();
  
  try {
    // Analyze a file (assuming you have a file ID)
    const fileId = 'files/your-file-id-here';
    const analysisResult = await client.analyzeFile(fileId);
    console.log('Analysis result:', analysisResult.report);
    
  } catch (error) {
    console.error('Analysis failed:', error);
  }
}

async function fullWorkflowExample() {
  const client = await VideoAnalysisClient.create();
  
  try {
    // Upload and analyze in one go
    const result = await client.uploadAndAnalyze('./compressed.mp4');
    
    console.log('Final Analysis Report:');
    console.log('Timeline:', result.report.timeline);
    console.log('Parties:', result.report.parties);
    console.log('Resolution:', result.report.resolution);
    console.log('Details:', result.report.resolution_details);
    
  } catch (error) {
    console.error('Workflow failed:', error);
  }
}

async function parallelProcessingExample() {
  const client = await VideoAnalysisClient.create();
  
  const filePaths = ['./video1.mp4', './video2.mp4', './video3.mp4'];
  
  try {
    // Upload all files in parallel
    const uploadPromises = filePaths.map((path, index) => 
      client.uploadFile(path, `upload-batch-${index}`)
    );
    
    const uploadResults = await Promise.all(uploadPromises);
    console.log('All uploads completed:', uploadResults);
    
    // Analyze all files in parallel
    const analysisPromises = uploadResults.map((result, index) => 
      client.analyzeFile(result.file_id, `analysis-batch-${index}`)
    );
    
    const analysisResults = await Promise.all(analysisPromises);
    console.log('All analyses completed');
    
    // Process results
    analysisResults.forEach((result, index) => {
      console.log(`\n--- Analysis ${index + 1} ---`);
      console.log('Resolution:', result.report.resolution);
      console.log('Timeline events:', result.report.timeline.length);
    });
    
  } catch (error) {
    console.error('Batch processing failed:', error);
  }
}

// Run examples
async function main() {
  console.log('Running video analysis examples...\n');
  
  await basicUploadExample();
  await basicAnalysisExample();
  await fullWorkflowExample();
  await parallelProcessingExample();
}

if (require.main === module) {
  main().catch(console.error);
}
```

### 4. Advanced Features

Create `src/advanced-client.ts`:

```typescript
import { VideoAnalysisClient } from './client';
import { WorkflowHandle } from '@temporalio/client';

export class AdvancedVideoAnalysisClient extends VideoAnalysisClient {
  
  /**
   * Monitor workflow progress with callbacks
   */
  async uploadWithProgress(
    filePath: string,
    onProgress?: (status: string) => void
  ): Promise<UploadResult> {
    const workflowId = `upload-monitored-${Date.now()}`;
    
    const handle = await this.client.start('UploadWorkflow', {
      args: [filePath],
      taskQueue: 'video-analysis-queue',
      workflowId,
    });

    // Poll for status updates
    const pollInterval = setInterval(async () => {
      try {
        const status = await handle.describe();
        onProgress?.(status.status.name);
      } catch (error) {
        console.warn('Status check failed:', error);
      }
    }, 1000);

    try {
      const result = await handle.result() as UploadResult;
      clearInterval(pollInterval);
      onProgress?.('COMPLETED');
      return result;
    } catch (error) {
      clearInterval(pollInterval);
      onProgress?.('FAILED');
      throw error;
    }
  }

  /**
   * Batch process multiple files with concurrency control
   */
  async batchProcess(
    filePaths: string[],
    maxConcurrency = 3
  ): Promise<AnalysisResult[]> {
    const results: AnalysisResult[] = [];
    
    for (let i = 0; i < filePaths.length; i += maxConcurrency) {
      const batch = filePaths.slice(i, i + maxConcurrency);
      
      const batchPromises = batch.map(async (filePath, index) => {
        const globalIndex = i + index;
        console.log(`Processing file ${globalIndex + 1}/${filePaths.length}: ${filePath}`);
        
        return await this.uploadAndAnalyze(filePath);
      });
      
      const batchResults = await Promise.all(batchPromises);
      results.push(...batchResults);
      
      console.log(`Batch ${Math.floor(i / maxConcurrency) + 1} completed`);
    }
    
    return results;
  }

  /**
   * Retry failed workflows with exponential backoff
   */
  async uploadWithRetry(
    filePath: string,
    maxRetries = 3,
    baseDelay = 1000
  ): Promise<UploadResult> {
    let lastError: Error;
    
    for (let attempt = 1; attempt <= maxRetries; attempt++) {
      try {
        return await this.uploadFile(filePath, `upload-retry-${Date.now()}-${attempt}`);
      } catch (error) {
        lastError = error as Error;
        
        if (attempt === maxRetries) {
          throw new Error(`Upload failed after ${maxRetries} attempts: ${lastError.message}`);
        }
        
        const delay = baseDelay * Math.pow(2, attempt - 1);
        console.log(`Upload attempt ${attempt} failed, retrying in ${delay}ms...`);
        await new Promise(resolve => setTimeout(resolve, delay));
      }
    }
    
    throw lastError!;
  }
}
```

## Running the System

### 1. Start Temporal Server

```bash
# Using Temporal CLI
temporal server start-dev

# Or using Docker
docker run --rm -p 7233:7233 -p 8233:8233 temporalio/auto-setup:latest
```

### 2. Start Python Worker

```bash
cd /path/to/python/project
python worker.py
```

### 3. Run TypeScript Client

```bash
npm run start
# or
npm run dev  # for development with auto-reload
```

## Error Handling

The workflows include built-in retry policies, but you should also handle errors in your TypeScript client:

```typescript
async function robustExample() {
  const client = await VideoAnalysisClient.create();
  
  try {
    const result = await client.uploadAndAnalyze('./video.mp4');
    console.log('Success:', result);
  } catch (error) {
    if (error.message.includes('timeout')) {
      console.error('Workflow timed out - file might be too large');
    } else if (error.message.includes('file not found')) {
      console.error('File does not exist');
    } else {
      console.error('Unexpected error:', error);
    }
  }
}
```

## Best Practices

1. **Unique Workflow IDs**: Always use unique workflow IDs to avoid conflicts
2. **Error Handling**: Implement proper error handling and retries
3. **Monitoring**: Monitor workflow status for long-running operations
4. **Resource Management**: Be mindful of file sizes and processing limits
5. **Concurrency**: Use batch processing for multiple files
6. **Timeouts**: Set appropriate timeouts for your use case

## Troubleshooting

- **Connection Issues**: Ensure Temporal server is running on the correct port
- **Worker Not Found**: Make sure the Python worker is running and connected
- **File Upload Fails**: Check file permissions and Gemini API credentials
- **Timeout Errors**: Increase timeout values for large files or slow networks
