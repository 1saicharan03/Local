import re
from flask import redirect,url_for,render_template,request,session,flash
from local import app,db,bcrypt,login_manager
from flask_login import (login_user , logout_user,current_user,login_required)
from local.models import users , WorkerProfile
from functools import wraps
from flask import redirect , url_for , render_template , request, session ,flash,jsonify
from sqlalchemy import func,or_

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(users, int(user_id))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/view")
@login_required
def view():
    return render_template("view.html",values=users.query.all())

@app.route("/login",methods=["POST",'GET'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    if request.method=="GET":
        return render_template("login.html")
    elif request.method=="POST":
        username=request.form.get("username")
        password=request.form.get("password")
        user=users.query.filter(users.username == username).first()
        if user: 
            if bcrypt.check_password_hash(user.password,password):
                login_user(user)
                flash("Login Successful", "success")
                return redirect(url_for("home"))
            else:
                flash("password is wrong", "danger")
                return render_template("login.html")        
        else:
            flash("username is not found", "danger")
            return render_template("login.html") 


VALID_ROLES = {"worker","consumer"}
@app.route("/signup",methods=['GET','POST'])
def signup():
    if current_user.is_authenticated: #if user is already logged-in and tries to signup
        return redirect(url_for("home"))
    if request.method=="GET":
        return render_template("signup.html")


    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    email = request.form.get("email", "").strip()
    role = request.form.get("role", "consumer")
    phone = request.form.get("phone", "").strip()
    state = request.form.get("state", "").strip()
    city = request.form.get("city", "").strip()
    occupation = request.form.get("occupation", "").strip()

    if role not in VALID_ROLES:
        flash("Invalid role selected","danger")
        return render_template("signup.html")
    if role == "worker" and not occupation:
        flash("Workers must enter an occupation","warning")
        return render_template("signup.html")
    if users.query.filter(users.username == username).first():
        flash("user already exists","danger")
        return render_template("signup.html")

    hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
    user = users(username=username, password=hashed_password, email=email,
                 role=role, phone=phone or None,
                 state=state or None, city=city or None)
    if role == "worker":
        user.worker_profile = WorkerProfile(occupation=occupation)
    db.session.add(user)
    db.session.commit()
    return redirect(url_for("login"))


@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    state = request.args.get('state', '').strip()
    city = request.args.get('city', '').strip()

    # Only workers, joined with their profile
    query = users.query.join(users.worker_profile).filter(users.role == "worker")

    # Text match on occupation, name or bio
    if q:
        pattern = f"%{q}%"
        query = query.filter(or_(
            WorkerProfile.occupation.ilike(pattern),
            users.username.ilike(pattern),
            WorkerProfile.bio.ilike(pattern),
        ))

    # Location filters, case-insensitive
    if state:
        query = query.filter(func.lower(users.state) == state.lower())
    if city:
        query = query.filter(func.lower(users.city) == city.lower())

    # Available workers first, then most experienced
    results = query.order_by(
        WorkerProfile.is_available.desc(),
        WorkerProfile.experience.desc(),
    ).all()

    return render_template('search.html', query=q, state=state,
                           city=city, results=results)

def worker_required(view):
    """Use under @login_required. Redirects non-workers to their profile."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user.role != "worker":
            flash("That page is only for workers.", "warning")
            return redirect(url_for("profile"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/profile/edit", methods=["GET", "POST"])
@login_required
@worker_required
def profile_edit():
    wp = current_user.worker_profile

    if request.method == "GET":
        data = {
            "occupation": wp.occupation if wp else "",
            "charges": (wp.charges or "") if wp else "",
            "experience": wp.experience if wp and wp.experience is not None else "",
            "phone": current_user.phone or "",
            "bio": (wp.bio or "") if wp else "",
        }
        return render_template("profile_edit.html", wp=wp, data=data)

    # ---- POST ----
    data = {k: request.form.get(k, "").strip()
            for k in ("occupation", "charges", "experience", "phone", "bio")}
    errors = []

    if not data["occupation"]:
        errors.append("Occupation is required.")
    if len(data["charges"]) > 50:
        errors.append("Charges must be 50 characters or fewer.")

    experience = None
    if data["experience"]:
        if not data["experience"].isdigit() or int(data["experience"]) > 60:
            errors.append("Experience must be a whole number of years (0-60).")
        else:
            experience = int(data["experience"])

    digits = re.sub(r"\D", "", data["phone"])
    if not (10 <= len(digits) <= 15):
        errors.append("Enter a valid phone number.")

    if errors:
        for e in errors:
            flash(e, "danger")
        return render_template("profile_edit.html", wp=wp, data=data)

    if wp is None:                      # safety net for a worker with no profile row
        wp = WorkerProfile(occupation=data["occupation"])
        current_user.worker_profile = wp

    wp.occupation = data["occupation"]
    wp.charges = data["charges"] or None
    wp.experience = experience
    wp.bio = data["bio"] or None
    current_user.phone = data["phone"]

    db.session.commit()
    flash("Profile updated", "success")
    return redirect(url_for("profile"))


@app.route("/profile/availability", methods=["POST"])
@login_required
def toggle_availability():
    # JSON endpoint, so return JSON errors instead of redirects
    if current_user.role != "worker" or current_user.worker_profile is None:
        return jsonify(ok=False, error="Workers only"), 403

    wp = current_user.worker_profile
    wp.is_available = not wp.is_available
    db.session.commit()

    return jsonify(
        ok=True,
        is_available=wp.is_available,
        status="Available" if wp.is_available else "Busy",
    )


@app.route("/profile")
@login_required
def profile():
    return render_template("profile.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")
    
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash(f"Logged out successfully !",'info')
    return redirect(url_for('login'))


 