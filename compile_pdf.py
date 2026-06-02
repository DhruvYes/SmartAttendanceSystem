import os
import sys

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfgen import canvas
    from reportlab.graphics.shapes import Drawing, Rect, String, Line, Group, Polygon, Circle
    from pypdf import PdfReader, PdfWriter, Transformation
except ImportError:
    print("Required packages (ReportLab or pypdf) are not installed. Please run 'pip install reportlab pypdf' first.")
    sys.exit(1)



# NumberedCanvas pattern to handle headers, footers, and dynamic page numbering (Page X of Y)
class NumberedCanvas(canvas.Canvas):
    screenshot_page_count = 0

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        total_pages = num_pages + self.screenshot_page_count
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(total_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return  # Suppress headers/footers on title page
            
        self.saveState()
        self.setFont("Helvetica", 9)
        self.setFillColor(colors.HexColor("#4a4a4a"))
        
        # Header (Top)
        self.drawString(54, 750, "Indian Computer Software Copyright Submission")
        self.drawRightString(558, 750, "Smart Attendance System")
        self.setStrokeColor(colors.HexColor("#dcdcdc"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)
        
        # Footer (Bottom)
        self.line(54, 50, 558, 50)
        self.drawString(54, 38, "Author: Dhruv Kannojia")
        self.drawRightString(558, 38, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()

def wrap_code_text(text, max_chars=95):
    wrapped_lines = []
    for line in text.splitlines():
        if len(line) > max_chars:
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            indent_str = line[:indent]
            
            wrapped_lines.append(line[:max_chars])
            remaining = line[max_chars:]
            
            sub_max = max_chars - 4
            while len(remaining) > sub_max:
                wrapped_lines.append(indent_str + "    " + remaining[:sub_max])
                remaining = remaining[sub_max:]
            if remaining:
                wrapped_lines.append(indent_str + "    " + remaining)
        else:
            wrapped_lines.append(line)
    return "\n".join(wrapped_lines)

def draw_arrowhead(d, x, y, direction, color="#333333"):
    color_val = colors.HexColor(color)
    if direction == 'up':
        p = Polygon(points=[x - 4, y - 6, x + 4, y - 6, x, y], fillColor=color_val, strokeColor=color_val)
    elif direction == 'down':
        p = Polygon(points=[x - 4, y + 6, x + 4, y + 6, x, y], fillColor=color_val, strokeColor=color_val)
    elif direction == 'left':
        p = Polygon(points=[x + 6, y - 4, x + 6, y + 4, x, y], fillColor=color_val, strokeColor=color_val)
    elif direction == 'right':
        p = Polygon(points=[x - 6, y - 4, x - 6, y + 4, x, y], fillColor=color_val, strokeColor=color_val)
    d.add(p)

def draw_arrow(d, x1, y1, x2, y2, color="#333333", dashed=False):
    l = Line(x1, y1, x2, y2, strokeColor=colors.HexColor(color), strokeWidth=1)
    if dashed:
        l.strokeDashArray = [3, 3]
    d.add(l)
    
    if x1 == x2: # Vertical
        if y2 < y1:
            draw_arrowhead(d, x2, y2, 'down', color)
        else:
            draw_arrowhead(d, x2, y2, 'up', color)
    elif y1 == y2: # Horizontal
        if x2 < x1:
            draw_arrowhead(d, x2, y2, 'left', color)
        else:
            draw_arrowhead(d, x2, y2, 'right', color)

def draw_text_box(d, x, y, w, h, text, bg_color="#ffffff", border_color="#333333", text_color="#1a1a1a", font_size=8, is_bold=False):
    r = Rect(x, y, w, h, fillColor=colors.HexColor(bg_color), strokeColor=colors.HexColor(border_color), strokeWidth=1)
    d.add(r)
    lines = text.split('\n')
    font_name = "Helvetica-Bold" if is_bold else "Helvetica"
    line_height = font_size + 3
    total_height = len(lines) * line_height - 3
    start_y = y + (h - total_height) / 2 + (len(lines) - 1) * line_height
    for i, line in enumerate(lines):
        line_y = start_y - i * line_height
        s = String(x + w/2, line_y, line, textAnchor='middle', fontName=font_name, fontSize=font_size, fillColor=colors.HexColor(text_color))
        d.add(s)

def draw_diamond(d, cx, cy, w, h, text, bg_color="#ffffff", border_color="#333333", text_color="#1a1a1a", font_size=8):
    p = Polygon(points=[cx, cy + h/2, cx + w/2, cy, cx, cy - h/2, cx - w/2, cy], fillColor=colors.HexColor(bg_color), strokeColor=colors.HexColor(border_color), strokeWidth=1)
    d.add(p)
    lines = text.split('\n')
    line_height = font_size + 3
    total_height = len(lines) * line_height - 3
    start_y = cy - total_height / 2 + (len(lines) - 1) * line_height
    for i, line in enumerate(lines):
        line_y = start_y - i * line_height
        s = String(cx, line_y, line, textAnchor='middle', fontName='Helvetica', fontSize=font_size, fillColor=colors.HexColor(text_color))
        d.add(s)

def draw_capsule(d, x, y, w, h, text, bg_color="#ffffff", border_color="#333333", text_color="#1a1a1a", font_size=8):
    r = Rect(x, y, w, h, rx=h/2, ry=h/2, fillColor=colors.HexColor(bg_color), strokeColor=colors.HexColor(border_color), strokeWidth=1)
    d.add(r)
    lines = text.split('\n')
    line_height = font_size + 3
    total_height = len(lines) * line_height - 3
    start_y = y + (h - total_height) / 2 + (len(lines) - 1) * line_height
    for i, line in enumerate(lines):
        line_y = start_y - i * line_height
        s = String(x + w/2, line_y, line, textAnchor='middle', fontName='Helvetica', fontSize=font_size, fillColor=colors.HexColor(text_color))
        d.add(s)

def create_system_architecture_diagram():
    d = Drawing(500, 240)
    student_sub = Rect(15, 140, 470, 85, fillColor=colors.HexColor("#fcfcfc"), strokeColor=colors.HexColor("#bbbbbb"), strokeWidth=1, strokeDashArray=[4, 4])
    d.add(student_sub)
    d.add(String(25, 212, "Student Devices Subgraph", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.HexColor("#444444")))
    draw_text_box(d, 35, 155, 190, 40, "Android Tablet\n(Capacitor Client App)", bg_color="#f5f7fa", border_color="#4a5568", is_bold=True)
    draw_text_box(d, 275, 155, 190, 40, "Student Laptop\n(Electron Desktop Client)", bg_color="#f5f7fa", border_color="#4a5568", is_bold=True)
    inst_sub = Rect(15, 5, 470, 115, fillColor=colors.HexColor("#fafafa"), strokeColor=colors.HexColor("#bbbbbb"), strokeWidth=1, strokeDashArray=[4, 4])
    d.add(inst_sub)
    d.add(String(25, 107, "Instructor Environment Subgraph", fontName="Helvetica-Bold", fontSize=9, fillColor=colors.HexColor("#444444")))
    draw_text_box(d, 35, 55, 190, 40, "Instructor Laptop\n(Electron Admin Dashboard)", bg_color="#edf2f7", border_color="#2d3748", is_bold=True)
    draw_text_box(d, 275, 55, 190, 40, "Spring Boot REST Server\n(:8081 Local Engine)", bg_color="#ebf8ff", border_color="#2b6cb0", is_bold=True)
    draw_text_box(d, 275, 12, 190, 30, "MySQL Relational DB (:3306)", bg_color="#e6fffa", border_color="#319795", is_bold=True)
    draw_arrow(d, 130, 155, 130, 130)
    draw_arrow(d, 130, 130, 370, 130)
    draw_arrow(d, 370, 130, 370, 95)
    d.add(String(140, 133, "1. HTTP POST /mark JSON payload", fontName="Helvetica", fontSize=7.5, fillColor=colors.HexColor("#4a5568")))
    draw_arrow(d, 370, 155, 370, 130)
    draw_arrow(d, 225, 75, 275, 75)
    d.add(String(230, 80, "Poll Records / Config", fontName="Helvetica", fontSize=7, fillColor=colors.HexColor("#4a5568")))
    draw_arrow(d, 370, 55, 370, 42)
    draw_arrowhead(d, 370, 55, "up", "#319795")
    d.add(String(375, 45, "JPA / CRUD", fontName="Helvetica-Bold", fontSize=7, fillColor=colors.HexColor("#319795")))
    return d

def create_registration_sequence_diagram():
    d = Drawing(500, 330)
    col_student = 60
    col_app = 180
    col_server = 320
    col_db = 450
    draw_text_box(d, col_student - 40, 305, 80, 20, "Student\n(User)", bg_color="#f7fafc", border_color="#4a5568", font_size=8, is_bold=True)
    draw_text_box(d, col_app - 50, 305, 100, 20, "Student Client\n(App)", bg_color="#f7fafc", border_color="#4a5568", font_size=8, is_bold=True)
    draw_text_box(d, col_server - 55, 305, 110, 20, "Spring Boot Backend", bg_color="#f7fafc", border_color="#4a5568", font_size=8, is_bold=True)
    draw_text_box(d, col_db - 40, 305, 80, 20, "MySQL DB", bg_color="#f7fafc", border_color="#4a5568", font_size=8, is_bold=True)
    def draw_lifeline(col_x):
        l = Line(col_x, 15, col_x, 305, strokeColor=colors.HexColor("#a0aec0"), strokeWidth=0.8)
        l.strokeDashArray = [3, 3]
        d.add(l)
    draw_lifeline(col_student)
    draw_lifeline(col_app)
    draw_lifeline(col_server)
    draw_lifeline(col_db)
    draw_arrow(d, col_student, 285, col_app, 285)
    d.add(String((col_student + col_app)/2, 289, "1. Open App & Enter SAP ID", textAnchor='middle', fontName='Helvetica', fontSize=7.5, fillColor=colors.HexColor("#2d3748")))
    d.add(Line(col_app, 265, col_app + 20, 265, strokeColor=colors.HexColor("#333333"), strokeWidth=1))
    d.add(Line(col_app + 20, 265, col_app + 20, 248, strokeColor=colors.HexColor("#333333"), strokeWidth=1))
    draw_arrow(d, col_app + 20, 248, col_app, 248)
    d.add(String(col_app + 23, 254, "2. Query Local MAC/UUID", textAnchor='start', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#2d3748")))
    draw_arrow(d, col_app, 225, col_server, 225)
    d.add(String((col_app + col_server)/2, 229, "3. GET /student/{sapId}", textAnchor='middle', fontName='Helvetica', fontSize=7.5, fillColor=colors.HexColor("#2d3748")))
    draw_arrow(d, col_server, 205, col_db, 205)
    d.add(String((col_server + col_db)/2, 209, "4. Query details", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#2d3748")))
    draw_arrow(d, col_db, 185, col_server, 185, dashed=True)
    d.add(String((col_server + col_db)/2, 189, "5. Student Details / Status", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#2d3748")))
    alt_box = Rect(15, 20, 470, 155, fillColor=colors.transparent, strokeColor=colors.HexColor("#cbd5e0"), strokeWidth=1)
    d.add(alt_box)
    d.add(Rect(15, 155, 110, 20, fillColor=colors.HexColor("#e2e8f0"), strokeColor=colors.HexColor("#cbd5e0"), strokeWidth=1))
    d.add(String(20, 161, "alt [Not Registered]", fontName="Helvetica-Bold", fontSize=7.5, fillColor=colors.HexColor("#4a5568")))
    draw_arrow(d, col_server, 135, col_app, 135, dashed=True)
    d.add(String((col_app + col_server)/2, 139, "6a. Return Null (Not Found)", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#e53e3e")))
    draw_arrow(d, col_app, 115, col_student, 115, dashed=True)
    d.add(String((col_student + col_app)/2, 119, "7a. Show 'Access Denied'", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#e53e3e")))
    div_line = Line(15, 105, 485, 105, strokeColor=colors.HexColor("#cbd5e0"), strokeWidth=1)
    div_line.strokeDashArray = [4, 4]
    d.add(div_line)
    d.add(String(20, 93, "[Registered]", fontName="Helvetica-Bold", fontSize=7.5, fillColor=colors.HexColor("#4a5568")))
    draw_arrow(d, col_server, 80, col_app, 80, dashed=True)
    d.add(String((col_app + col_server)/2, 84, "6b. Return Reg Details (MAC)", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#2d3748")))
    d.add(Line(col_app, 62, col_app + 20, 62, strokeColor=colors.HexColor("#333333"), strokeWidth=1))
    d.add(Line(col_app + 20, 62, col_app + 20, 45, strokeColor=colors.HexColor("#333333"), strokeWidth=1))
    draw_arrow(d, col_app + 20, 45, col_app, 45)
    d.add(String(col_app + 23, 51, "7b. Verify local vs DB MAC", textAnchor='start', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#2d3748")))
    draw_arrow(d, col_app, 30, col_student, 30, dashed=True)
    d.add(String((col_student + col_app)/2, 34, "8b. Allow Login / Access Screen", textAnchor='middle', fontName='Helvetica', fontSize=7, fillColor=colors.HexColor("#38a169")))
    return d

def create_attendance_flowchart():
    d = Drawing(500, 430)
    col_left = 80
    col_mid = 250
    col_right = 420
    draw_capsule(d, col_mid - 60, 400, 120, 20, "Start Check-in Request", bg_color="#ffffff", border_color="#4a5568")
    draw_arrow(d, col_mid, 400, col_mid, 375)
    draw_text_box(d, col_mid - 90, 350, 180, 25, "Retrieve Client IP\n& Server Adapter Gateway IP", bg_color="#f7fafc", border_color="#4a5568")
    draw_arrow(d, col_mid, 350, col_mid, 325)
    draw_diamond(d, col_mid, 300, 110, 50, "Are Client/Server\non same subnet?", bg_color="#edf2f7", border_color="#4a5568")
    draw_arrow(d, col_mid + 55, 300, col_right - 55, 300)
    d.add(String(col_mid + 65, 304, "No", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#e53e3e")))
    draw_text_box(d, col_right - 55, 285, 110, 30, "Return Error:\nNetwork Mismatch", bg_color="#fff5f5", border_color="#e53e3e")
    draw_arrow(d, col_right, 285, col_right, 265)
    draw_capsule(d, col_right - 35, 245, 70, 20, "End Request", bg_color="#f7fafc", border_color="#cbd5e0")
    draw_arrow(d, col_mid, 275, col_mid, 255)
    d.add(String(col_mid + 5, 260, "Yes", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#38a169")))
    draw_text_box(d, col_mid - 90, 230, 180, 25, "Query Student Profile by\nHardware MAC / UUID", bg_color="#f7fafc", border_color="#4a5568")
    draw_arrow(d, col_mid, 230, col_mid, 205)
    draw_diamond(d, col_mid, 180, 110, 50, "Is MAC/UUID\nRegistered?", bg_color="#edf2f7", border_color="#4a5568")
    draw_arrow(d, col_mid + 55, 180, col_right - 55, 180)
    d.add(String(col_mid + 65, 184, "No", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#e53e3e")))
    draw_text_box(d, col_right - 55, 165, 110, 30, "Return Error:\nUnregistered Device", bg_color="#fff5f5", border_color="#e53e3e")
    draw_arrow(d, col_right, 165, col_right, 145)
    draw_capsule(d, col_right - 35, 125, 70, 20, "End Request", bg_color="#f7fafc", border_color="#cbd5e0")
    draw_arrow(d, col_mid, 155, col_mid, 130)
    d.add(String(col_mid + 5, 140, "Yes", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#38a169")))
    draw_diamond(d, col_mid, 105, 130, 50, "Does SAP ID match\nRegistered SAP ID?", bg_color="#edf2f7", border_color="#4a5568")
    draw_arrow(d, col_mid - 65, 105, col_left + 60, 105)
    d.add(String(col_mid - 85, 109, "Yes", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#38a169")))
    draw_text_box(d, col_left - 60, 90, 120, 30, "Create Attendance Log:\nStatus = 'Present'", bg_color="#f0fff4", border_color="#38a169")
    draw_arrow(d, col_left, 90, col_left, 70)
    draw_text_box(d, col_left - 60, 45, 120, 25, "Return Success Alert\nto Student Client", bg_color="#f0fff4", border_color="#38a169")
    draw_arrow(d, col_left, 45, col_left, 30)
    draw_capsule(d, col_left - 35, 10, 70, 20, "End Request", bg_color="#f7fafc", border_color="#cbd5e0")
    draw_arrow(d, col_mid + 65, 105, col_right - 60, 105)
    d.add(String(col_mid + 75, 109, "No", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#e53e3e")))
    draw_text_box(d, col_right - 60, 90, 120, 30, "Flag Security Violation:\nStatus = 'PROXY'", bg_color="#fff5f5", border_color="#e53e3e")
    draw_arrow(d, col_right, 90, col_right, 70)
    draw_text_box(d, col_right - 60, 45, 120, 25, "Log Offender details &\nAlert Dashboard (Red Banner)", bg_color="#fff5f5", border_color="#e53e3e")
    draw_arrow(d, col_right, 45, col_right, 30)
    draw_capsule(d, col_right - 35, 10, 70, 20, "End Request", bg_color="#f7fafc", border_color="#cbd5e0")
    return d

def create_screenshot_overlay_pdf(output_path, page_num, total_pages):
    c = canvas.Canvas(output_path, pagesize=letter)
    c.saveState()
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.HexColor("#4a4a4a"))
    
    # Header (Top)
    c.drawString(54, 750, "Indian Computer Software Copyright Submission")
    c.drawRightString(558, 750, "Smart Attendance System")
    c.setStrokeColor(colors.HexColor("#dcdcdc"))
    c.setLineWidth(0.5)
    c.line(54, 742, 558, 742)
    
    # Footer (Bottom)
    c.line(54, 50, 558, 50)
    c.drawString(54, 38, "Author: Dhruv Kannojia")
    c.drawRightString(558, 38, f"Page {page_num} of {total_pages}")
    
    c.restoreState()
    c.showPage()
    c.save()

def build_pdf():
    base_dir = "C:/Users/dhruv/.gemini/antigravity-ide/scratch/SmartAttendanceSystem"
    output_pdf_path = os.path.join(base_dir, "Copyright_Proof_Package/6_Final_Submission/Software_Copyright_Submission.pdf")
    screenshot_pdf_path = os.path.join(base_dir, "Copyright_Proof_Package/4_Development_Screenshots/Screenshot_Proofs.pdf")
    
    screenshot_count = 0
    if os.path.exists(screenshot_pdf_path):
        try:
            reader = PdfReader(screenshot_pdf_path)
            screenshot_count = len(reader.pages)
        except Exception as e:
            print(f"Warning: Failed to read screenshot PDF: {e}")
            
    NumberedCanvas.screenshot_page_count = screenshot_count
    
    first_10_path = os.path.join(base_dir, "Copyright_Proof_Package/2_Source_Code/copyright_first_10_pages.txt")
    last_10_path = os.path.join(base_dir, "Copyright_Proof_Package/2_Source_Code/copyright_last_10_pages.txt")

    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=72,
        bottomMargin=72
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        alignment=1, # Centered
        textColor=colors.HexColor("#1a1a1a"),
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'SubtitleStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        leading=16,
        alignment=1, # Centered
        textColor=colors.HexColor("#555555"),
        spaceAfter=50
    )
    
    h1_style = ParagraphStyle(
        'H1Style',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=16,
        leading=20,
        textColor=colors.HexColor("#1a1a1a"),
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'H2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#333333"),
        spaceBefore=10,
        spaceAfter=6,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=14,
        textColor=colors.HexColor("#2b2b2b"),
        spaceAfter=8
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7,
        leading=8.5,
        textColor=colors.HexColor("#1f1f1f"),
    )

    story = []

    # ================= PAGE 1: TITLE PAGE =================
    story.append(Spacer(1, 150))
    story.append(Paragraph("Smart Attendance System for Proxy Attendance Detection and Prevention", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>SOFTWARE COPYRIGHT SUBMISSION</b>", subtitle_style))
    story.append(Spacer(1, 100))
    
    info_data = [
        [Paragraph("<b>Class of Work:</b>", body_style), Paragraph("Computer Software", body_style)],
        [Paragraph("<b>Author:</b>", body_style), Paragraph("Dhruv Kannojia", body_style)],
        [Paragraph("<b>Location:</b>", body_style), Paragraph("Saharanpur, Uttar Pradesh, India", body_style)],
        [Paragraph("<b>Status:</b>", body_style), Paragraph("Unpublished Work", body_style)]
    ]
    info_table = Table(info_data, colWidths=[120, 300])
    info_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(info_table)
    story.append(PageBreak())

    # ================= PAGE 2: SOFTWARE OVERVIEW =================
    story.append(Paragraph("1. Software Overview", h1_style))
    story.append(Paragraph(
        "The <b>Smart Attendance System for Proxy Attendance Detection and Prevention</b> is a multi-platform software suite "
        "designed to track attendance in educational institutions and organizations. The primary objective of the software is to eliminate "
        "the common issue of proxy attendance (where students log attendance for absent peers) without requiring expensive dedicated "
        "biometric infrastructure (such as fingerprint or retina scanners).", body_style))
    
    story.append(Paragraph(
        "<b>The Proxy Attendance Problem:</b> Traditional check-in protocols—such as physical sign-in sheets, RFID card tapping, "
        "or simple online web forms—are highly susceptible to forgery and remote sharing. A student physically present in the class can "
        "easily scan a QR code or share credentials with an absent friend, allowing them to register as present from outside the classroom.", body_style))

    story.append(Paragraph(
        "<b>Proposed Software-Based Solution:</b> The system locks attendance capabilities to the student's physical hardware. On desktop, "
        "the app queries the Network Interface Card (NIC) MAC address. On Android tablets/mobiles, because the Android OS restricts access to "
        "the raw MAC address, a custom caching service generates and stores a persistent, unique Device UUID. This hardware signature is registered "
        "in the database, allowing only the registered physical device to authenticate the student.", body_style))

    story.append(Paragraph(
        "<b>Infrastructure-Efficient Geofencing:</b> Instead of relying on easily-spoofed GPS locations, the system leverages subnet-level geofencing. "
        "The Spring Boot server (hosted on the teacher's laptop) checks the incoming connection IP address against its local network gateway IP. If they "
        "do not match the same subnet range, the check-in is rejected, ensuring the student is within local physical Wi-Fi or Mobile Hotspot range.", body_style))

    story.append(Paragraph(
        "<b>Centralized Monitoring & Security:</b> The dashboard application runs as an Electron wrapper on the instructor's laptop. It connects to "
        "a localized MySQL database. If a student attempts to log in using an unregistered device or attempts to submit attendance for a friend's SAP ID "
        "on their own registered device, the backend flags the mismatch. It logs a <b>PROXY</b> violation in the database, tracking both the offender "
        "(device owner) and the target victim. The dashboard displays these alerts in real time.", body_style))
    
    story.append(Spacer(1, 10))

    # ================= PAGE 3: TECHNOLOGIES USED =================
    story.append(Paragraph("2. Technologies Used", h1_style))
    tech_data = [
        [Paragraph("<b>Technology / Stack</b>", body_style), Paragraph("<b>Purpose in System Architecture</b>", body_style)],
        [Paragraph("Spring Boot (Java)", body_style), Paragraph("Core REST API backend, subnet validator, and security checking controllers.", body_style)],
        [Paragraph("MySQL Database", body_style), Paragraph("Relational database schema storing student profiles, schedules, and logs.", body_style)],
        [Paragraph("Electron Framework", body_style), Paragraph("Packages student and admin HTML/JS assets into native desktop executables.", body_style)],
        [Paragraph("CapacitorJS", body_style), Paragraph("Native Android wrapper compiling the mobile student client application.", body_style)],
        [Paragraph("REST APIs (HTTP/JSON)", body_style), Paragraph("Stateless client-server communication protocol for auth and marking logs.", body_style)],
        [Paragraph("Java / JavaScript / SQL", body_style), Paragraph("Core programming, scripting, and database querying languages used.", body_style)]
    ]
    tech_table = Table(tech_data, colWidths=[150, 350])
    tech_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f2f2f2")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor("#1a1a1a")),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cccccc")),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 9.5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(tech_table)
    story.append(PageBreak())

    # ================= PAGE 4: SYSTEM ARCHITECTURE =================
    story.append(Paragraph("3. System Architecture", h1_style))
    story.append(Paragraph(
        "The system follows a standard client-server architecture model. The student devices (Android/Desktop apps) serve as client nodes that "
        "make HTTP REST requests to the centralized instructor server (hosted locally on Spring Boot).", body_style))
    
    story.append(Spacer(1, 10))
    story.append(create_system_architecture_diagram())
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("<b>Architecture Key Subsystems:</b>", h2_style))
    story.append(Paragraph("• <b>Client-Server Architecture:</b> The client sends stateless requests with SAP ID, Subject, and Device ID. The server verifies and responds.", body_style))
    story.append(Paragraph("• <b>Dashboard Integration:</b> The Admin App polls `/server-network` and `/records` every 5 seconds to show active connections and logs.", body_style))
    story.append(Paragraph("• <b>Backend Processing:</b> The Java controller inspects IP addresses and MAC mappings before saving state.", body_style))
    story.append(Paragraph("• <b>Database Communication:</b> Managed via Spring Data JPA repositories, reading and storing data in MySQL `students` and `attendance_records` tables.", body_style))
    story.append(PageBreak())

    # ================= PAGE 5: AUTHENTICATION WORKFLOW =================
    story.append(Paragraph("4. Authentication Workflow", h1_style))
    story.append(Paragraph(
        "To check into a class, the app first queries the student's profile and validates device compatibility. Below is the workflow sequence:", body_style))
    
    story.append(Spacer(1, 10))
    story.append(create_registration_sequence_diagram())
    story.append(Spacer(1, 15))
    story.append(PageBreak())

    # ================= PAGE 6: ATTENDANCE & PROXY DETECTION =================
    story.append(Paragraph("5. Attendance Verification & Proxy Detection", h1_style))
    story.append(Paragraph(
        "The system implements a double-lock validation logic when a student submits attendance (POST `/mark`):", body_style))
    
    story.append(Paragraph("<b>1. Subnet Validation:</b>", h2_style))
    story.append(Paragraph(
        "The backend retrieves the client's connection IP address and matches it against the local adapter gateway. "
        "It splits both IPs by octets and compares the first three segments (e.g. `192.168.1.x` == `192.168.1.y`). "
        "If they differ, a network mismatch error is returned, preventing remote proxy submissions.", body_style))

    story.append(Paragraph("<b>2. Identity Verification (MAC-to-SAP Mapping):</b>", h2_style))
    story.append(Paragraph(
        "The system fetches the registered student record based on the client's physical MAC address. "
        "It then compares the logged-in SAP ID with the registered student's SAP ID. "
        "If they are identical, the log is recorded with status <b>'Present'</b>.", body_style))

    story.append(Paragraph("<b>3. Suspicious Activity Detection & Admin Alerts:</b>", h2_style))
    story.append(Paragraph(
        "If the logged-in SAP ID does *not* match the student registered to that device MAC address, "
        "the Proxy Intercept Engine triggers. It blocks the attendance log and inserts a <b>'PROXY'</b> status record, "
        "saving the offender's device profile alongside the target student. A red warning banner is updated instantly "
        "on the Admin Dashboard.", body_style))
    story.append(PageBreak())

    # ================= PAGE 6B: ATTENDANCE MARKING FLOWCHART =================
    story.append(Paragraph("5.1 Attendance Verification Flowchart", h2_style))
    story.append(Spacer(1, 10))
    story.append(create_attendance_flowchart())
    story.append(PageBreak())

    # ================= PAGE 7: IMPORTANT CODE EXTRACTS =================
    story.append(Paragraph("6. Key Source Code Logic", h1_style))
    story.append(Paragraph(
        "Below are sanitized, core source code snippets implementing the subnet checks, proxy interception, and registration logic:", body_style))
    
    # Java Subnet Match Code snippet
    subnet_code = """
// Java Subnet Verification Check
private boolean isSameSubnet(String ip1, String ip2) {
    if (ip1 == null || ip2 == null) return false;
    
    // Normalize IPv6 loopback to IPv4 loopback
    if (ip1.equals("0:0:0:0:0:0:0:1") || ip1.equals("127.0.0.1")) ip1 = "127.0.0.1";
    if (ip2.equals("0:0:0:0:0:0:0:1") || ip2.equals("127.0.0.1")) ip2 = "127.0.0.1";
    
    if (ip1.equals("127.0.0.1") || ip2.equals("127.0.0.1")) return true;
    
    String[] parts1 = ip1.split("\\\\.");
    String[] parts2 = ip2.split("\\\\.");
    if (parts1.length >= 3 && parts2.length >= 3) {
        return parts1[0].equals(parts2[0]) && 
               parts1[1].equals(parts2[1]) && 
               parts1[2].equals(parts2[2]);
    }
    return false;
}
"""
    story.append(Paragraph("<b>Subnet Matching Logic (Java):</b>", h2_style))
    story.append(Preformatted(subnet_code, code_style))
    story.append(Spacer(1, 10))

    # Java Proxy Intercept Code snippet
    proxy_code = """
// Java Proxy Interception & Logging
if (attemptedSapId != null && !attemptedSapId.trim().isEmpty() && !attemptedSapId.equals(baseByMac.getSapId())) {
    List<Student> victimList = repo.findBySapId(attemptedSapId);
    String victimName = "Unknown Student";
    if (!victimList.isEmpty()) {
        for (Student v : victimList) {
            if ("REGISTERED".equals(v.getStatus())) {
                victimName = v.getName();
                break;
            }
        }
    }
    Student proxyEntry = new Student();
    proxyEntry.setMac(mac);
    proxyEntry.setName(baseByMac.getName() + " (Proxy for " + victimName + ")");
    proxyEntry.setSapId(attemptedSapId);
    proxyEntry.setStatus("PROXY");
    proxyEntry.setTimestamp(LocalDateTime.now().toString());
    repo.save(proxyEntry);
    return "[PROXY DETECTED] \\nYou cannot mark attendance for someone else!";
}
"""
    story.append(Paragraph("<b>Proxy Detection Interceptor (Java):</b>", h2_style))
    story.append(Preformatted(proxy_code, code_style))
    story.append(PageBreak())

    # ================= PAGE 8-17: FIRST 10 PAGES =================
    story.append(Paragraph("7. First 10 Pages of Source Code", h1_style))
    story.append(Paragraph("The following pages contain the initial portion of the compiled project source code logic:", body_style))
    
    if os.path.exists(first_10_path):
        with open(first_10_path, 'r', encoding='utf-8', errors='ignore') as f:
            code_text = f.read()
        story.append(Preformatted(wrap_code_text(code_text), code_style))
    else:
        story.append(Paragraph("Error: First 10 pages source file not found.", body_style))
        
    story.append(PageBreak())

    # ================= PAGE 18-27: LAST 10 PAGES =================
    story.append(Paragraph("8. Last 10 Pages of Source Code", h1_style))
    story.append(Paragraph("The following pages contain the final portion of the compiled project source code logic:", body_style))
    
    if os.path.exists(last_10_path):
        with open(last_10_path, 'r', encoding='utf-8', errors='ignore') as f:
            code_text = f.read()
        story.append(Preformatted(wrap_code_text(code_text), code_style))
    else:
        story.append(Paragraph("Error: Last 10 pages source file not found.", body_style))
        
    story.append(PageBreak())

    # ================= PAGE 28: DECLARATION OF AUTHORSHIP =================
    story.append(Paragraph("9. Declaration of Original Authorship", h1_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "I, <b>Dhruv Kannojia</b>, resident of 24, Bapuji Nagar ITC Road Saharanpur Uttar Pradesh 247001, hereby declare that the computer software program titled "
        "\"Smart Attendance System for Proxy Attendance Detection and Prevention\" is a completely original work "
        "created and written by my own intellectual efforts.", body_style))
    
    story.append(Paragraph(
        "I declare that this work is original, has not been copied or plagiarized from any other source, and has not "
        "been published or commercially distributed in the public domain prior to this date. "
        "I retain full, exclusive ownership rights over this software application.", body_style))
    
    story.append(Spacer(1, 50))
    
    dec_data = [
        [Paragraph("<b>Author Name:</b>", body_style), Paragraph("Dhruv Kannojia", body_style)],
        [Paragraph("<b>Filing Date:</b>", body_style), Paragraph("___________________________", body_style)],
        [Paragraph("<b>Signature:</b>", body_style), Paragraph("___________________________", body_style)]
    ]
    dec_table = Table(dec_data, colWidths=[120, 300])
    dec_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 15),
    ]))
    story.append(dec_table)

    # Build the document using NumberedCanvas
    doc.build(story, canvasmaker=NumberedCanvas)
    print("ReportLab PDF compiled successfully.")

    if screenshot_count > 0:
        print(f"Merging {screenshot_count} screenshot pages and applying overlay...")
        
        temp_main_path = output_pdf_path + ".tmp"
        if os.path.exists(temp_main_path):
            try:
                os.remove(temp_main_path)
            except Exception:
                pass
                
        os.rename(output_pdf_path, temp_main_path)
        
        main_reader = PdfReader(temp_main_path)
        screenshot_reader = PdfReader(screenshot_pdf_path)
        writer = PdfWriter()
        
        # 1. Copy main report pages
        for page in main_reader.pages:
            writer.add_page(page)
            
        # 2. Add screenshot pages scaled and overlayed
        num_main_pages = len(main_reader.pages)
        total_pages = num_main_pages + screenshot_count
        
        scale_factor = 0.82
        scaled_w = 612 * scale_factor
        scaled_h = 792 * scale_factor
        tx = (612 - scaled_w) / 2
        ty = (792 - scaled_h) / 2
        
        for idx in range(screenshot_count):
            screenshot_page = screenshot_reader.pages[idx]
            current_page_num = num_main_pages + idx + 1
            
            # Apply scaling and translation to center inside margins
            op = Transformation().scale(scale_factor).translate(tx, ty)
            screenshot_page.add_transformation(op)
            
            # Generate overlay page
            temp_overlay_path = f"temp_overlay_{current_page_num}.pdf"
            create_screenshot_overlay_pdf(temp_overlay_path, current_page_num, total_pages)
            
            overlay_reader = PdfReader(temp_overlay_path)
            overlay_page = overlay_reader.pages[0]
            
            screenshot_page.merge_page(overlay_page)
            writer.add_page(screenshot_page)
            
            try:
                os.remove(temp_overlay_path)
            except Exception:
                pass
                
        with open(output_pdf_path, "wb") as f_out:
            writer.write(f_out)
            
        try:
            os.remove(temp_main_path)
        except Exception:
            pass
            
    print("PDF Successfully Built!")

if __name__ == "__main__":
    build_pdf()
