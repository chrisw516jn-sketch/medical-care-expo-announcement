from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from apscheduler.schedulers.background import BackgroundScheduler
import atexit
from scraper import scrape_all
from models import db, User, Exhibition
from routes import init_routes

app = Flask(__name__)
app.config['SECRET_KEY'] = 'change-this-to-a-random-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exhibitions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def scheduled_scrape():
    with app.app_context():
        try:
            new_exhibitions = scrape_all()
            for data in new_exhibitions:
                existing = Exhibition.query.filter_by(title=data['title']).first()
                if not existing:
                    ex = Exhibition(
                        title=data['title'],
                        start_date=data['start_date'],
                        end_date=data['end_date'],
                        location=data['location'],
                        category=data['category'],
                        source=data['source'],
                        url=data.get('url', '')
                    )
                    db.session.add(ex)
            db.session.commit()
            print(f"Scheduled scrape added {len(new_exhibitions)} exhibitions")
        except Exception as e:
            print(f"Scrape error: {e}")
            db.session.rollback()

scheduler = BackgroundScheduler()
scheduler.add_job(func=scheduled_scrape, trigger="interval", hours=24)
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

with app.app_context():
    db.create_all()
    # Seed admin
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

init_routes(app)

if __name__ == '__main__':
    app.run(debug=True)
