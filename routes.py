from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Exhibition
from scraper import scrape_all
from datetime import datetime

bp = Blueprint('main', __name__)

def init_routes(app):
    app.register_blueprint(bp)

@bp.route('/')
def index():
    category = request.args.get('category', '')
    location = request.args.get('location', '')
    sort = request.args.get('sort', 'date')
    keyword = request.args.get('q', '')

    query = Exhibition.query
    if category:
        query = query.filter_by(category=category)
    if location:
        query = query.filter(Exhibition.location.contains(location))
    if keyword:
        query = query.filter(Exhibition.title.contains(keyword))

    if sort == 'name':
        query = query.order_by(Exhibition.title)
    else:
        query = query.order_by(Exhibition.start_date.desc())

    exhibitions = query.all()
    return render_template('index.html', exhibitions=exhibitions)

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.check_password(request.form['password']):
            login_user(user)
            return redirect(url_for('main.admin'))
        flash('帳號或密碼錯誤')
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@bp.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        return redirect(url_for('main.index'))
    exhibitions = Exhibition.query.order_by(Exhibition.start_date.desc()).all()
    return render_template('admin.html', exhibitions=exhibitions)

@bp.route('/admin/scrape', methods=['POST'])
@login_required
def manual_scrape():
    if not current_user.is_admin:
        return redirect(url_for('main.index'))
    try:
        new_data = scrape_all()
        added = 0
        for data in new_data:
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
        flash(f'爬取完成，新增 {added} 筆展覽')
    except Exception as e:
        db.session.rollback()
        flash(f'爬取失敗：{e}')
    return redirect(url_for('main.admin'))

# Add other CRUD routes as needed (edit, delete, create form)
