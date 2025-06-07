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
    prime_location = db.Column(db.String() ,nullable =False,unique = True)     
    price = db.Column(db.Float(),nullable = False) 
    address = db.Column(db.String(),nullable = False)
    pincode = db.Column(db.Integer(),nullable = False)
    max_number_of_spots = db.Column(db.Integer(),nullable = False)
    spots = db.relationship('parking_spot', backref="parking_lot")


class parking_spot(db.Model):
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    lot_id = db.Column(db.Integer(),db.ForeignKey("parking_lot.id") )
    status = db.Column(db.String(1) ,default = "A") #it's "O" - occupied , "R"-reserved or "A" - available
    reservations = db.relationship("reservation" ,backref = "parking_spot" )


class reservation(db.Model):
    id = db.Column(db.Integer(),primary_key = True,autoincrement = True )
    spot_id = db.Column(db.Integer(),db.ForeignKey("parking_spot.id"),nullable = False )
    user_id = db.Column(db.Integer(),db.ForeignKey("user.id"), nullable = False)
    vehicle_number = db.Column (db.String)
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

#---------------------------------USER METHODS ------------------------------------------------------------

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
            return render_template("success.html",placeholder = "registration is done")
        elif exists :  #mauybe it causes trouble , bee cautious
            return render_template("exists.html")
        else:
            "wrong requesst"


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
            return redirect(url_for("user_dashboard",username = username))

@app.route("/user_dashboard/<string:username>" , methods=["GET","POST"])                #if it is int , only integer no special characters , if it is string , everything and anything is fine
def user_dashboard(username):
    if request.method == "GET":
        user_det = user.query.filter_by(username = username).first()
        reserves = reservation.query.filter_by(user_id = user_det.id).all()
        reservation_O =[]
        for i in reserves:
            if i.parking_spot.status == "O":
                reservation_O.append(i)

        return render_template("user_dashboard.html" ,username = username, reservation_O = reservation_O )
    if request.method == "POST":
        return redirect(url_for("search_in_user" , username = username))

@app.route("/user_dashboard/<string:username>/parking_history" , methods=["GET"])                #if it is int , only integer no special characters , if it is string , everything and anything is fine
def parking_history(username):
    user_det = user.query.filter_by(username = username).first()
    reservatn = reservation.query.filter_by(user_id = user_det.id).all()
    return render_template("parking_history_user.html",reservatn = reservatn ,username =username)

@app.route("/user_dashboard/<string:username>/search_in_user", methods=["GET", "POST"])
def search_in_user(username):
    results = []
    query = ""

    if request.method == "POST":
        query = request.form.get("query","").lower()

        if query:
            results = parking_lot.query.filter(
                (parking_lot.prime_location.like(f"%{query}%")) |
                (parking_lot.address.like(f"%{query}%")) |
                (parking_lot.pincode.like(f"%{query}%"))
            ).all()

    return render_template("search_in_user.html", results=results, query=query , username = username)

@app.route("/user_dashboard/<string:username>/search_in_user/book_aspot/<int:lot_id>", methods=["GET", "POST"])
def book_aspot(username,lot_id):
    user_det = user.query.filter_by(username = username).first()
    spots = parking_spot.query.filter_by(lot_id = lot_id).all()
    if request.method == "GET":
        booking = "False"
        for spot in spots:
            if spot.status == "A":
                booking = "True"
                return render_template("book_aspot.html" , spot = spot ,user = user_det,lot_id =lot_id )
        if booking == "False":
            return render_template("spot_not_available.html")
    if request.method == "POST":
        spot_id = request.form['spot_id'] 
        lot_id = request.form['lot_id']
        user_id = request.form['user_id']
        vehicle_number =request.form['vehicle_number']
        reservatn = reservation(spot_id = spot_id , user_id = user_id , vehicle_number = vehicle_number)
        db.session.add(reservatn)
        resv_spot = parking_spot.query.filter_by(id = spot_id).first()
        resv_spot.status = "R"
        db.session.commit()
        return render_template("reservation_success.html",username = user_det.username , lot_id = lot_id , spot_id = spot_id)



@app.route("/user_dashboard/<string:username>/reserved_spots", methods=["GET"])
def view_reserved_spots(username):
    user_det = user.query.filter_by(username=username).first()
    reserved_spots = []
    reservatn = reservation.query.filter_by(user_id=user_det.id).all()
    for res in  reservatn:
        if res.parking_spot.status == "R":
            reserved_spots.append(res)
    return render_template("reserved_spots.html", spots=reserved_spots, username=username)  


@app.route("/occupy_spot/<int:reservation_id>", methods=["GET"])
def occupy_spot(reservation_id):
    reservatn = reservation.query.filter_by(id = reservation_id).first()
    spot = parking_spot.query.get(reservatn.spot_id)

    if spot.status == "R":
        spot.status = "O"
        reservatn.parking_timestamp = datetime.now()
        db.session.commit()
        return render_template("success.html", placeholder="Spot is now occupied.")

