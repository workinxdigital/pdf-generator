#!/usr/bin/env python3
"""
Test script for PDF generation
Run this to test if the PDF generator works locally
"""

import json
from app import pdf_generator

def test_pdf_generation():
    """Test PDF generation with sample data"""
    
    # Sample audit data
    sample_audit = {
        "id": "test-123",
        "title": "Sample Product Audit",
        "asin": "B08N5WRWNW",
        "marketplace": "US",
        "status": "completed",
        "createdAt": "2025-01-15T10:30:00Z",
        "listingData": {
            "title": "Sample Product Title",
            "brand": "Sample Brand",
            "price": "$29.99",
            "rating": 4.5,
            "reviewCount": 1250,
            "description": "This is a sample product description that shows how the PDF generator handles longer text content.",
            "bulletPoints": [
                "High-quality materials",
                "Easy to use",
                "Great value for money",
                "Fast shipping available",
                "Excellent customer support"
            ]
        },
        "selectedProblems": [
            "Missing lifestyle images",
            "Bullet points could be more compelling",
            "Description needs more keywords"
        ],
        "customComments": "This product has good potential but needs optimization in several areas. Focus on improving visual content and keyword optimization.",
        "finalReport": {
            "total_issues": 3,
            "areas_affected": 2,
            "improvement_potential": "MODERATE",
            "summary": "Product shows promise but requires optimization in image content and keyword strategy."
        }
    }
    
    try:
        print("Testing PDF generation...")
        
        # Generate PDF
        pdf_buffer = pdf_generator.generate_pdf(sample_audit)
        
        # Save to file
        output_filename = "test_audit_report.pdf"
        with open(output_filename, "wb") as f:
            f.write(pdf_buffer.getvalue())
        
        print(f"✅ PDF generated successfully: {output_filename}")
        print(f"📄 File size: {len(pdf_buffer.getvalue())} bytes")
        
        return True
        
    except Exception as e:
        print(f"❌ PDF generation failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("🧪 Testing PDF Generator...")
    success = test_pdf_generation()
    
    if success:
        print("\n🎉 All tests passed! PDF generator is working correctly.")
    else:
        print("\n💥 Tests failed. Please check the error messages above.")
