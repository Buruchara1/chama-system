from flask import Flask, render_template, request, redirect, url_for, flash, session 
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from flask import make_response
from datetime import datetime
import io
from flask import send_file
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
import re
import os
from flask import jsonify

# -----------------------------
# APP CONFIGURATION
# -----------------------------
app = Flask(__name__)
app.secret_key = "chama_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chama.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
#email configuration
from flask_mail import Mail, Message

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'your_email@gmail.com'
app.config['MAIL_PASSWORD'] = 'your_app_password'
app.config['MAIL_DEFAULT_SENDER'] = 'your_email@gmail.com'

mail = Mail(app)
# -----------------------------
# DATABASE MODELS
# -----------------------------
class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    contribution = db.Column(db.Integer, default=0)
    dividends = db.Column(db.Integer, default=0)
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120), unique=True)


class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fullname = db.Column(db.String(100))
    admin_type = db.Column(db.String(50), default="Super Admin")
    username = db.Column(db.String(50), unique=True)
    password = db.Column(db.String(100))
    @property
    def is_super_admin(self):
        return self.admin_type == "Chairperson"

class Contribution(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('member.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    month = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
class Loan(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    member_id = db.Column(db.Integer, db.ForeignKey('member.id'), nullable=False)

    amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, default=0.1)  # 10%

    status = db.Column(db.String(20), default="Pending")  
    # Pending | Approved | Paid | Rejected

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)

    # Optional (future upgrade)
    amount_paid = db.Column(db.Float, default=0)  
    duration = db.Column(db.Integer)  
    
class SecretKey(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(100), unique=True)
    is_used = db.Column(db.Boolean, default=False)
    used_by = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
#password function
def is_strong_password(password):
    return (
        len(password) >= 8 and
        re.search(r"[A-Z]", password) and
        re.search(r"[a-z]", password) and
        re.search(r"[0-9]", password) and
        re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)
    )
    #phone helper function
def format_phone(number):
    number = number.strip()

    # convert 07XXXXXXXX → +2547XXXXXXXX
    if number.startswith("0"):
        number = "+254" + number[1:]

    return number
#email helper function
def send_email(to_email, subject, message_body):
    try:
        msg = Message(subject, recipients=[to_email])
        msg.body = message_body
        mail.send(msg)
        print("Email sent successfully")
    except Exception as e:
        print("Email error:", e)
# PASSWORD VALIDATION (DETAILED FEEDBACK)
# -----------------------------
def check_password_strength(password):
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")

    if not re.search(r"[A-Z]", password):
        errors.append("Must include at least one uppercase letter")

    if not re.search(r"[a-z]", password):
        errors.append("Must include at least one lowercase letter")

    if not re.search(r"[0-9]", password):
        errors.append("Must include at least one number")

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("Must include at least one special character")

    return errors
#phone NO fix route
@app.route('/fix_phones')
def fix_phones():
    members = Member.query.all()

    for m in members:
        if m.phone:
            m.phone = format_phone(m.phone)

    db.session.commit()
    return "Phone numbers fixed"
# -----------------------------
# HOME
# -----------------------------
@app.route('/')
def home():
    return render_template('index.html')

#/dividends

# -----------------------------
# MEMBER LOGIN
# -----------------------------
@app.route('/member_login', methods=['GET', 'POST'])
def member_login():
    if request.method == 'POST':
        user = Member.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if user:
            session['member_id'] = user.id
            session['member_name'] = user.fullname
            flash("Login Successful!", "success")
            return redirect(url_for('member_dashboard'))
        else:
            flash("Invalid Credentials", "danger")
    return render_template('login.html')

