from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField,SelectField,IntegerField
from wtforms.validators import DataRequired, Optional, NumberRange

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    role = SelectField('Role', choices=[
        ('student', 'Student'),
        ('doctor', 'Doctor'),
        ('manager', 'Manager')
    ])
    submit = SubmitField('Sign In')

class AppointmentForm(FlaskForm):
    doctor = SelectField('Select Doctor', coerce=int, validators=[DataRequired()])
    date = SelectField('Select Date', choices=[
        ('Monday', 'Monday'), ('Tuesday', 'Tuesday'), ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'), ('Friday', 'Friday')
    ], validators=[DataRequired()])
    time = SelectField('Select Time', choices=[
        ('9:00 AM', '9:00 AM'), ('10:00 AM', '10:00 AM'),
        ('11:00 AM', '11:00 AM'), ('12:00 PM', '12:00 PM'),
        ('1:00 PM', '1:00 PM'), ('2:00 PM', '2:00 PM'),
        ('3:00 PM', '3:00 PM'), ('4:00 PM', '4:00 PM')
    ], validators=[DataRequired()])
    submit = SubmitField('Submit')

class EditInformationForm(FlaskForm):
    nickname = StringField('Nickname', validators=[Optional()])
    age = IntegerField('Age', validators=[Optional(), NumberRange(min=0, max=120)])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
                         validators=[Optional()])
    school = StringField('School', validators=[Optional()])
    major = StringField('Major', validators=[Optional()])
    grade = StringField('Grade', validators=[Optional()])
    submit = SubmitField('Update')