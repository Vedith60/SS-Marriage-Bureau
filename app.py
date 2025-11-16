from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, Admin, Profile
from forms import LoginForm, ProfileForm, SearchForm
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

# Database initialization and seeding
def init_db():
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        admin = Admin.query.filter_by(email='ssmarriagebureau@gmail.com').first()
        if not admin:
            admin = Admin(email='ssmarriagebureau@gmail.com')
            admin.set_password('ss@123')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created: ssmarriagebureau@gmail.com / ss@123")
with app.app_context():
    init_db()
# Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(email=form.email.data).first()
        if admin and admin.check_password(form.password.data):
            login_user(admin, remember=True)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    # Get statistics
    total_profiles = Profile.query.filter_by(is_active=True).count()
    bride_count = Profile.query.filter_by(profile_type='BRIDE', is_active=True).count()
    groom_count = Profile.query.filter_by(profile_type='GROOM', is_active=True).count()
    
    # Search form
    form = SearchForm()
    profiles = Profile.query.filter_by(is_active=True).all()
    
    # Handle search/filter
    if form.validate_on_submit() or request.method == 'POST':
        query = Profile.query.filter_by(is_active=True)
        
        if form.caste.data:
            query = query.filter(Profile.caste.ilike(f'%{form.caste.data}%'))
        if form.profile_type.data:
            query = query.filter_by(profile_type=form.profile_type.data)
        if form.gender.data:
            query = query.filter_by(gender=form.gender.data)
        if form.min_age.data:
            query = query.filter(Profile.age >= form.min_age.data)
        if form.max_age.data:
            query = query.filter(Profile.age <= form.max_age.data)
        if form.min_height.data:
            query = query.filter(Profile.height_cm >= form.min_height.data)
        if form.max_height.data:
            query = query.filter(Profile.height_cm <= form.max_height.data)
        if form.min_salary.data:
            query = query.filter(Profile.salary_monthly >= form.min_salary.data)
        if form.max_salary.data:
            query = query.filter(Profile.salary_monthly <= form.max_salary.data)
        
        profiles = query.all()
    
    return render_template('dashboard.html', form=form, profiles=profiles, 
                         total_profiles=total_profiles, bride_count=bride_count, 
                         groom_count=groom_count)

@app.route('/profiles')
@login_required
def profiles_list():
    profiles = Profile.query.order_by(Profile.created_at.desc()).all()
    return render_template('profiles_list.html', profiles=profiles)

@app.route('/profiles/new', methods=['GET', 'POST'])
@login_required
def profile_new():
    form = ProfileForm()
    if form.validate_on_submit():
        profile = Profile(
            full_name=form.full_name.data,
            caste=form.caste.data,
            phone_number=form.phone_number.data,
            age=form.age.data,
            height_cm=form.height_cm.data,
            gender=form.gender.data,
            profile_type=form.profile_type.data,
            salary_monthly=form.salary_monthly.data,
            miscellaneous=form.miscellaneous.data or ''
        )
        db.session.add(profile)
        db.session.commit()
        flash('Profile created successfully!', 'success')
        return redirect(url_for('profiles_list'))
    
    return render_template('profile_form.html', form=form, title='Add New Profile')

@app.route('/profiles/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def profile_edit(id):
    profile = Profile.query.get_or_404(id)
    form = ProfileForm(obj=profile)
    
    if form.validate_on_submit():
        profile.full_name = form.full_name.data
        profile.caste = form.caste.data
        profile.phone_number = form.phone_number.data
        profile.age = form.age.data
        profile.height_cm = form.height_cm.data
        profile.gender = form.gender.data
        profile.profile_type = form.profile_type.data
        profile.salary_monthly = form.salary_monthly.data
        profile.miscellaneous = form.miscellaneous.data or ''
        profile.updated_at = datetime.utcnow()
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profiles_list'))
    
    return render_template('profile_form.html', form=form, profile=profile, title='Edit Profile')

@app.route('/profiles/<int:id>/toggle', methods=['POST'])
@login_required
def profile_toggle(id):
    profile = Profile.query.get_or_404(id)
    profile.is_active = not profile.is_active
    profile.updated_at = datetime.utcnow()
    db.session.commit()
    
    status = 'activated' if profile.is_active else 'deactivated'
    flash(f'Profile {status} successfully!', 'success')
    return redirect(request.referrer or url_for('profiles_list'))

@app.route('/profiles/<int:id>/delete', methods=['POST'])
@login_required
def profile_delete(id):
    profile = Profile.query.get_or_404(id)
    profile_name = profile.full_name
    db.session.delete(profile)
    db.session.commit()
    flash(f'Profile "{profile_name}" deleted successfully!', 'success')
    return redirect(request.referrer or url_for('profiles_list'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)


