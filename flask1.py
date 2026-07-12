from flask import Flask,redirect,url_for,render_template,request,session,flash
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
from flask_login import login_user , logout_user,current_user,login_required,LoginManager

app = Flask(__name__)
app.secret_key = "ss"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.sqlite3'


db= SQLAlchemy(app)
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)

# import sys
# sys.modules['flask1'] = sys.modules[__name__] use only while migrating 

@login_manager.user_loader
def load_user(user_id):
    from models import users
    return db.session.get(users, int(user_id))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/view")
def view():
    from models import users
    return render_template("view.html",values=users.query.all())

@app.route("/login",methods=["POST",'GET'])
def login():
    from models import users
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
                return render_template("login.html")
            else:
                flash("password is wrong")
                return render_template("login.html")        
        else:
            flash("username is not found")  
            return render_template("login.html") 


@app.route("/signup",methods=['GET','POST'])
def signup():
    from models import users
    if current_user.is_authenticated: #if user is already logged-in and tries to signup
        return redirect(url_for("home"))
    if request.method=="GET":
        return render_template("signup.html")
    elif request.method=="POST":
        username= request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        hashed_password = bcrypt.generate_password_hash(password)
        if users.query.filter(users.username == username).first():
            flash("user already exixts")
            return render_template("signin.html")
        user = users(password=hashed_password,username= username,email=email)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for("login"))
    
@app.route("/logout")
def logout():
    logout_user()
    flash(f"Logged out successfully !",'info')
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)

 