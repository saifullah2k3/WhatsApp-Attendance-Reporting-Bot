from fpdf import FPDF
from fpdf.enums import XPos, YPos


def clean_cell(cell):
    """Clean cell data for HTML output."""
    if cell is None:
        return ""
    return str(cell)


def generate_html_table(rows):
    """Generate HTML table with attendance records."""
    # Create HTML Table
    html = """
    <html><head><style>
    table {width: 100%; border-collapse: collapse;}
    th, td {border: 1px solid black; padding: 5px; text-align: center;}
    th {background-color: #4F81BD; color: white;}
    </style></head><body>
    <h2 style='text-align:center;'>Attendance Record</h2>
    <table>
        <tr>
            <th>Employee ID</th>
            <th>Name</th>
            <th>Date</th>
            <th>Clock In</th>
            <th>Clock Out</th>
            <th>Late In</th>
            <th>Early Out</th>
            <th>Absence</th>
            <th>Department</th>
        </tr>
    """

    for row in rows:
        html += "<tr>" + "".join(f"<td>{clean_cell(cell)}</td>" for cell in row) + "</tr>"

    html += "</table></body></html>"
    return html


def build_pdf(rows, summary, name, month_year) -> str:
    """Build PDF with timesheet information matching HTML table format."""
    pdf = FPDF(orientation='L')  # Landscape orientation for wider table
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    title = f"Attendance Record - {name.title()} - {month_year}"
    pdf.cell(0, 10, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.ln(8)

    # ---- Summary ----
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Summary", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", size=10)
    summary_text = " | ".join([f"{label}: {value}" for label, value in summary.items()])
    pdf.cell(0, 7, summary_text, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(5)

    # ---- Attendance Table ----
    pdf.set_font("Helvetica", "B", 10)
    
    # Create table with exact HTML structure:
    # Employee ID, Name, Date, Clock In, Clock Out, Late In, Early Out, Absence, Department
    col_widths = [20, 35, 25, 25, 25, 20, 20, 20, 35]  # Adjusted for landscape
    headers = ["Employee ID", "Name", "Date", "Clock In", "Clock Out", "Late In", "Early Out", "Absence", "Department"]
    
    # Header row with styling (matching HTML: th {background-color: #4F81BD; color: white;})
    pdf.set_fill_color(79, 129, 189)  # #4F81BD in RGB
    pdf.set_text_color(255, 255, 255)  # White text
    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, border=1, align="C", fill=True)
    pdf.ln()
    
    # Reset colors for data rows (matching HTML: td {border: 1px solid black; padding: 5px; text-align: center;})
    pdf.set_fill_color(255, 255, 255)  # White background
    pdf.set_text_color(0, 0, 0)  # Black text
    pdf.set_font("Helvetica", size=8)
    row_height = 8
    
    # Data rows
    for idx, row in enumerate(rows):
        # Check if we need a new page (leave some margin at bottom)
        if pdf.get_y() > 170:  # Adjusted for landscape
            pdf.add_page()
            # Redraw header with styling
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_fill_color(79, 129, 189)  # #4F81BD in RGB
            pdf.set_text_color(255, 255, 255)  # White text
            for i, header in enumerate(headers):
                pdf.cell(col_widths[i], 10, header, border=1, align="C", fill=True)
            pdf.ln()
            # Reset colors for data
            pdf.set_fill_color(255, 255, 255)  # White background
            pdf.set_text_color(0, 0, 0)  # Black text
            pdf.set_font("Helvetica", size=8)
        
        # Format each cell, handling potential None values
        formatted_row = []
        for cell in row:
            if cell is None:
                formatted_row.append("")
            else:
                formatted_row.append(str(cell))
        
        # Write row data (limit to 9 columns to match HTML table)
        for i, cell in enumerate(formatted_row[:9]):
            # Align numeric values to center, text to center (matching HTML td text-align: center)
            align = "C"
            pdf.cell(col_widths[i], row_height, cell, border=1, align=align)
        pdf.ln()

    # Clean filename: remove quotes and spaces
    clean_month = month_year.replace(' ', '_').replace("'", '')
    clean_name = name.replace(' ', '_').replace("'", '').replace("/", "_")
    filename = f"attendance_record_{clean_name}_{clean_month}.pdf"
    pdf.output(filename)
    return filename


def generate_attendance_report(rows, summary, name, month_year):
    """
    Generate complete attendance report (both HTML and PDF)
    
    Args:
        rows (list): Attendance records
        summary (dict): Summary statistics
        name (str): Employee name
        month_year (str): Month and year
    
    Returns:
        dict: Contains 'pdf_path' and 'html_content'
    """
    try:
        # Generate PDF
        pdf_path = build_pdf(rows, summary, name, month_year)
        
        # Generate HTML
        html_content = generate_html_table(rows)
        
        return {
            'pdf_path': pdf_path,
            'html_content': html_content,
            'success': True
        }
    except Exception as e:
        return {
            'pdf_path': None,
            'html_content': None,
            'success': False,
            'error': str(e)
        }

