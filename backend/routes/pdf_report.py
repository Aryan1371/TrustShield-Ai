from fastapi import APIRouter, Response, HTTPException, status
from schemas.analysis import PDFReportRequest
from services.pdf_generator import generate_security_pdf_report

router = APIRouter(tags=["PDF Report"])


@router.post("/generate-pdf")
def create_pdf_report(req: PDFReportRequest):
    """
    Generates and downloads an official cybersecurity audit report in PDF format,
    including risk gauges, threat breakdowns, and 1930 Cyber helpline recommendations.
    """
    try:
        pdf_bytes = generate_security_pdf_report(
            scan_id=req.scan_id or "TSA-AUDIT",
            scan_type=req.scan_type,
            submitted_content=req.submitted_content,
            analysis_data=req.analysis_result
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate PDF report: {str(e)}"
        )

    filename = f"TrustShield_Security_Report_{req.scan_id or 'latest'}.pdf"
    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Content-Type": "application/pdf"
    }

    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)

