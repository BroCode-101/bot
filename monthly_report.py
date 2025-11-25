# monthly_report.py

def generate_monthly_report():
    import pandas as pd
    from datetime import datetime, timedelta
    from pymongo import MongoClient
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER
    import smtplib
    from email.message import EmailMessage

    salary = 50000
    today = datetime.now()

    if today.day != 1:
        return "⚠ Report can only be generated on the 1st day of the month."

    # -------------------------------
    # CONNECT TO MONGODB
    # -------------------------------
    client = MongoClient("mongodb+srv://saran:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority")
    db = client["expense_db"]
    collection = db["expenses"]

    # Previous month date range
    first_day_prev = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    last_day_prev = today.replace(day=1) - timedelta(days=1)

    # Fetch data
    records = list(collection.find({
        "timestamp": {"$gte": first_day_prev, "$lte": last_day_prev},
        "user_id": 1
    }))

    if not records:
        return "📭 No expense records found for previous month."

    # Convert to dataframe
    df = pd.DataFrame(records)
    df["Timestamp"] = pd.to_datetime(df["timestamp"])

    df["Formatted"] = df["Timestamp"].apply(
        lambda x: x.strftime("%d %b %Y %I:%M %p").lower()
    )

    total_expense = df["amount"].sum()

    # Financial status
    if total_expense < salary:
        status = "Profit"
        result = salary - total_expense
    elif total_expense > salary:
        status = "Loss"
        result = total_expense - salary
    else:
        status = "Break-even"
        result = 0

    # --------------------------------
    # SAVE CSV
    # --------------------------------
    csv_filename = f"expenses_{first_day_prev.year}_{first_day_prev.month}.csv"
    df.to_csv(csv_filename, index=False)

    # --------------------------------
    # CREATE PDF
    # --------------------------------
    pdf_filename = f"report_{first_day_prev.year}_{first_day_prev.month}.pdf"
    doc = SimpleDocTemplate(pdf_filename, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    month_name = first_day_prev.strftime("%B %Y")

    elements.append(Paragraph(f"Monthly Expense Report - {month_name}", styles["Title"]))
    elements.append(Spacer(1, 20))

    summary_text = f"""
    <b>Salary:</b> ₹{salary:,.2f}<br/>
    <b>Total Expense:</b> ₹{total_expense:,.2f}<br/>
    <b>Status:</b> {status}<br/>
    <b>Difference:</b> ₹{result:,.2f}
    """

    elements.append(Paragraph(summary_text, styles["Normal"]))
    elements.append(Spacer(1, 20))

    table_data = [["#", "Category", "Amount (₹)", "Date"]]

    for idx, row in enumerate(df.itertuples(), 1):
        table_data.append([idx, row.category, row.amount, row.Formatted])

    summary_table = Table(table_data, colWidths=[0.5*inch, 2*inch, 1.2*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (2, 1), (2, -1), 'RIGHT'),
    ]))

    elements.append(summary_table)
    doc.build(elements)

    # --------------------------------
    # SEND EMAIL
    # --------------------------------
    EMAIL_USER = "saran.webronic@gmail.com"
    EMAIL_PASS = "ordu yyie evcr cbdw"
    TO_EMAIL = "vmk.webronic@gmail.com"

    msg = EmailMessage()
    msg["Subject"] = f"Monthly Expense Report - {month_name}"
    msg["From"] = EMAIL_USER
    msg["To"] = TO_EMAIL
    msg.set_content(f"Attached is your monthly expense report for {month_name}.\nStatus: {status}, Amount: ₹{result:,.2f}")

    with open(csv_filename, "rb") as f:
        msg.add_attachment(f.read(), maintype="text", subtype="csv", filename=csv_filename)

    with open(pdf_filename, "rb") as f:
        msg.add_attachment(f.read(), maintype="application", subtype="pdf", filename=pdf_filename)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_USER, EMAIL_PASS)
        smtp.send_message(msg)

    return f"📄 Report generated & 📧 Email sent successfully for {month_name}!"
