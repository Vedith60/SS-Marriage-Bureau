from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, TextAreaField, PasswordField
from wtforms.validators import DataRequired, Email, NumberRange, Length, Optional

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])

class ProfileForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=200)])
    caste = StringField('Caste', validators=[DataRequired(), Length(max=100)])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    age = IntegerField('Age', validators=[DataRequired(), NumberRange(min=1, max=150)])
    height_cm = IntegerField('Height (cm)', validators=[DataRequired(), NumberRange(min=1, max=300)])
    gender = SelectField('Gender', choices=[('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')], validators=[DataRequired()])
    profile_type = SelectField('Profile Type', choices=[('BRIDE', 'Bride'), ('GROOM', 'Groom')], validators=[DataRequired()])
    salary_monthly = IntegerField('Monthly Salary', validators=[DataRequired(), NumberRange(min=0)])
    miscellaneous = TextAreaField('Miscellaneous Notes', validators=[Optional()])

class SearchForm(FlaskForm):
    caste = StringField('Caste', validators=[Optional()])
    profile_type = SelectField('Profile Type', choices=[('', 'Any'), ('BRIDE', 'Bride'), ('GROOM', 'Groom')], validators=[Optional()])
    gender = SelectField('Gender', choices=[('', 'Any'), ('MALE', 'Male'), ('FEMALE', 'Female'), ('OTHER', 'Other')], validators=[Optional()])
    min_age = IntegerField('Min Age', validators=[Optional(), NumberRange(min=1, max=150)])
    max_age = IntegerField('Max Age', validators=[Optional(), NumberRange(min=1, max=150)])
    min_height = IntegerField('Min Height (cm)', validators=[Optional(), NumberRange(min=1, max=300)])
    max_height = IntegerField('Max Height (cm)', validators=[Optional(), NumberRange(min=1, max=300)])
    min_salary = IntegerField('Min Salary', validators=[Optional(), NumberRange(min=0)])
    max_salary = IntegerField('Max Salary', validators=[Optional(), NumberRange(min=0)])

