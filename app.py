import os
import uuid
from flask import Flask, render_template, session, request, send_from_directory, redirect, url_for
from flask_restful import Api, Resource
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///PLACEHOLDER.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["UPLOAD_EXTENSIONS"] = [".jpg", ".png", ".webp"]
app.config["UPLOAD_PATH"] = "static/images"
os.makedirs(app.config["UPLOAD_PATH"], exist_ok=True)
db = SQLAlchemy(app)

api = Api(app)


class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(255), nullable=False)
    last_name = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), unique=True, nullable=False)
    department = db.Column(db.String(255), nullable=False)


class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), unique=True, nullable=False)
    alt_text = db.Column(db.String(255))


class Images(Resource):

    def post(self):
        image_name = request.form.get("image_name")
        image = request.files.get("image")
        image_alt_text = request.form.get("image_alt_text")

        if secure_filename(image.filename) in [
                img.file_path for img in Image.query.all()
        ]:
            unique_str = str(uuid.uuid4())[:8]
            image.filename = f"{unique_str}_{image.filename}"

        filename = secure_filename(image.filename)
        if filename:
            file_ext = os.path.splitext(filename)[1]
            if file_ext not in app.config["UPLOAD_EXTENSIONS"]:
                return {"error": "File type not supported"}, 400

            image.save(os.path.join(app.config["UPLOAD_PATH"], filename))

            img = Image(name=image_name,
                        file_path=f'{app.config["UPLOAD_PATH"]}/{filename}',
                        alt_text=image_alt_text)

            db.session.add(img)
            db.session.commit()
            return redirect(url_for('images'))


api.add_resource(Images, "/images/add")


@app.route('/images')
def image():
    all = Image.query.all()
    html = ""

    for image in all:
        html += f"<img src='{image.file_path}' />"

    return html


@app.route('/images/add', methods=['GET', 'POST'])
def add_image():
    return render_template('image_input.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
