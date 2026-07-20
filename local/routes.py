from flask import redirect,url_for,render_template,request,session,flash
from local import app,db,bcrypt,login_manager
from flask_login import (login_user , logout_user,current_user,login_required)
from local.models import users

# import sys
# sys.modules['flask1'] = sys.modules[__name__] use only while migrating 

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(users, int(user_id))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/view")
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
                flash("password is wrong")
                return render_template("login.html")        
        else:
            flash("username is not found")  
            return render_template("login.html") 


@app.route("/signup",methods=['GET','POST'])
def signup():
    if current_user.is_authenticated: #if user is already logged-in and tries to signup
        return redirect(url_for("home"))
    if request.method=="GET":
        return render_template("signup.html")
    elif request.method=="POST":
        username= request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        hashed_password = bcrypt.generate_password_hash(password).decode("utf-8")
        if users.query.filter(users.username == username).first():
            flash("user already exists")
            return render_template("signup.html")
        user = users(password=hashed_password,username= username,email=email)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    
@app.route("/logout")
def logout():
    logout_user()
    flash(f"Logged out successfully !",'info')
    return redirect(url_for('login'))


 