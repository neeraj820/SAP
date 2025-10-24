import os
import secrets
from PIL import Image
from flask import Blueprint, render_template, url_for, flash, redirect, request, abort, current_app
from flask_login import current_user, login_required
from flaskblog import db
from flaskblog.models import Post
from flaskblog.posts.forms import PostForm

posts = Blueprint('posts', __name__)


def save_media(file, media_type):
    if not file:
        return None
        
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(file.filename)
    media_fn = random_hex + f_ext
    media_path = os.path.join(current_app.root_path, f'static/{media_type}s', media_fn)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(media_path), exist_ok=True)
    
    if media_type == 'photo':
        # Resize image
        output_size = (800, 800)
        i = Image.open(file)
        i.thumbnail(output_size)
        i.save(media_path)
    else:
        file.save(media_path)
    
    return media_fn


@posts.route("/post/new", methods=['GET', 'POST'])
@login_required
def new_post():
    form = PostForm()
    if form.validate_on_submit():
        try:
            photo_file = save_media(form.photo.data, 'photo') if form.photo.data else None
            video_file = save_media(form.video.data, 'video') if form.video.data else None
            
            post = Post(
                title=form.title.data,
                content=form.content.data,
                photo=photo_file,
                video=video_file,
                author=current_user
            )
            db.session.add(post)
            db.session.commit()
            flash('Your post has been created!', 'success')
            return redirect(url_for('main.home'))
        except Exception as e:
            flash(f'Error creating post: {str(e)}', 'danger')
            return redirect(url_for('posts.new_post'))
            
    return render_template('create_post.html', 
                         title='New Post',
                         form=form, 
                         legend='New Post')


@posts.route("/post/<int:post_id>")
def post(post_id):
    post = Post.query.get_or_404(post_id)
    return render_template('post.html', title=post.title, post=post)


@posts.route("/post/<int:post_id>/update", methods=['GET', 'POST'])
@login_required
def update_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    form = PostForm()
    if form.validate_on_submit():
        post.title = form.title.data
        post.content = form.content.data
        db.session.commit()
        flash('Your post has been updated!', 'success')
        return redirect(url_for('posts.post', post_id=post.id))
    elif request.method == 'GET':
        form.title.data = post.title
        form.content.data = post.content
    return render_template('create_post.html', title='Update Post',
                           form=form, legend='Update Post')


@posts.route("/post/<int:post_id>/delete", methods=['POST'])
@login_required
def delete_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.author != current_user:
        abort(403)
    db.session.delete(post)
    db.session.commit()
    flash('Your post has been deleted!', 'success')
    return redirect(url_for('main.home'))


from flask import render_template, request, Blueprint
from flaskblog.models import Post

main = Blueprint('main', __name__)

@main.route("/")
@main.route("/home")
def home():
    page = request.args.get('page', 1, type=int)
    posts = Post.query.order_by(Post.date_posted.desc()).paginate(page=page, per_page=5)
    return render_template('home.html', posts=posts)