@app.route("/release_spot/<int:reservation_id>", methods=["GET"])
def release_spot(reservation_id):
    reservatn = reservation.query.filter_by(id = reservation_id).first()
    spot = parking_spot.query.get(reservatn.spot_id)

    if spot.status == "O":
        spot.status = "A"
        reservatn.release_timestamp = datetime.now()
        db.session.commit()
        return render_template("success.html", placeholder="Spot is now released.")


@app.route("/cancel_reservation/<int:reservation_id>", methods=["GET"])
def cancel_reservation(reservation_id):
    reservatn = reservation.query.filter_by(id = reservation_id).first()
    spot = parking_spot.query.get(reservatn.spot_id)

    if spot.status == "R":
        spot.status = "A"
        db.session.delete(reservatn)
        db.session.commit()
        return render_template("success.html", placeholder="Reservation is cancelled.")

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
            return redirect(url_for("Admin_dashboard"))


@app.route("/admin_dashboard" , methods = ["GET","POST"])
def Admin_dashboard():
    if request.method == "GET":
        return render_template("Admin_dashboard.html")
    

@app.route("/admin_dashboard/lot_details", methods=["GET", "POST"])
def lots_show_Details():
  lots = parking_lot.query.all()
  spots = parking_spot.query.all()
  return render_template('lot_details.html', lots=lots, spots=spots)
#--   --#


@app.route("/admin_dashboard/lot_details/edit/<int:lot_id>",methods = ["GET","POST"])
def lot_id(lot_id):
    lot = parking_lot.query.filter_by(id=lot_id).first()
    if request.method == "GET":
        return render_template("edit_lot.html",lot=lot)

    if request.method == "POST":
        del_lot = parking_lot.query.filter_by(id=lot_id).delete()
        del_spots = parking_spot.query.filter_by(lot_id = lot_id).delete()
        db.session.commit()
        prime_location = request.form['prime_location'] 
        address = request.form['address']
        pincode = int(request.form['pincode']) 
        price = float(request.form['price'])
        max_spots = int(request.form["max_spots"]) 
        lot_edit = parking_lot(prime_location = prime_location , price = price , address = address , pincode= pincode , max_number_of_spots = max_spots)
        db.session.add(lot_edit)
        db.session.commit()
        for spot in range(max_spots):  
            spot = parking_spot(lot_id = lot.id) 
            db.session.add(spot)
            db.session.commit() 

        return render_template("success_admin.html",placeholder = "lot details succefully updated")





@app.route("/Add_lots", methods=["GET", "POST"])
def Add_lots():
  if request.method == "GET":
    return render_template("Add_lots.html")
  if request.method == "POST":
    prime_location = request.form['prime_location'] 
    address = request.form['address']
    pincode = int(request.form['pincode']) 
    price = float(request.form['price'])
    max_spots = int(request.form["max_spots"]) 
    lot = parking_lot(prime_location = prime_location , price = price , address = address , pincode= pincode , max_number_of_spots = max_spots)
    db.session.add(lot)
    db.session.commit()
    for spot in range(max_spots):  
        spot = parking_spot(lot_id = lot.id) 
        db.session.add(spot)
        db.session.commit() 

    return render_template("success_admin.html",placeholder = "new lot is added ")

@app.route("/admin_dashboard/lot_details/delete/<int:lot_id>",methods = ["GET","POST"])
def del_lot(lot_id):
    lot = parking_lot.query.filter_by(id=lot_id).first()
    if request.method == "GET":
        return render_template("delete_lot.html",lot =lot )
    if request.method == "POST":
        del_lot = parking_lot.query.filter_by(id=lot_id).delete()
        del_spots = parking_spot.query.filter_by(lot_id = lot_id).delete()
        db.session.commit()
        return redirect ("/admin_dashboard/lot_details")


@app.route("/admin_dashboard/lot_details/spot_list/<int:lot_id>" , methods = ["GET","POST"])  
def spot_list(lot_id):
  lot=parking_lot.query.filter_by(id =lot_id).first()
  spots = parking_spot.query.filter_by(lot_id =lot_id).all()
  return render_template('spot_list.html', lot=lot, spots=spots)
#--
@app.route("/admin_dashboard/lot_details/spot_list/spot_details/<int:spot_id>" , methods = ["GET","POST"]) 
def spot_details(spot_id):
    return "work needed"
    # work it thorught when managing user dashboard 
    # who has aquired the spot , vehicle number , time ,etc
    #  

@app.route("/admin_dashboard/lot_details/spot_list/spot_delete/<int:spot_id>" , methods = ["GET","POST"])  
def spot_delete(spot_id):
    spot = parking_spot.query.filter_by(id = spot_id).first()
    lot = parking_lot.query.filter_by(id = spot.lot_id).first()
    if request.method == "GET":
        return render_template("spot_delete.html",spot = spot ,lot =lot)
    if request.method == "POST":
        dell = parking_spot.query.filter_by(id = spot.id ).delete()
        db.session.commit()
        return render_template("success_admin.html",placeholder = "spot was successfully deleted ")

@app.route("/admin_dashboard/user_details" , methods = ["GET"])
def user_details_in_admin():
    users = user.query.all()
    return render_template("user_details.html",users = users)




if __name__ == "__main__":
    app.run(debug = True)

