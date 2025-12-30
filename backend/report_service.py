"""
PDF Report generation service for analytics
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from io import BytesIO
from typing import List, Dict
import os


class ReportGenerator:
    """Generate PDF reports for analytics data"""
    
    @staticmethod
    def generate_analytics_report(
        user_email: str,
        start_date: str,
        end_date: str,
        trends_data: List[Dict],
        threats_data: List[Dict],
        summary_stats: Dict
    ) -> bytes:
        """
        Generate a PDF report with analytics data
        
        Args:
            user_email: Email of the user requesting the report
            start_date: Start date of the analysis period
            end_date: End date of the analysis period
            trends_data: List of trend data points
            threats_data: List of threat categories
            summary_stats: Summary statistics
        
        Returns:
            PDF file as bytes
        """
        # Create PDF in memory
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        
        # Container for PDF elements
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6
        )
        
        # Title
        elements.append(Paragraph("FraudSense Analytics Report", title_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Report metadata
        metadata_data = [
            ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['User Email:', user_email],
            ['Analysis Period:', f'{start_date} to {end_date}'],
        ]
        
        metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
        metadata_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a2e')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
        ]))
        elements.append(metadata_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary Statistics
        elements.append(Paragraph("Summary Statistics", heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Analyses', str(summary_stats.get('total_analyses', 0))],
            ['High Risk', str(summary_stats.get('high_risk_count', 0))],
            ['Suspicious', str(summary_stats.get('suspicious_count', 0))],
            ['Safe', str(summary_stats.get('safe_count', 0))],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Trends Data
        elements.append(Paragraph("Fraud Trends Over Time", heading_style))
        
        if trends_data:
            trends_table_data = [
                ['Date', 'Total', 'High Risk', 'Suspicious', 'Safe']
            ]
            
            for trend in trends_data:
                trends_table_data.append([
                    trend.get('date', ''),
                    str(trend.get('total_analyses', 0)),
                    str(trend.get('high_risk_count', 0)),
                    str(trend.get('suspicious_count', 0)),
                    str(trend.get('safe_count', 0)),
                ])
            
            trends_table = Table(trends_table_data, colWidths=[1.2*inch, 0.8*inch, 1*inch, 1*inch, 0.8*inch])
            trends_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
            ]))
            elements.append(trends_table)
        else:
            elements.append(Paragraph("No trend data available for this period.", normal_style))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Threat Analysis
        elements.append(Paragraph("Threat Analysis", heading_style))
        
        if threats_data:
            threats_table_data = [
                ['Threat Category', 'Count', 'Percentage', 'Trend']
            ]
            
            for threat in threats_data:
                threats_table_data.append([
                    threat.get('category', ''),
                    str(threat.get('count', 0)),
                    f"{threat.get('percentage', 0):.1f}%",
                    threat.get('trend', 'stable'),
                ])
            
            threats_table = Table(threats_table_data, colWidths=[2.5*inch, 0.8*inch, 1*inch, 0.8*inch])
            threats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff6b6b')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
            ]))
            elements.append(threats_table)
        else:
            elements.append(Paragraph("No threats detected in this period.", normal_style))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Footer
        elements.append(Spacer(1, 0.2*inch))
        footer_text = "This report was automatically generated by FraudSense Analytics. For more information, visit your dashboard."
        elements.append(Paragraph(footer_text, ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#999999'),
            alignment=TA_CENTER
        )))
        
        # Build PDF
        doc.build(elements)
        
        # Get PDF bytes
        pdf_buffer.seek(0)
        return pdf_buffer.getvalue()

    @staticmethod
    def generate_export_report(
        user_email: str,
        analyses: List[Dict],
        summary: Dict,
        start_date: str = None,
        end_date: str = None
    ) -> bytes:
        """
        Generate a PDF report with exported analyses data
        
        Args:
            user_email: Email of the user requesting the export
            analyses: List of analysis records
            summary: Summary statistics
            start_date: Start date of the export period
            end_date: End date of the export period
        
        Returns:
            PDF file as bytes
        """
        # Create PDF in memory
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
        
        # Container for PDF elements
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1a1a2e'),
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CustomNormal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#333333'),
            spaceAfter=6
        )
        
        # Title
        elements.append(Paragraph("FraudSense Analysis Export", title_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Export metadata
        metadata_data = [
            ['Export Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['User Email:', user_email],
            ['Export Period:', f'{start_date or "All"} to {end_date or "All"}'],
        ]
        
        metadata_table = Table(metadata_data, colWidths=[2*inch, 4*inch])
        metadata_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1a1a2e')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
        ]))
        elements.append(metadata_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Summary Statistics
        elements.append(Paragraph("Export Summary", heading_style))
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Analyses', str(summary.get('total_count', 0))],
            ['High Risk', str(summary.get('high_risk_count', 0))],
            ['Suspicious', str(summary.get('suspicious_count', 0))],
            ['Safe', str(summary.get('safe_count', 0))],
            ['Average Score', f"{summary.get('average_score', 0):.1f}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Analyses Details
        elements.append(Paragraph("Analysis Details", heading_style))
        
        if analyses:
            # Create table with analyses
            analyses_table_data = [
                ['ID', 'Risk Level', 'Score', 'Timestamp', 'Message Preview']
            ]
            
            for analysis in analyses[:50]:  # Limit to first 50 for readability
                message_preview = analysis.get('text', '')[:50]
                if len(analysis.get('text', '')) > 50:
                    message_preview += '...'
                
                analyses_table_data.append([
                    str(analysis.get('id', '')),
                    analysis.get('risk_level', ''),
                    str(analysis.get('score', '')),
                    analysis.get('created_at', '')[:10],  # Date only
                    message_preview,
                ])
            
            analyses_table = Table(analyses_table_data, colWidths=[0.6*inch, 1*inch, 0.6*inch, 1*inch, 2.2*inch])
            analyses_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3b82f6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (0, 0), (3, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e0e0e0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
            ]))
            elements.append(analyses_table)
            
            if len(analyses) > 50:
                elements.append(Spacer(1, 0.1*inch))
                elements.append(Paragraph(
                    f"Note: Showing first 50 of {len(analyses)} analyses. Download CSV for complete data.",
                    ParagraphStyle(
                        'Note',
                        parent=styles['Normal'],
                        fontSize=8,
                        textColor=colors.HexColor('#999999'),
                        alignment=TA_CENTER
                    )
                ))
        else:
            elements.append(Paragraph("No analyses found for the selected criteria.", normal_style))
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Footer
        footer_text = "This export was automatically generated by FraudSense. For more information, visit your dashboard."
        elements.append(Paragraph(footer_text, ParagraphStyle(
            'Footer',
            parent=styles['Normal'],
            fontSize=8,
            textColor=colors.HexColor('#999999'),
            alignment=TA_CENTER
        )))
        
        # Build PDF
        doc.build(elements)
        
        # Get PDF bytes
        pdf_buffer.seek(0)
        return pdf_buffer.getvalue()