# -----------------------------
# MEMBER REGISTRATION
# -----------------------------
@app.route('/member_register', methods=['GET', 'POST'])
def member_register():

    if request.method == 'POST':
        fullname = request.form['fullname']
        username = request.form['username']
        password = request.form['password']
        phone = format_phone(request.form.get('phone'))
        email = request.form.get('email')

        errors = {}

        # -----------------------------
        # USERNAME CHECK
        # -----------------------------
        if Member.query.filter_by(username=username).first():
            errors['username'] = "Username already exists"

        # -----------------------------
        # PASSWORD CHECK
        # -----------------------------
        password_errors = check_password_strength(password)
        if password_errors:
            errors['password'] = password_errors

        # -----------------------------
        # IF ERRORS → RETURN SAME PAGE (NO REDIRECT)
        # -----------------------------
        if errors:
            return render_template(
                'member_register.html',
                errors=errors,
                old_data=request.form
            )

        # -----------------------------
        # SAVE MEMBER
        # -----------------------------
        new_member = Member(
            fullname=fullname,
            username=username,
            password=password,
            phone=phone,
            email=email
        )

        db.session.add(new_member)
        db.session.commit()

        flash("Registration successful!", "success")
        return redirect(url_for('member_login'))

    return render_template('member_register.html', errors={}, old_data={})
# -----------------------------
# MEMBER DASHBOARD
# -----------------------------
from datetime import datetime

@app.route('/member_dashboard')
def member_dashboard():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    member = Member.query.get(session['member_id'])

    # --- REAL CONTRIBUTIONS ---
    contributions = Contribution.query.filter_by(member_id=member.id).all()
    total_contributions = sum(c.amount for c in contributions)

    # --- MONTHLY CONTRIBUTIONS FOR GRAPH ---
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    contributions_by_month = []
    for m in months:
        month_total = sum(c.amount for c in contributions if c.month == m)
        contributions_by_month.append(month_total)

    # --- DIVIDENDS (5%) ---
    rate = 0.05
    total_dividends = round(total_contributions * rate, 2)

    # Profile pic (unchanged)
    profile_pic_url = "/static/default_profile.png"

    return render_template(
        'member_dashboard.html',
        member=member,
        total_contributions=total_contributions,
        dividends=total_dividends,
        pending_contributions="",  # handled in JS countdown
        months=months,
        contributions_by_month=contributions_by_month,
        profile_pic_url=profile_pic_url
    )
# -----------------------------
# TRACK CONTRIBUTIONS
# -----------------------------
@app.route('/track_contributions', methods=['GET', 'POST'])
def track_contributions():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    member = Member.query.get(session['member_id'])
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    contributions = Contribution.query.filter_by(member_id=member.id).all()

    # Filter by month
    filtered_contributions = contributions
    if request.method == 'POST' and request.form.get('filter'):
        selected_month = request.form.get('month')
        filtered_contributions = [c for c in contributions if c.month == selected_month]

    # Download CSV
    if request.method == 'POST' and request.form.get('download'):
        df = pd.DataFrame([{'Month': c.month, 'Amount': c.amount} for c in filtered_contributions])
        output = io.BytesIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return send_file(
            output,
            mimetype='text/csv',
            download_name=f"{member.fullname}_contributions.csv",
            as_attachment=True
        )

    total_contributions = sum(c.amount for c in filtered_contributions)

    # Chart uses filtered contributions for dynamic update
    chart_months = [c.month for c in filtered_contributions]
    chart_amounts = [c.amount for c in filtered_contributions]

    return render_template(
        'track_contributions.html',
        member=member,
        months=months,
        contributions=filtered_contributions,
        total_contributions=total_contributions,
        chart_months=chart_months,
        chart_amounts=chart_amounts
    )

# -----------------------------
# MAKE CONTRIBUTION
# -----------------------------

