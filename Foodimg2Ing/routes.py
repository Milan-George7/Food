from Foodimg2Ing.calorific import estimate_calories
from Foodimg2Ing.output import output
from flask import render_template, url_for, flash, redirect, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from Foodimg2Ing import app
from flask_sqlalchemy import SQLAlchemy
import os

# ==================================================
# SAFE DATABASE INITIALIZATION (NO LOGIC CHANGE)
# ==================================================
app.secret_key = os.getenv('SECRET_KEY', 'fallback_key_if_missing')

try:
    # Try using existing db (if defined in __init__.py)
    from Foodimg2Ing import db
except ImportError:
    # Fallback: create db safely here
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    db = SQLAlchemy(app)

# ==================================================
# DATABASE MODELS (UNCHANGED LOGIC)
# ==================================================

class User(db.Model):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Feedback(db.Model):
    __tablename__ = "feedback"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(120))
    message = db.Column(db.Text)


class Disease(db.Model):
    __tablename__ = "disease"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))


class RestrictedFood(db.Model):
    __tablename__ = "restricted_food"
    id = db.Column(db.Integer, primary_key=True)
    disease_id = db.Column(db.Integer, db.ForeignKey("disease.id"))
    food_name = db.Column(db.String(100))
    reason = db.Column(db.Text)

# ==================================================
# AUTO CREATE TABLES (SAFE, ONE-TIME)
# ==================================================

with app.app_context():
    db.create_all()

# ==================================================
# AUTH & BASIC PAGES (UNCHANGED LOGIC)
# ==================================================

@app.route("/")
def index():
    if "username" in session:
        return render_template("home.html")
    return redirect(url_for("login"))


@app.route("/home")
def home():
    if "username" in session:
        return render_template("home.html")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["uname"]).first()
        if user and check_password_hash(user.password, request.form["pwd"]):
            session["username"] = user.username
            return redirect(url_for("home"))
        flash("Invalid credentials")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        uname = request.form["uname"]
        pwd = generate_password_hash(request.form["pwd"])

        if User.query.filter_by(username=uname).first():
            flash("User already exists")
            return redirect(url_for("register"))

        db.session.add(User(username=uname, password=pwd))
        db.session.commit()
        flash("Registration successful")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("login"))

# ==================================================
# EXTRA PAGES (UNCHANGED LOGIC)
# ==================================================

@app.route("/services")
def services():
    return render_template("services.html")


@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        db.session.add(
            Feedback(
                name=request.form["name"],
                email=request.form["email"],
                message=request.form["message"],
            )
        )
        db.session.commit()
        flash("Feedback submitted")
    return render_template("feedback.html")


@app.route("/recommendation")
def recommendation():
    ingredients = session.get("ingredients", [])
    return render_template("recommendation.html", ingredients=ingredients)


@app.route("/disease-alerts")
def disease_alerts():
    diseases = Disease.query.all()
    ingredients = session.get("ingredients", [])
    return render_template(
        "disease_alerts.html",
        diseases=diseases,
        ingredients=ingredients,
    )


@app.route("/about")
def about():
    return render_template("about.html")

# ==================================================
# AI ROUTES (ABSOLUTELY UNCHANGED LOGIC)
# ==================================================
@app.route('/',methods=['POST','GET'])
def predict():
    imagefile=request.files['imagefile']
    image_path=os.path.join(app.root_path,'static\\images\\demo_imgs',imagefile.filename)
    imagefile.save(image_path)
    img="/images/demo_imgs/"+imagefile.filename
    title,ingredients,recipe = output(image_path)
    calories=[]
    for i in ingredients:
        print(i)
        calories.append( estimate_calories(i)) 
    print(calories)
  
    return render_template('predict.html',title=title,ingredients=ingredients,recipe=recipe,img=img,calories=calories)

@app.route('/<samplefoodname>')
def predictsample(samplefoodname):
    imagefile=os.path.join(app.root_path,'static\\images',str(samplefoodname)+".jpg")
    img="/images/"+str(samplefoodname)+".jpg"
    title,ingredients,recipe = output(imagefile)
    print(ingredients)
    calories=[]
    for i in ingredients:
        print(i)
        calories.append( estimate_calories(i)) 
    print(calories)
    return render_template('predict.html',title=title,ingredients=ingredients,recipe=recipe,img=img,calories=calories)