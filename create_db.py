from app import create_app
from app.extensions import db

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        if db.engine.url.get_backend_name() != 'sqlite' or db.engine.url.database == ':memory:':
            raise SystemExit('Only a local SQLite file can be reset.')
        print('Database:', db.engine.url.database)
        if input('Type RESET to delete all local data: ') == 'RESET':
            db.drop_all()
            db.create_all()
            print('Database tables created successfully!')