@app.route('/make_contribution', methods=['POST'])
def make_contribution():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    amount = request.form.get('amount')

    if not amount or float(amount) <= 0:
        flash("Invalid contribution amount.", "danger")
        return redirect(url_for('track_contributions'))

    # SAVE CONTRIBUTION
    month = datetime.now().strftime("%b")

    new_contribution = Contribution(
        member_id=session['member_id'],
        amount=float(amount),
        month=month
    )

    db.session.add(new_contribution)
    db.session.commit()

    # SEND EMAIL
    member = Member.query.get(session['member_id'])

    email_subject = "Contribution Received"
    email_body = f"""
    Hello {member.fullname},

    We have received your contribution of KES {amount}.
    Thank you for staying consistent.

    Regards,
    MAPATO Chama 
    """

    send_email(member.email, email_subject, email_body)

    # ✅ IMPORTANT: RETURN RESPONSE
    flash("Contribution added successfully!", "success")
    return redirect(url_for('track_contributions'))
    #dividends calculator
@app.route('/dividends', methods=['GET', 'POST'])
def dividends():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    member = Member.query.get(session['member_id'])

    # Fetch real contributions
    contributions = Contribution.query.filter_by(member_id=member.id).all()

    # Dividend rate (5%)
    rate = 0.05

    # Group by month
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    dividends_by_month = []

    for m in months:
        month_total = sum(c.amount for c in contributions if c.month == m)
        dividends_by_month.append(round(month_total * rate, 2))

    total_dividends = sum(dividends_by_month)

    # Optional calculator (manual input)
    calculated_dividend = None
    if request.method == 'POST':
        contribution_amount = float(request.form['contribution'])
        calculated_dividend = round(contribution_amount * rate, 2)

    return render_template(
        'dividends.html',
        member=member,
        months=months,
        dividends_by_month=dividends_by_month,
        total_dividends=total_dividends,
        calculated_dividend=calculated_dividend
    )
    #download statement
@app.route('/download_statement')
def download_statement():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    # ✅ FIX: use Member (NOT User)
    member = Member.query.get(session['member_id'])

    elements.append(Paragraph("MAPATO CHAMA", styles['Title']))
    elements.append(Paragraph("Contribution Statement", styles['Heading2']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(f"Member: {member.fullname}", styles['Normal']))
    elements.append(Spacer(1, 12))

    # ✅ FIX: use member_id (NOT user_id)
    contributions = Contribution.query.filter_by(member_id=member.id).all()

    data = [["Month", "Amount (KES)"]]
    total = 0

    for c in contributions:
        data.append([c.month, str(c.amount)])
        total += c.amount

    data.append(["Total", str(total)])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,-1), (-1,-1), colors.lightgrey)
    ]))

    elements.append(table)

    doc.build(elements)

    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="statement.pdf", mimetype='application/pdf')
#loans route
@app.route('/loans')
def loans():
    if 'member_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('member_login'))

    member = Member.query.get(session['member_id'])
    loans = Loan.query.filter_by(member_id=member.id).all()
    approved_loans = [l for l in loans if l.status == "Approved"]

    # totals
    total_loan = sum(l.amount for l in approved_loans)
    total_payable = sum(l.amount + (l.amount * l.interest_rate) for l in approved_loans)

    # graph data (dates like Apr 10)
    loan_dates = [l.created_at.strftime('%b %d') for l in loans]
    loan_amounts = [l.amount for l in loans]

    return render_template(
        'loans.html',
        member=member,
        loans=loans,
        total_loan=total_loan,
        total_payable=total_payable,
        loan_dates=loan_dates,
        loan_amounts=loan_amounts
    )
# -----------------------------
# REQUEST LOAN
# -----------------------------
from datetime import datetime, timedelta

@app.route('/request_loan', methods=['POST'])
def request_loan():
    if 'member_id' not in session:
        return redirect(url_for('member_login'))

    try:
        amount = request.form.get('amount')
        duration = request.form.get('duration')

        if not amount or not duration:
            flash("Fill all fields", "danger")
            return redirect(url_for('loans'))

        amount = float(amount)
        duration = int(duration)

        due_date = datetime.utcnow() + timedelta(days=30 * duration)

        loan = Loan(
            member_id=session['member_id'],
            amount=amount,
            duration=duration,
            due_date=due_date
        )

        db.session.add(loan)
        db.session.commit()

        flash("Loan request submitted!", "success")
        return redirect(url_for('loans'))

    except Exception as e:
        print("ERROR:", e)
        flash("Loan request failed", "danger")
        return redirect(url_for('loans'))
    
    #......................
    #payloan route
