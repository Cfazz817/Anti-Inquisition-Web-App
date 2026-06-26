from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from os import path
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

class ForumPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    handle = db.Column(db.String(200), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return '<ForumPost %r>' % self.id

class BriefBiography(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    # Using JSON columns to handle the arrays from your original dataclass
    education = db.Column(db.JSON, default=list)
    religion = db.Column(db.JSON, default=list)
    occupations = db.Column(db.JSON, default=list)
    alive = db.Column(db.Boolean, default=False)
    date_of_birth = db.Column(db.String(50))
    locale_of_origin = db.Column(db.String(100))
    locales_of_operation = db.Column(db.JSON, default=list)
    known_for = db.Column(db.JSON, default=list)
    jesidue_class_attributes = db.Column(db.JSON, default=list)
    orders_knighthoods = db.Column(db.JSON, default=list)


@app.route("/", methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        post_title = request.form['Title']
        post_author = request.form['Author']
        post_content = request.form['Message']
        new_post = ForumPost(title=post_title, handle=post_author, content=post_content)
        try:
            db.session.add(new_post)
            db.session.commit()
            return redirect('/')  # Send them back to the home page after posting
        except Exception as e:
            return f'There was an issue adding your post: {e}'
    else:
        posts = ForumPost.query.order_by(ForumPost.date_created.desc()).all()
        return render_template("index.html", posts=posts)


@app.route("/briefbio", methods=["GET", "POST"])
def briefbio():
    if request.method == 'POST':
        form_name = request.form.get('name')
        form_dob = request.form.get('date_of_birth')
        form_origin = request.form.get('locale_of_origin')
        form_alive = request.form.get('alive')
        edu_raw = request.form.get("education", "")
        edu_list = [item.strip() for item in edu_raw.split(",") if item.strip()]

        relig_raw = request.form.get("religion", "")
        relig_list = [item.strip() for item in relig_raw.split(",") if item.strip()]

        occ_raw = request.form.get("occupations", "")
        occ_list = [item.strip() for item in occ_raw.split(",") if item.strip()]

        known_raw= request.form.get("known_for", "")
        known_list = [item.strip() for item in known_raw.split(",") if item.strip()]

        orders_raw = request.form.get("orders_knighthoods", "")
        orders_list = [item.strip() for item in orders_raw.split(",") if item.strip()]

        locales_raw = request.form.get("locales_of_operation", "")
        locales_list = [item.strip() for item in locales_raw.split(",") if item.strip()]

        jesidue_raw = request.form.get("jesidue_class_attributes", "")
        jesidue_list = [item.strip() for item in jesidue_raw.split(",") if item.strip()]

        new_bio = BriefBiography(
            name=form_name,
            date_of_birth=form_dob,
            locale_of_origin=form_origin,
            alive=form_alive,
            education=edu_list,
            religion=relig_list,
            occupations=occ_list,
            known_for=known_list,
            orders_knighthoods=orders_list,
            locales_of_operation=locales_list,
            jesidue_class_attributes=jesidue_list

        )
        try:
            db.session.add(new_bio)
            db.session.commit()
            return redirect('/briefbio')
        except Exception as e:
            return f'There was an issue adding your post: {e}'

    # Fetch all bios from the database to send to your template
    bios = BriefBiography.query.order_by(BriefBiography.name.asc()).all()
    return render_template("BriefBio.html", bios=bios)


# Run this route ONCE in your browser to import your JSON data
@app.route("/seed_bios")
def seed_bios():
    filepath = path.join(app.root_path, 'data', 'biographies.json')
    try:
        with open(filepath, 'r') as f:
            data = json.load(f)

        for item in data:
            # Unpack the dictionary directly into the SQLAlchemy model
            new_bio = BriefBiography(**item)
            db.session.add(new_bio)

        db.session.commit()
        return "Database successfully seeded from JSON!"
    except Exception as e:
        return f"Error seeding database: {e}"
if __name__ == "__main__":
    app.run(debug=True)

