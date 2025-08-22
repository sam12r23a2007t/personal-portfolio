from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)

app.secret_key = "dsafsdafoiusfuweoiffojweufowepidfp;e"
#db working
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
 
class Post(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), primary_key=False)
    desc = db.Column(db.String(500), primary_key=False)
    date_created = db.Column(
        db.DateTime, 
        default=lambda: datetime.utcnow().replace(microsecond=0)
    )

    def __repr__(self) -> str:
        return f"{self.sno} - {self.title}"
    

class Contact(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), primary_key=False)
    email = db.Column(db.String(100), primary_key=False)
    message = db.Column(db.String(1000), primary_key=False)
    date_created = db.Column(
        db.DateTime, 
        default=lambda: datetime.utcnow().replace(microsecond=0)
    )

    def __repr__(self) -> str:
        return f"{self.sno} - {self.email}"
    

class Comment(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), primary_key=False)
    message = db.Column(db.String(500), primary_key=False)
    date_created = db.Column(
        db.DateTime, 
        default=lambda: datetime.utcnow().replace(microsecond=0)
    )
    pid = db.Column(db.Integer, primary_key=False)

    def __repr__(self) -> str:
        return f"{self.sno} - {self.name}"

@app.route("/admin")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("admin_login"))
    posts = Post.query.all()
    contacts = Contact.query.all()
    return render_template("admin/dashboard.html", posts=posts, contacts=contacts)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "this_is my p@s$":  # simple hardcoded login
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid login!", "error")
    return render_template("admin/login.html")

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))

@app.route("/admin/add", methods=["GET", "POST"])
def add_post():
    if "admin" not in session:
        return redirect(url_for("admin_login"))
    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]
        new_post = Post(title=title, desc=content)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/add_post.html")


# --- EDIT POST ---
@app.route("/admin/edit/<int:pid>", methods=["GET", "POST"])
def edit_post(pid):
    if "admin" not in session:
        return redirect(url_for("admin_login"))
    post = Post.query.get_or_404(pid)
    if request.method == "POST":
        post.title = request.form["title"]
        post.desc = request.form["content"]
        db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return render_template("admin/edit_post.html", post=post)


# --- DELETE POST ---
@app.route("/admin/delete/<int:pid>")
def delete_post(pid):
    if "admin" not in session:
        return redirect(url_for("admin_login"))
    post = Post.query.get_or_404(pid)
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/")
def home():
    allPosts = Post.query.all()
    return render_template('index.html', allPosts=allPosts)

@app.route("/post/<int:sno>")
def post(sno):
    post = Post.query.filter_by(sno=sno).first()
    allComment = Comment.query.filter_by(pid=sno).all()
    return render_template('post.html', post=post, allComment=allComment)

@app.route("/archive")
def archive():
    allPosts = Post.query.all()
    
    return render_template("archive.html", allPosts=allPosts, )

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact", methods=['GET', 'POST'])
def contact():
    if request.method=="POST":
        name = request.form['name']
        email = request.form['email']
        message = request.form['message']
        contact = Contact(name=name, email=email, message=message)
        db.session.add(contact)
        db.session.commit()
    return render_template("contact.html")

@app.route("/test")
def test():
    post = Post(title='first post', desc = "lorenmfsd fhiufiefsu fhskufheiu")
    db.session.add(post)
    db.session.commit()
    return render_template('about.html')

@app.route("/comment/<int:sno>", methods=['GET', 'POST'])
def comment(sno):
    if request.method == "POST":
        comment = Comment(name=request.form['name'], message = request.form['comment'], pid=sno)
        db.session.add(comment)
        db.session.commit()

    return redirect(f"/post/{sno}")



if __name__ == "__main__":
    with app.app_context():
        db.create_all
    app.run(debug=True)