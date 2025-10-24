from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class PostForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    content = TextAreaField('Content', validators=[DataRequired()])
    photo = FileField('Upload Photo', validators=[FileAllowed(['jpg', 'png', 'jpeg'])])
    video = FileField('Upload Video', validators=[FileAllowed(['mp4', 'webm', 'ogg'])])
    submit = SubmitField('Post')
