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
        
#check if admin has been creayed or not 

with app.app_context():
    db.create_all()
    create_admin()
