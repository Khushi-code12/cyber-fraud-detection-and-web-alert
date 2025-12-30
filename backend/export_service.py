"""
Data export service for generating CSV and PDF exports
"""
import csv
import io
from datetime import datetime
from typing import List, Dict, Optional
from database import get_user_analyses, get_user_analysis_count


class ExportService:
    """Service for exporting user analysis data in various formats"""
    
    @staticmethod
    def generate_csv_export(
        user_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        risk_levels: Optional[List[str]] = None
    ) -> bytes:
        """
        Generate CSV export of user's analyses
        
        Args:
            user_id: The user ID
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
            risk_levels: List of risk levels to include (e.g., ['Safe', 'Suspicious', 'High Risk'])
        
        Returns:
            CSV file as bytes
        """
        # Get analyses matching criteria
        analyses = get_user_analyses(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            risk_levels=risk_levels
        )
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'Analysis ID',
            'Message Text',
            'Risk Score',
            'Risk Level',
            'Detected Indicators',
            'Timestamp'
        ])
        
        # Write data rows
        for analysis in analyses:
            writer.writerow([
                analysis['id'],
                analysis['text'],
                analysis['score'],
                analysis['risk_level'],
                analysis['reasons'],
                analysis['created_at']
            ])
        
        # Convert to bytes
        csv_bytes = output.getvalue().encode('utf-8')
        return csv_bytes
    
    @staticmethod
    def get_export_summary(
        user_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        risk_levels: Optional[List[str]] = None
    ) -> Dict:
        """
        Get summary statistics for export
        
        Args:
            user_id: The user ID
            start_date: Start date in YYYY-MM-DD format (optional)
            end_date: End date in YYYY-MM-DD format (optional)
            risk_levels: List of risk levels to include
        
        Returns:
            Dictionary with summary statistics
        """
        analyses = get_user_analyses(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            risk_levels=risk_levels
        )
        
        total_count = len(analyses)
        high_risk_count = sum(1 for a in analyses if a['risk_level'] == 'High Risk')
        suspicious_count = sum(1 for a in analyses if a['risk_level'] == 'Suspicious')
        safe_count = sum(1 for a in analyses if a['risk_level'] == 'Safe')
        
        avg_score = sum(a['score'] for a in analyses) / total_count if total_count > 0 else 0
        
        return {
            'total_count': total_count,
            'high_risk_count': high_risk_count,
            'suspicious_count': suspicious_count,
            'safe_count': safe_count,
            'average_score': round(avg_score, 2),
            'export_date': datetime.utcnow().isoformat(),
        }
