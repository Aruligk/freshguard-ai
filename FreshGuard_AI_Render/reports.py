"""Owner-only report generation; user-supplied context is separate from AI results."""
import json
from io import BytesIO
from xml.sax.saxutils import escape

def create_report(record, labels, tip, project_title):
    # Import lazily so users can still run the core system before installing PDF support.
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.units import mm

    out = BytesIO()
    ink = colors.HexColor("#16382B")
    muted = colors.HexColor("#52685E")
    pale = colors.HexColor("#EFF5F0")
    accent = colors.HexColor("#176F45")
    edge = colors.HexColor("#DCE5DD")
    status_colors = {"fresh": "#246943", "moderately_fresh": "#8B5D19", "spoiled": "#AA3D45"}
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("BrandFG", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=accent))
    styles.add(ParagraphStyle("TitleFG", fontName="Helvetica-Bold", fontSize=22, leading=26, spaceAfter=8, textColor=ink, alignment=TA_LEFT))
    styles.add(ParagraphStyle("SectionFG", fontName="Helvetica-Bold", fontSize=13, leading=17, spaceBefore=12, spaceAfter=7, textColor=ink))
    styles.add(ParagraphStyle("BodyFG", fontName="Helvetica", fontSize=10, leading=14, textColor=ink, spaceAfter=4, splitLongWords=1))
    styles.add(ParagraphStyle("SmallFG", parent=styles["BodyFG"], fontSize=9, leading=12, textColor=muted))
    styles.add(ParagraphStyle("ResultFG", parent=styles["TitleFG"], fontSize=17, leading=21, spaceAfter=0,
                              textColor=colors.HexColor(status_colors[record["freshness"]])))

    def paragraph(value, style="BodyFG"):
        value = "Not provided" if value is None or value == "" else str(value)
        return Paragraph(escape(value).replace("\n", "<br/>"), styles[style])

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=19*mm, rightMargin=19*mm,
                            topMargin=17*mm, bottomMargin=19*mm,
                            title=f"FreshGuard Assessment {record['id']}", author="FreshGuard AI")
    w = doc.width
    story = [paragraph("FRESHGUARD AI", "BrandFG"), Spacer(1, 4*mm),
             paragraph("Food quality assessment report", "TitleFG"),
             paragraph(project_title, "SmallFG"),
             paragraph(f"Assessment #{record['id']}  |  {record['created_at']}", "SmallFG"),
             paragraph(f"Image: {record['filename']}", "SmallFG"), Spacer(1, 3*mm)]
    hero = Table([[paragraph("VISUAL FRESHNESS", "SmallFG"), paragraph("MODEL CONFIDENCE", "SmallFG")],
                  [paragraph(labels[record["freshness"]], "ResultFG"), paragraph(f"{record['confidence']*100:.1f}%", "ResultFG")],
                  [paragraph(f"Detected food: {record['food'].replace('_',' ').title()}"), paragraph(f"Food category confidence: {record['food_confidence']*100:.1f}%", "SmallFG")]],
                 colWidths=[w*.60,w*.40])
    hero.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),pale),("VALIGN",(0,0),(-1,-1),"TOP"),
                              ("LEFTPADDING",(0,0),(-1,-1),12),("RIGHTPADDING",(0,0),(-1,-1),12),
                              ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
    story += [hero, paragraph("Model classification scores", "SectionFG")]
    rows = [[paragraph("Freshness class", "SmallFG"), paragraph("Model score", "SmallFG")]]
    for key, prob in json.loads(record["probabilities"]).items():
        rows.append([paragraph(labels[key]), paragraph(f"{prob*100:.1f}%")])
    table = Table(rows, colWidths=[w*.72,w*.28])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),pale),("LINEBELOW",(0,0),(-1,-1),.5,edge),
                              ("VALIGN",(0,0),(-1,-1),"TOP"),("TOPPADDING",(0,0),(-1,-1),5),
                              ("BOTTOMPADDING",(0,0),(-1,-1),5)]))
    story += [table, paragraph("Recorded food details", "SectionFG"),
              paragraph("User-entered context only. These values were not passed to the AI model.", "SmallFG")]
    details = [("Declared food",record["declared_food"].title() if record["declared_food"] else None),
               ("Purchase date",record["purchase_date"]),("Storage method",record["storage_method"]),
               ("Storage duration",f"{record['storage_days']} days" if record["storage_days"] is not None else None),
               ("Batch ID",record["batch_id"])]
    t = Table([[paragraph(key,"SmallFG"),paragraph(value)] for key,value in details], colWidths=[w*.32,w*.68])
    t.setStyle(TableStyle([("LINEBELOW",(0,0),(-1,-1),.4,edge),("VALIGN",(0,0),(-1,-1),"TOP"),
                           ("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3)]))
    story += [t,paragraph("Observations", "SectionFG"),paragraph(record["observations"]),
              paragraph("Interpretation and storage guidance", "SectionFG"),paragraph(tip),
              paragraph("Important: image-based classification and confidence are not a guarantee of food safety, shelf life, or absence of invisible contamination. This is an educational assessment, not a laboratory test.", "SmallFG")]
    if record["declared_food"] and record["declared_food"] != record["food"]:
        story += [paragraph("The declared category differs from the model-detected category. Review the image and category.", "SmallFG")]

    def footer(canvas, active_doc):
        canvas.saveState()
        canvas.setStrokeColor(edge)
        canvas.line(19*mm,14*mm,A4[0]-19*mm,14*mm)
        canvas.setFont("Helvetica",8)
        canvas.setFillColor(muted)
        canvas.drawString(19*mm,9*mm,"FreshGuard AI | Visual quality assessment")
        canvas.drawRightString(A4[0]-19*mm,9*mm,f"Page {active_doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    out.seek(0)
    return out
