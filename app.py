# This is a simple REST API for managing manga data
from flask import Flask
from flask_restful import Api, Resource, reqparse
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///manga.db'
db = SQLAlchemy(app)
api = Api(app)

class Manga(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    genre = db.Column(db.String(50), nullable=False)
    volumes = db.Column(db.Integer, nullable=False)

with app.app_context():
    db.create_all()

manga_parser = reqparse.RequestParser()
manga_parser.add_argument('title', type=str, required=True, help='Title is required')
manga_parser.add_argument('author', type=str, required=True, help='Author is required')
manga_parser.add_argument('genre', type=str, required=True, help='Genre is required')
manga_parser.add_argument('volumes', type=int, required=True, help='Number of volumes is required')

class MangaResource(Resource):
    def get(self):
        """GET all manga"""
        mangas = Manga.query.all()
        return [
            {'id': m.id, 'title': m.title, 'author': m.author, 'genre': m.genre, 'volumes': m.volumes}
            for m in mangas
        ], 200

    def post(self):
        """POST a new manga"""
        args = manga_parser.parse_args()
        new_manga = Manga(
            title=args['title'],
            author=args['author'],
            genre=args['genre'],
            volumes=args['volumes']
        )
        db.session.add(new_manga)
        db.session.commit()
        return {'message': 'Manga added successfully!'}, 201

    def put(self):
        """UPDATE an existing manga by id"""
        update_parser = reqparse.RequestParser()
        update_parser.add_argument('id', type=int, required=True, help='Manga ID is required')
        update_parser.add_argument('title', type=str)
        update_parser.add_argument('author', type=str)
        update_parser.add_argument('genre', type=str)
        update_parser.add_argument('volumes', type=int)
        args = update_parser.parse_args()

        manga = Manga.query.get(args['id'])
        if not manga:
            return {'message': 'Manga not found'}, 404

        if args['title']:
            manga.title = args['title']
        if args['author']:
            manga.author = args['author']
        if args['genre']:
            manga.genre = args['genre']
        if args['volumes']:
            manga.volumes = args['volumes']

        db.session.commit()
        return {'message': 'Manga updated successfully'}, 200

    def delete(self):
        """DELETE a manga by id"""
        delete_parser = reqparse.RequestParser()
        delete_parser.add_argument('id', type=int, required=True, help='Manga ID is required')
        args = delete_parser.parse_args()

        manga = Manga.query.get(args['id'])
        if not manga:
            return {'message': 'Manga not found'}, 404

        db.session.delete(manga)
        db.session.commit()
        return {'message': 'Manga deleted successfully'}, 200

api.add_resource(MangaResource, '/manga')

if __name__ == '__main__':
    app.run(debug=True)
