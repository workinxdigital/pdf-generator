# PDF Generator Service

A Flask-based service for generating professional PDF reports from Amazon product audit data.

## Features

- **Professional PDF Generation**: Creates well-formatted PDF reports using ReportLab
- **Audit Data Integration**: Works with your existing audit data structure
- **Multiple Output Formats**: Direct PDF download or base64 encoded response
- **CORS Enabled**: Can be called from your frontend application
- **Production Ready**: Uses Gunicorn for production deployment

## API Endpoints

### Health Check
```
GET /health
```
Returns service status

### Generate PDF (Direct Download)
```
POST /generate-pdf
Content-Type: application/json

{
  "id": "audit-id",
  "title": "Audit Title",
  "asin": "B08N5WRWNW",
  "marketplace": "US",
  "status": "completed",
  "createdAt": "2025-01-15T10:30:00Z",
  "listingData": { ... },
  "selectedProblems": [ ... ],
  "customComments": "...",
  "finalReport": { ... }
}
```

### Generate PDF (Base64 Response)
```
POST /generate-pdf-base64
Content-Type: application/json

[Same request body as above]
```

Returns:
```json
{
  "success": true,
  "pdf_base64": "base64_encoded_pdf_content",
  "filename": "audit_report_123_20250115_103000.pdf"
}
```

## Local Development

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

The service will run on `http://localhost:5000`

### 3. Test PDF Generation
```bash
python test_pdf.py
```

This will generate a test PDF file to verify everything works.

## Deployment Options

### Option 1: Heroku
1. Create a new Heroku app
2. Push your code to Heroku
3. The `Procfile` will automatically use Gunicorn

### Option 2: Railway
1. Connect your GitHub repository
2. Railway will automatically detect Python and install dependencies
3. Set environment variables if needed

### Option 3: Render
1. Create a new Web Service
2. Connect your repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn app:app`

### Option 4: DigitalOcean App Platform
1. Create a new app
2. Connect your repository
3. Select Python as the runtime
4. Deploy

## Environment Variables

- `PORT`: Port number (usually set by hosting platform)
- `FLASK_ENV`: Set to `production` for production deployments

## Integration with Your Frontend

Update your `useAuditAPI.tsx` to call this service instead of the Supabase Edge Function:

```typescript
const generatePDF = async (auditData: any) => {
  try {
    const response = await fetch('https://your-pdf-service.com/generate-pdf', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(auditData)
    });

    if (!response.ok) {
      throw new Error('PDF generation failed');
    }

    // For direct download
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `audit_report_${auditData.id}.pdf`;
    a.click();
    window.URL.revokeObjectURL(url);

    return { success: true };
  } catch (error) {
    console.error('PDF generation error:', error);
    throw error;
  }
};
```

## Benefits Over Supabase Edge Functions

1. **Better PDF Libraries**: ReportLab is more powerful than browser-based solutions
2. **Faster Generation**: Server-side processing is faster than client-side
3. **More Reliable**: No browser compatibility issues
4. **Better Styling**: Professional PDF layouts with tables, headers, etc.
5. **Scalability**: Can handle multiple concurrent PDF generations
6. **Cost Effective**: Often cheaper than Edge Function compute time

## Troubleshooting

### Common Issues

1. **Missing Dependencies**: Ensure all packages in `requirements.txt` are installed
2. **Port Conflicts**: Check if port 5000 is available
3. **Memory Issues**: Large PDFs may require more memory allocation
4. **Font Issues**: ReportLab uses system fonts, ensure they're available

### Testing

Always test locally first:
```bash
python test_pdf.py
```

This will generate a sample PDF to verify the service works correctly.
