from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
import base64
import requests
from PIL import Image as PILImage

app = Flask(__name__)
CORS(app)

class AuditPDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles for the PDF"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue
        )
        
        self.subheading_style = ParagraphStyle(
            'CustomSubheading',
            parent=self.styles['Heading3'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=12,
            textColor=colors.darkblue
        )
        
        self.body_style = ParagraphStyle(
            'CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            leading=14
        )
        
        self.bullet_style = ParagraphStyle(
            'CustomBullet',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=4,
            leftIndent=20,
            leading=14
        )

    def generate_pdf(self, audit_data):
        """Generate PDF from audit data"""
        # Create a buffer to store the PDF
        buffer = io.BytesIO()
        
        # Create the PDF document
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Add title
        title = Paragraph("Amazon Product Audit Report", self.title_style)
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Add audit metadata
        story.extend(self.add_audit_metadata(audit_data))
        story.append(Spacer(1, 20))
        
        # Add product information
        if audit_data.get('listingData'):
            story.extend(self.add_product_section(audit_data['listingData']))
            story.append(Spacer(1, 20))
        
        # Add audit results
        if audit_data.get('selectedProblems'):
            story.extend(self.add_audit_results(audit_data))
            story.append(Spacer(1, 20))
        
        # Add recommendations
        if audit_data.get('customComments'):
            story.extend(self.add_recommendations(audit_data['customComments']))
            story.append(Spacer(1, 20))
        
        # Add final report if available
        if audit_data.get('finalReport'):
            story.extend(self.add_final_report(audit_data['finalReport']))
        
        # Build the PDF
        doc.build(story)
        
        # Get the PDF content
        buffer.seek(0)
        return buffer

    def add_audit_metadata(self, audit_data):
        """Add audit metadata section"""
        elements = []
        
        # Add section heading
        elements.append(Paragraph("Audit Information", self.heading_style))
        
        # Create metadata table
        metadata = [
            ["Audit ID", audit_data.get('id', 'N/A')],
            ["Title", audit_data.get('title', 'N/A')],
            ["ASIN", audit_data.get('asin', 'N/A')],
            ["Marketplace", audit_data.get('marketplace', 'N/A')],
            ["Status", audit_data.get('status', 'N/A')],
            ["Created", audit_data.get('createdAt', 'N/A')]
        ]
        
        table = Table(metadata, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        return elements

    def add_product_section(self, listing_data):
        """Add product information section"""
        elements = []
        
        elements.append(Paragraph("Product Information", self.heading_style))
        
        # Product details
        product_info = [
            ["Product Title", listing_data.get('title', 'N/A')],
            ["Brand", listing_data.get('brand', 'N/A')],
            ["Price", listing_data.get('price', 'N/A')],
            ["Rating", str(listing_data.get('rating', 'N/A'))],
            ["Review Count", str(listing_data.get('reviewCount', 'N/A'))],
            ["Description", listing_data.get('description', 'N/A')[:100] + "..." if listing_data.get('description') and len(listing_data.get('description', '')) > 100 else listing_data.get('description', 'N/A')]
        ]
        
        table = Table(product_info, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        # Add bullet points if available
        if listing_data.get('bulletPoints'):
            elements.append(Spacer(1, 12))
            elements.append(Paragraph("Key Features:", self.subheading_style))
            
            for point in listing_data['bulletPoints'][:5]:  # Limit to first 5 points
                bullet_text = f"• {point}"
                elements.append(Paragraph(bullet_text, self.bullet_style))
        
        return elements

    def add_audit_results(self, audit_data):
        """Add audit results section"""
        elements = []
        
        elements.append(Paragraph("Audit Results", self.heading_style))
        
        if audit_data.get('selectedProblems'):
            elements.append(Paragraph("Issues Found:", self.subheading_style))
            
            for problem in audit_data['selectedProblems']:
                problem_text = f"• {problem}"
                elements.append(Paragraph(problem_text, self.bullet_style))
        
        return elements

    def add_recommendations(self, recommendations):
        """Add recommendations section"""
        elements = []
        
        elements.append(Paragraph("Recommendations", self.heading_style))
        
        # Split recommendations into paragraphs
        if recommendations:
            rec_paragraphs = recommendations.split('\n')
            for rec in rec_paragraphs:
                if rec.strip():
                    elements.append(Paragraph(rec.strip(), self.body_style))
        
        return elements

    def add_final_report(self, final_report):
        """Add final report summary"""
        elements = []
        
        elements.append(Paragraph("Final Report Summary", self.heading_style))
        
        if final_report:
            summary_data = [
                ["Total Issues", str(final_report.get('total_issues', 'N/A'))],
                ["Areas Affected", str(final_report.get('areas_affected', 'N/A'))],
                ["Improvement Potential", final_report.get('improvement_potential', 'N/A')]
            ]
            
            table = Table(summary_data, colWidths=[2*inch, 4*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            
            if final_report.get('summary'):
                elements.append(Spacer(1, 12))
                elements.append(Paragraph("Summary:", self.subheading_style))
                elements.append(Paragraph(final_report['summary'], self.body_style))
        
        return elements

# Initialize the PDF generator
pdf_generator = AuditPDFGenerator()

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "PDF Generator"})

@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    """Generate PDF from audit data"""
    try:
        # Get the audit data from request
        audit_data = request.json
        
        if not audit_data:
            return jsonify({"error": "No audit data provided"}), 400
        
        # Generate the PDF
        pdf_buffer = pdf_generator.generate_pdf(audit_data)
        
        # Create response with PDF file
        response = send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"audit_report_{audit_data.get('id', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        return response
        
    except Exception as e:
        return jsonify({"error": f"Failed to generate PDF: {str(e)}"}), 500

@app.route('/generate-pdf-base64', methods=['POST'])
def generate_pdf_base64():
    """Generate PDF and return as base64 string"""
    try:
        # Get the audit data from request
        audit_data = request.json
        
        if not audit_data:
            return jsonify({"error": "No audit data provided"}), 400
        
        # Generate the PDF
        pdf_buffer = pdf_generator.generate_pdf(audit_data)
        
        # Convert to base64
        pdf_content = pdf_buffer.getvalue()
        pdf_base64 = base64.b64encode(pdf_content).decode('utf-8')
        
        return jsonify({
            "success": True,
            "pdf_base64": pdf_base64,
            "filename": f"audit_report_{audit_data.get('id', 'unknown')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        })
        
    except Exception as e:
        return jsonify({"error": f"Failed to generate PDF: {str(e)}"}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
