from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from apscheduler.schedulers.background import BackgroundScheduler
import atexit
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exhibitions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'main.login'

from models import User, Exhibition

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def scheduled_scrape():
    try:
        from scraper import scrape_all
        with app.app_context():
            new_exhibitions = scrape_all()
            added = 0
            for data in new_exhibitions:
                if not Exhibition.query.filter_by(title=data['title']).first():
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
                    added += 1
            db.session.commit()
            print(f"Scrape done, added {added}")
    except Exception as e:
        print(f"Scrape failed: {e}")

# Start scheduler only once
if not app.debug or os.environ.get('WERKZEUG_RUN_MAIN') == 'true':
    scheduler = BackgroundScheduler()
    scheduler.add_job(scheduled_scrape, 'interval', hours=24)
    scheduler.start()
    atexit.register(lambda: scheduler.shutdown())

with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', is_admin=True)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

from routes import bp
app.register_blueprint(bp)

if __name__ == '__main__':
    app.run()
