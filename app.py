import os
from flask import Flask, render_template, request, redirect, url_for, flash
from dotenv import load_dotenv
from models import db, Group, Student, Grade

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-2026')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///university.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def calculate_student_gpa_monolith(grades):
    """Monolit ichidagi baholarni hisoblash funksiyasi (3-bosqichda ajratiladi)"""
    if not grades:
        return {"avg_score": 0.0, "gpa": 0.0, "status": "Baholanmagan", "scholarship": "Yo'q"}
    
    total_weighted_points = 0.0
    total_credits = 0
    total_score = 0.0
    failed_subjects = 0

    for g in grades:
        total_score += g.ball
        total_credits += g.kredit
        if g.ball >= 86:
            gp = 4.0
        elif g.ball >= 71:
            gp = 3.0
        elif g.ball >= 56:
            gp = 2.0
        else:
            gp = 0.0
            failed_subjects += 1
        total_weighted_points += gp * g.kredit

    avg_score = round(total_score / len(grades), 2)
    gpa = round(total_weighted_points / total_credits, 2) if total_credits > 0 else 0.0

    if failed_subjects > 0:
        status = f"Akademik qarzdor ({failed_subjects} ta fan)"
        scholarship = "Stipendiya berilmaydi"
    elif avg_score >= 86:
        status = "A'lochi talaba"
        scholarship = "Yuqori stipendiya (1.2x)"
    elif avg_score >= 71:
        status = "Yaxshi o'zlashtiruvchi"
        scholarship = "Bazaviy stipendiya (1.0x)"
    else:
        status = "Qoniqarli"
        scholarship = "Bazaviy stipendiya (1.0x)"

    return {"avg_score": avg_score, "gpa": gpa, "status": status, "scholarship": scholarship}

@app.route('/')
def index():
    search_query = request.args.get('q', '').strip()
    groups = Group.query.all()
    if search_query:
        students = Student.query.filter(
            (Student.fish.ilike(f'%{search_query}%')) |
            (Student.talaba_kodi.ilike(f'%{search_query}%'))
        ).all()
    else:
        students = Student.query.order_by(Student.id.desc()).all()

    student_records = []
    for st in students:
        calc = calculate_student_gpa_monolith(st.grades)
        student_records.append({"student": st, "metrics": calc})

    return render_template('index.html', records=student_records, groups=groups, search_query=search_query)

@app.route('/groups/add', methods=['POST'])
def add_group():
    name = request.form.get('group_name', '').strip()
    faculty = request.form.get('faculty', '').strip()
    course = int(request.form.get('course_year', 1))
    if name and faculty:
        if not Group.query.filter_by(guruh_nomi=name).first():
            db.session.add(Group(guruh_nomi=name, fakultet=faculty, kurs_bosqichi=course))
            db.session.commit()
            flash("Yangi guruh muvaffaqiyatli qo'shildi!", "success")
        else:
            flash("Bunday nomli guruh allaqachon mavjud!", "warning")
    return redirect(url_for('index'))

@app.route('/students/add', methods=['POST'])
def add_student():
    full_name = request.form.get('full_name', '').strip()
    student_code = request.form.get('student_code', '').strip()
    email = request.form.get('email', '').strip()
    group_id = request.form.get('group_id')
    if not (full_name and student_code and email and group_id):
        flash("Barcha maydonlarni to'ldirish shart!", "danger")
        return redirect(url_for('index'))
    db.session.add(Student(fish=full_name, talaba_kodi=student_code, elektron_pochta=email, guruh_id=int(group_id)))
    db.session.commit()
    flash("Talaba ro'yxatga olindi!", "success")
    return redirect(url_for('index'))

@app.route('/students/edit/<int:student_id>', methods=['POST'])
def edit_student(student_id):
    student = Student.query.get_or_404(student_id)
    student.fish = request.form.get('full_name', student.fish).strip()
    student.elektron_pochta = request.form.get('email', student.elektron_pochta).strip()
    student.guruh_id = int(request.form.get('group_id', student.guruh_id))
    db.session.commit()
    flash("Talaba ma'lumotlari yangilandi!", "info")
    return redirect(url_for('index'))

@app.route('/students/delete/<int:student_id>', methods=['POST'])
def delete_student(student_id):
    student = Student.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash("Talaba tizimdan o'chirildi!", "secondary")
    return redirect(url_for('index'))

@app.route('/grades/add/<int:student_id>', methods=['POST'])
def add_grade(student_id):
    student = Student.query.get_or_404(student_id)
    subject = request.form.get('subject_name', '').strip()
    score = float(request.form.get('score', 0))
    credits = int(request.form.get('credits', 4))
    if not subject or score < 0 or score > 100:
        flash("Noto'g'ri fan nomi yoki ball (0-100 oralig'ida bo'lishi kerak)!", "danger")
        return redirect(url_for('index'))
    db.session.add(Grade(talaba_id=student.id, fan_nomi=subject, ball=score, kredit=credits))
    db.session.commit()
    flash(f"{student.fish} uchun baho qo'shildi!", "success")
    return redirect(url_for('index'))
with app.app_context():
    db.create_all()
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