@app.route('/pay_loan/<int:loan_id>', methods=['POST'])
def pay_loan(loan_id):
    if 'member_id' not in session:
        return redirect(url_for('member_login'))

    loan = Loan.query.get_or_404(loan_id)

    if loan.member_id != session['member_id']:
        flash("Unauthorized action", "danger")
        return redirect(url_for('loans'))

    loan.status = "Paid"
    loan.amount_paid = loan.amount + (loan.amount * loan.interest_rate)

    db.session.commit()

    flash("Loan marked as paid", "success")
    return redirect(url_for('loans'))
# -----------------------------
# ADMIN LOGIN
# -----------------------------
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin = Admin.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if admin:
            session['admin_id'] = admin.id
            session['admin_name'] = admin.fullname
            flash("Admin Login Successful!", "success")
            return redirect(url_for('admin_dashboard2'))
        else:
            flash("Invalid Credentials", "danger")
    return render_template('admin_login.html')


# -----------------------------
# ADMIN REGISTRATION
# -----------------------------
@app.route('/admin_register', methods=['GET', 'POST'])
def admin_register():

    errors = {}
    old_data = {}

    if request.method == 'POST':
        existing_admin = Admin.query.first()
        old_data = request.form.to_dict()

        fullname = request.form.get('fullname')
        username = request.form.get('username')
        password = request.form.get('password')
        admin_type = request.form.get('admin_type')
        secret_key_input = request.form.get('secret_key')

        # ---------------- USERNAME CHECK ----------------
        if Admin.query.filter_by(username=username).first():
            errors['username'] = "Username already taken"

        # ---------------- PASSWORD CHECK ----------------
        password_errors = check_password_strength(password)
        if password_errors:
            errors['password'] = password_errors

        key = None

        # ---------------- SECRET KEY LOGIC ----------------
        if existing_admin:
            # AFTER FIRST ADMIN → REQUIRE KEY
            if not secret_key_input:
                errors['secret_key'] = "Secret key required"
            else:
                key = SecretKey.query.filter_by(code=secret_key_input).first()

                if not key:
                    errors['secret_key'] = "Invalid secret key"
                elif key.is_used:
                    errors['secret_key'] = f"Key already used by {key.used_by}"

        # ---------------- STOP IF ERRORS ----------------
        if errors:
            return render_template(
                'admin_register.html',
                errors=errors,
                old_data=old_data
            )

        # ---------------- CREATE ADMIN ----------------
        if not existing_admin:
            admin_type = "Chairperson"   # FIRST ADMIN
        else:
            admin_type = "Admin"         # OTHERS

        new_admin = Admin(
            fullname=fullname,
            username=username,
            password=password,
            admin_type=admin_type
        )

        db.session.add(new_admin)

        # ---------------- MARK KEY USED ----------------
        if key:
            key.is_used = True
            key.used_by = username

        db.session.commit()

        flash("Admin registered successfully!", "success")
        return redirect(url_for('admin_login'))

    return render_template('admin_register.html', errors={}, old_data={})
# -----------------------------
# ADMIN DASHBOARD2 
# -----------------------------
from collections import defaultdict

