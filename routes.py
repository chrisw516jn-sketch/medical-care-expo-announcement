from flask import render_template, request, redirect, url_for, flash, abort
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Exhibition
from datetime import datetime

def register_routes(app):
    @app.route('/')
    def index():
        query = Exhibition.query
        keyword = request.args.get('q', '').strip()
        category = request.args.get('category', '')
        location = request.args.get('location', '')
        sort = request.args.get('sort', 'date-asc')

        if keyword:
            query = query.filter(
                Exhibition.name.ilike(f'%{keyword}%') |
                Exhibition.venue.ilike(f'%{keyword}%') |
                Exhibition.description.ilike(f'%{keyword}%') |
                Exhibition.categories.ilike(f'%{keyword}%')
            )
        if category:
            query = query.filter(Exhibition.categories.ilike(f'%{category}%'))
        if location:
            query = query.filter(Exhibition.location == location)

        if sort == 'date-asc':
            query = query.order_by(Exhibition.start_date.asc().nullslast())
        elif sort == 'date-desc':
            query = query.order_by(Exhibition.start_date.desc().nullslast())
        elif sort == 'name':
            query = query.order_by(Exhibition.name)

        exhibitions = query.all()
        return render_template('index.html', exhibitions=exhibitions, 
                               keyword=keyword, category=category, location=location, sort=sort)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                flash('登入成功', 'success')
                return redirect(url_for('admin' if user.is_admin else 'index'))
            flash('帳號或密碼錯誤', 'danger')
        return render_template('login.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            username = request.form.get('username', '').strip()
            password = request.form.get('password', '')
            if not username or not password:
                flash('請填寫完整資料', 'danger')
            elif User.query.filter_by(username=username).first():
                flash('帳號已存在', 'danger')
            else:
                user = User(username=username, role='user')
                user.set_password(password)
                db.session.add(user)
                db.session.commit()
                flash('註冊成功，請登入', 'success')
                return redirect(url_for('login'))
        return render_template('register.html')

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('已登出', 'info')
        return redirect(url_for('index'))

    @app.route('/admin')
    @login_required
    def admin():
        if not current_user.is_admin:
            abort(403)
        exhibitions = Exhibition.query.order_by(Exhibition.created_at.desc()).all()
        return render_template('admin.html', exhibitions=exhibitions)

    @app.route('/admin/exhibition/new', methods=['GET', 'POST'])
    @login_required
    def new_exhibition():
        if not current_user.is_admin:
            abort(403)
        if request.method == 'POST':
            ex = Exhibition(
                name=request.form.get('name'),
                start_date=_parse_date(request.form.get('start_date')),
                end_date=_parse_date(request.form.get('end_date')),
                venue=request.form.get('venue'),
                location=request.form.get('location'),
                categories=request.form.get('categories'),
                organizer=request.form.get('organizer'),
                description=request.form.get('description'),
                source=request.form.get('source'),
                link=request.form.get('link')
            )
            db.session.add(ex)
            db.session.commit()
            flash('新增成功', 'success')
            return redirect(url_for('admin'))
        return render_template('exhibition_form.html', exhibition=None)

    @app.route('/admin/exhibition/<int:id>/edit', methods=['GET', 'POST'])
    @login_required
    def edit_exhibition(id):
        if not current_user.is_admin:
            abort(403)
        ex = Exhibition.query.get_or_404(id)
        if request.method == 'POST':
            ex.name = request.form.get('name')
            ex.start_date = _parse_date(request.form.get('start_date'))
            ex.end_date = _parse_date(request.form.get('end_date'))
            ex.venue = request.form.get('venue')
            ex.location = request.form.get('location')
            ex.categories = request.form.get('categories')
            ex.organizer = request.form.get('organizer')
            ex.description = request.form.get('description')
            ex.source = request.form.get('source')
            ex.link = request.form.get('link')
            db.session.commit()
            flash('更新成功', 'success')
            return redirect(url_for('admin'))
        return render_template('exhibition_form.html', exhibition=ex)

    @app.route('/admin/exhibition/<int:id>/delete', methods=['POST'])
    @login_required
    def delete_exhibition(id):
        if not current_user.is_admin:
            abort(403)
        ex = Exhibition.query.get_or_404(id)
        db.session.delete(ex)
        db.session.commit()
        flash('已刪除', 'success')
        return redirect(url_for('admin'))

def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except:
        return None
