import json
import markdown
import structlog
from typing import Dict, Any
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)

logger = structlog.get_logger(__name__)


class ExportService:
    """Service for exporting itineraries in various formats."""

    async def export_pdf(self, itinerary: Dict[str, Any]) -> bytes:
        """Export itinerary as a PDF document.

        Args:
            itinerary: Complete itinerary data.

        Returns:
            PDF file bytes.
        """
        import io

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5 * inch, bottomMargin=0.5 * inch)

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle", parent=styles["Title"], fontSize=24, spaceAfter=20, textColor=colors.HexColor("#1a1a2e")
        )
        heading_style = ParagraphStyle(
            "CustomHeading", parent=styles["Heading1"], fontSize=16, spaceBefore=15, spaceAfter=10,
            textColor=colors.HexColor("#16213e"),
        )
        body_style = ParagraphStyle(
            "CustomBody", parent=styles["Normal"], fontSize=10, spaceBefore=5, spaceAfter=5, leading=14
        )
        small_style = ParagraphStyle(
            "Small", parent=styles["Normal"], fontSize=8, textColor=colors.grey
        )

        story = []

        story.append(Paragraph(f"TravelGenie Travel Itinerary", title_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"Destination: {itinerary.get('destination', 'Unknown')}", heading_style))
        story.append(Paragraph(f"Duration: {itinerary.get('num_days', 0)} days", body_style))
        story.append(Paragraph(f"Travelers: {itinerary.get('num_travelers', 1)}", body_style))
        story.append(Paragraph(f"Total Budget: ${itinerary.get('total_budget', 0):,.2f}", body_style))
        story.append(Spacer(1, 15))

        if itinerary.get("overview"):
            story.append(Paragraph("Trip Overview", heading_style))
            story.append(Paragraph(itinerary["overview"], body_style))
            story.append(Spacer(1, 10))

        daily_plans = itinerary.get("daily_plans", [])
        if isinstance(daily_plans, list):
            for day in daily_plans:
                if isinstance(day, dict):
                    story.append(PageBreak())
                    day_num = day.get("day_number", 0)
                    theme = day.get("theme", f"Day {day_num}")
                    story.append(Paragraph(f"Day {day_num}: {theme}", heading_style))

                    activities = day.get("activities", [])
                    if isinstance(activities, list):
                        for activity in activities:
                            if isinstance(activity, dict):
                                time_str = activity.get("time", "TBD")
                                title = activity.get("title", "Activity")
                                desc = activity.get("description", "")
                                cost = activity.get("estimated_cost", 0)
                                duration = activity.get("duration_hours", 1)

                                story.append(
                                    Paragraph(
                                        f"<b>{time_str}</b> - {title} ({duration}h) - ${cost:.0f}",
                                        body_style,
                                    )
                                )
                                if desc:
                                    story.append(Paragraph(f"  {desc}", small_style))

        budget = itinerary.get("budget_breakdown", {})
        if isinstance(budget, dict):
            story.append(PageBreak())
            story.append(Paragraph("Budget Breakdown", heading_style))

            budget_data = [
                ["Category", "Amount"],
                ["Accommodation", f"${budget.get('accommodation', 0):,.2f}"],
                ["Transportation", f"${budget.get('transportation', 0):,.2f}"],
                ["Food", f"${budget.get('food', 0):,.2f}"],
                ["Activities", f"${budget.get('activities', 0):,.2f}"],
                ["Shopping", f"${budget.get('shopping', 0):,.2f}"],
                ["Emergency", f"${budget.get('emergency', 0):,.2f}"],
                ["Total", f"${budget.get('total', 0):,.2f}"],
                ["Per Person", f"${budget.get('per_person', 0):,.2f}"],
            ]

            table = Table(budget_data, colWidths=[3 * inch, 2 * inch])
            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a1a2e")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 12),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8f9fa")),
                    ("GRID", (0, 0), (-1, -1), 1, colors.HexColor("#dee2e6")),
                    ("BACKGROUND", (0, -2), (-1, -1), colors.HexColor("#e9ecef")),
                ])
            )
            story.append(table)

        packing = itinerary.get("packing_checklist", {})
        if isinstance(packing, dict):
            story.append(Spacer(1, 20))
            story.append(Paragraph("Packing Checklist", heading_style))
            for category, items in packing.items():
                if isinstance(items, list) and items:
                    story.append(Paragraph(f"<b>{category.title()}</b>", body_style))
                    for item in items:
                        story.append(Paragraph(f"  • {item}", body_style))

        emergency = itinerary.get("emergency_contacts", [])
        if isinstance(emergency, list) and emergency:
            story.append(Spacer(1, 20))
            story.append(Paragraph("Emergency Contacts", heading_style))
            for contact in emergency:
                if isinstance(contact, dict):
                    story.append(
                        Paragraph(
                            f"<b>{contact.get('service', 'Unknown')}</b>: {contact.get('number', 'N/A')} - {contact.get('description', '')}",
                            body_style,
                        )
                    )

        tips = itinerary.get("local_tips", [])
        if isinstance(tips, list) and tips:
            story.append(Spacer(1, 20))
            story.append(Paragraph("Local Tips", heading_style))
            for tip in tips:
                if isinstance(tip, dict):
                    story.append(
                        Paragraph(
                            f"<b>{tip.get('category', 'General')}</b>: {tip.get('tip', '')}",
                            body_style,
                        )
                    )

        story.append(Spacer(1, 30))
        story.append(
            Paragraph("Generated by TravelGenie – AI-Powered Intelligent Travel Planner", small_style)
        )

        doc.build(story)
        return buffer.getvalue()

    async def export_markdown(self, itinerary: Dict[str, Any]) -> str:
        """Export itinerary as Markdown.

        Args:
            itinerary: Complete itinerary data.

        Returns:
            Markdown formatted string.
        """
        md = f"# TravelGenie Travel Itinerary\n\n"
        md += f"## {itinerary.get('destination', 'Unknown')}\n\n"
        md += f"- **Duration:** {itinerary.get('num_days', 0)} days\n"
        md += f"- **Travelers:** {itinerary.get('num_travelers', 1)}\n"
        md += f"- **Total Budget:** ${itinerary.get('total_budget', 0):,.2f}\n\n"

        if itinerary.get("overview"):
            md += f"## Overview\n\n{itinerary['overview']}\n\n"

        daily_plans = itinerary.get("daily_plans", [])
        if isinstance(daily_plans, list):
            md += "## Daily Itinerary\n\n"
            for day in daily_plans:
                if isinstance(day, dict):
                    day_num = day.get("day_number", 0)
                    theme = day.get("theme", f"Day {day_num}")
                    md += f"### Day {day_num}: {theme}\n\n"

                    activities = day.get("activities", [])
                    if isinstance(activities, list):
                        for activity in activities:
                            if isinstance(activity, dict):
                                time_str = activity.get("time", "TBD")
                                title = activity.get("title", "Activity")
                                desc = activity.get("description", "")
                                cost = activity.get("estimated_cost", 0)
                                md += f"- **{time_str}** - {title} (${cost:.0f})\n"
                                if desc:
                                    md += f"  - {desc}\n"
                    md += "\n"

        budget = itinerary.get("budget_breakdown", {})
        if isinstance(budget, dict):
            md += "## Budget Breakdown\n\n"
            md += "| Category | Amount |\n|---|---|\n"
            for key, value in budget.items():
                if key not in ("currency",) and isinstance(value, (int, float)):
                    md += f"| {key.replace('_', ' ').title()} | ${value:,.2f} |\n"
            md += "\n"

        packing = itinerary.get("packing_checklist", {})
        if isinstance(packing, dict):
            md += "## Packing Checklist\n\n"
            for category, items in packing.items():
                if isinstance(items, list) and items:
                    md += f"### {category.title()}\n\n"
                    for item in items:
                        md += f"- [ ] {item}\n"
                    md += "\n"

        emergency = itinerary.get("emergency_contacts", [])
        if isinstance(emergency, list) and emergency:
            md += "## Emergency Contacts\n\n"
            for contact in emergency:
                if isinstance(contact, dict):
                    md += f"- **{contact.get('service', 'Unknown')}:** {contact.get('number', 'N/A')} - {contact.get('description', '')}\n"
            md += "\n"

        tips = itinerary.get("local_tips", [])
        if isinstance(tips, list) and tips:
            md += "## Local Tips\n\n"
            for tip in tips:
                if isinstance(tip, dict):
                    md += f"- **{tip.get('category', 'General')}:** {tip.get('tip', '')}\n"
            md += "\n"

        md += "---\n\n*Generated by TravelGenie – AI-Powered Intelligent Travel Planner*\n"
        return md

    async def export_json(self, itinerary: Dict[str, Any]) -> str:
        """Export itinerary as formatted JSON.

        Args:
            itinerary: Complete itinerary data.

        Returns:
            JSON formatted string.
        """
        return json.dumps(itinerary, indent=2, default=str)


export_service = ExportService()
