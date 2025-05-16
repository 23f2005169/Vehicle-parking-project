from flask import Flask , render_template , request ,redirect , url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.sqlite3"

db = SQLAlchemy(app)
#---------------------DATABASES--------------------------
class user(db.Model ):
    __tablename__ = "user"
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    username = db.Column(db.String() , unique = True , nullable = False)
    password = db.Column(db.String(), nullable = False)
    email = db.Column(db.String() )
    phone_number =db.Column(db.Integer(), unique = True , nullable = False)
    address = db.Column(db.String() )
    pincode = db.Column(db.String() )
    reservations = db.relationship("reservation" ,backref = "user" )


class admin(db.Model):
    id = db.Column(db.Integer(), primary_key=True,autoincrement = True)
    username = db.Column(db.String(), unique=True)
    password = db.Column(db.String())

class parking_lot(db.Model):
    __tablename__ = "parking_lot"
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    prime_location = db.Column(db.Integer() ,nullable =False,unique = True)     
    price = db.Column(db.Float(),nullable = False) 
    address = db.Column(db.String(),nullable = False)
    pincode = db.Column(db.Integer(),nullable = False)
    max_number_of_spots = db.Column(db.Integer(),nullable = False)
    spots = db.relationship('parking_spot', backref="parking_lot")


class parking_spot(db.Model):
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    lot_id = db.Column(db.Integer(),db.ForeignKey("parking_lot.id") )
    status = db.Column(db.String(1) ,default = "A")
    reservations = db.relationship("reservation" ,backref = "parking_spot" )


class reservation(db.Model):
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    spot_id = db.Column(db.Integer(),db.ForeignKey("parking_spot.id"),nullable = False )
    user_id = db.Column(db.Integer(),db.ForeignKey("user.id"), nullable = False)
    parking_timestamp = db.Column(db.DateTime )
    release_timestamp = db.Column(db.DateTime)
    parking_cost = db.Column(db.Float)

def create_admin():
    username = "SuperUser"
    password = "SuperUserAdminPass"
    info = admin.query.filter(admin.username == username , admin.password == password).first()
    if info is None :
        admin_details = admin(username = username,password = password)
        db.session.add(admin_details)
        db.session.commit()
        

with app.app_context():
    db.create_all()
    create_admin()


@app.route('/')
def index():
    return render_template("index.html")

@app.route("/register" , methods = ["GET","POST"])
def add_user():
    if request.method == "GET":
        return render_template("register.html")
    
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        phone_number = request.form.get("phone_number")
        address = request.form.get("address")
        pincode = request.form.get("pincode")
        exists = user.query.filter_by(phone_number = phone_number).first()
        if not all([username, password, phone_number]):
            return "Missing required fields", 400
        if exists is None:
            db.session.add(user(username=username , password = password , email = email , phone_number = phone_number, address = address , pincode = pincode))
            db.session.commit()
            return render_template("success.html",placeholder = "registration")
        elif exists :  #mauybe it causes trouble , bee cautious
            return render_template("exists.html")
        else:
            "wrong requesst"


        

@app.route("/user/<int:name>")              #if it is int , only integer no special characters , if it is string , everything and anything is fine
def user_dashboard(name):
    persnal = f'<h1>Hello , {name}! </h1>'
    instruc = "<p> Change Yourself to change world </p>"
    return persnal + instruc



@app.route("/login" , methods = ["GET" , "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    elif request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        info = user.query.filter(user.username == username , user.password == password).first()
        if info is None:
            return render_template("doesn'texists.html")
        else:
            return render_template("user_dashboard.html",username = username)

@app.route("/Admin_login",methods =["GET","POST"])
def Admin_login():
    if request.method == "GET":
        return render_template("Admin_login.html")
    elif request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        info = admin.query.filter(admin.username == username , admin.password == password).first()
        if info is None:
            return render_template("doesn'texists.html")
        else:
            return render_template("admin_dashboard.html",username = username)


if __name__ == "__main__":
    app.run(debug = True)