@app.route('/admin_dashboard2')
def admin_dashboard2():
    if 'admin_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    admin = Admin.query.get(session['admin_id'])
    members = Member.query.all()

    # --- FETCH ALL CONTRIBUTIONS ---
    contributions = Contribution.query.all()

    # --- CALCULATE MEMBER TOTALS ---
    member_contributions = defaultdict(float)

    for c in contributions:
        member_contributions[c.member_id] += c.amount

    # Assign real values to each member
    for m in members:
        total = member_contributions[m.id]
        m.contribution = total
        m.dividends = round(total * 0.05, 2)  # 5% dividend

    # --- GROUP MONTHLY DATA ---
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    contributions_by_month = []

    for m in months:
        month_total = sum(c.amount for c in contributions if c.month == m)
        contributions_by_month.append(month_total)

    # --- TOTAL GROUP SAVINGS ---
    total_savings = sum(contributions_by_month)

    return render_template(
        'admin_dashboard2.html',
        admin=admin, 
        admin_name=admin.fullname,
        members=members,
        months=months,
        contributions_by_month=contributions_by_month,
        total_savings=total_savings
    )
#admin secret keys route
@app.route('/admin_keys')
def admin_keys():
    if 'admin_id' not in session:
        flash("Please log in first.", "warning")
        return redirect(url_for('admin_login'))

    admin = Admin.query.get(session['admin_id'])

    # Optional safety: only super admin allowed
    if admin.admin_type != "Chairperson":
        flash("Unauthorized access", "danger")
        return redirect(url_for('admin_dashboard2'))

    # TEMP DATA (until you create DB model later)
    keys = SecretKey.query.order_by(SecretKey.created_at.desc()).all()

    return render_template('admin_keys.html', keys=keys, admin=admin)
# -----------------------------
# MEMBER MANAGEMENT ACTIONS
# -----------------------------
@app.route('/edit_member/<int:member_id>', methods=['POST'])
def edit_member(member_id):
    member = Member.query.get_or_404(member_id)
    # Example: just increment contribution for demo
    member.contribution += 1000
    db.session.commit()
    flash(f"{member.fullname} updated successfully.", "success")
    return redirect(url_for('admin_dashboard2'))

@app.route('/remove_member/<int:member_id>', methods=['POST'])
def remove_member(member_id):
    member = Member.query.get_or_404(member_id)
    db.session.delete(member)
    db.session.commit()
    flash(f"{member.fullname} removed successfully.", "success")
    return redirect(url_for('admin_dashboard2'))

#admin_loans route
@app.route('/admin_loans')
def admin_loans():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    loans = Loan.query.order_by(Loan.created_at.desc()).all()

    return render_template('admin_loans.html', loans=loans)

#approve_loan
@app.route('/approve_loan/<int:loan_id>')
def approve_loan(loan_id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    loan = Loan.query.get_or_404(loan_id)
    loan.status = "Approved"
    db.session.commit()

    member = Member.query.get(loan.member_id)

    email_subject = "Loan Approved"
    email_body = f"""
    Hello {member.fullname},

    Your loan of KES {loan.amount} has been approved.
    It will be processed shortly.

    Regards,
    MAPATO Chama 
    """

    send_email(member.email, email_subject, email_body)

    flash("Loan approved successfully", "success")
    return redirect(url_for('admin_loans'))

#reject_loan
@app.route('/reject_loan/<int:loan_id>')
def reject_loan(loan_id):
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    loan = Loan.query.get_or_404(loan_id)
    loan.status = "Rejected"
    db.session.commit()

    flash("Loan rejected", "danger")
    return redirect(url_for('admin_loans'))

#generate secrete keys
import secrets

@app.route('/generate_key', methods=['POST'])
def generate_key():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    admin = Admin.query.get(session['admin_id'])

    # only super admin allowed
    if admin.admin_type != "Chairperson":
        flash("Unauthorized", "danger")
        return redirect(url_for('admin_dashboard2'))

    # generate secure key
    new_key = SecretKey(
        code=secrets.token_hex(8)  # e.g. a3f91c8b2d4e91aa
    )

    db.session.add(new_key)
    db.session.commit()

    flash("Secret key generated successfully!", "success")
    return redirect(url_for('admin_keys'))
# -----------------------------
# LOGOUT
# -----------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('home'))

# -----------------------------
# DATABASE INIT
# -----------------------------
with app.app_context():
    db.create_all()
    

# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
    