from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_session import Session
import requests
from functools import wraps
import os
from datetime import timedelta
import logging

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=5)
Session(app)

# API Base URL
API_BASE_URL = "http://127.0.0.1:18080"
logger.info(f"API Base URL: {API_BASE_URL}")


def login_required(f):
    """Декоратор для перевірки аутентифікації"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Будь ласка, увійдіть в систему', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Головна сторінка"""
    if 'user_id' in session:
        return redirect(url_for('feed'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Сторінка входу"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/login",
                json={"username": username, "password": password},
                timeout=5
            )
            data = response.json()
            
            if data.get('status') == 'success':
                session['user_id'] = data.get('user_id')
                session['username'] = username
                session.permanent = True
                flash('Успішний вхід!', 'success')
                return redirect(url_for('feed'))
            else:
                flash(data.get('message', 'Помилка входу'), 'error')
        except requests.exceptions.ConnectionError:
            flash('Неможливо підключитися до сервера', 'error')
        except Exception as e:
            flash(f'Помилка: {str(e)}', 'error')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Сторінка реєстрації"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Паролі не збігаються', 'error')
            return render_template('register.html')
        
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/register",
                json={"username": username, "password": password},
                timeout=5
            )
            data = response.json()
            
            if data.get('status') == 'success':
                flash('Реєстрація успішна! Тепер ви можете увійти', 'success')
                return redirect(url_for('login'))
            else:
                flash(data.get('message', 'Помилка реєстрації'), 'error')
        except requests.exceptions.ConnectionError:
            flash('Неможливо підключитися до сервера', 'error')
        except Exception as e:
            flash(f'Помилка: {str(e)}', 'error')
    
    return render_template('register.html')


@app.route('/feed')
@login_required
def feed():
    """Стрічка постів"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/posts", timeout=5)
        logger.info(f"API Response Status: {response.status_code}")
        
        if response.status_code == 200:
            posts = response.json()
            if isinstance(posts, dict) and 'posts' in posts:
                posts = posts['posts']
            elif not isinstance(posts, list):
                posts = []
        else:
            posts = []
        
        logger.info(f"Posts loaded: {len(posts)}")
        
        # Отримуємо лайки для кожного поста
        for post in posts:
            # API повертає 'id' а не 'post_id'
            post_id = post.get('id') or post.get('post_id')
            
            # Переконфігуруємо ключ для шаблону
            post['post_id'] = post_id
            
            # Обробимо image_path - перетворимо в URL
            if post.get('image_path'):
                post['image_url'] = f"{API_BASE_URL}/uploads/{post['image_path']}"
            else:
                post['image_url'] = None
            
            if post_id:
                try:
                    likes_response = requests.get(f"{API_BASE_URL}/api/posts/{post_id}/likes", timeout=5)
                    if likes_response.status_code == 200:
                        likes_data = likes_response.json()
                        post['likes_count'] = likes_data.get('likes_count', 0)
                        post['user_liked'] = session['user_id'] in likes_data.get('user_ids', [])
                    else:
                        post['likes_count'] = 0
                        post['user_liked'] = False
                except Exception as e:
                    logger.warning(f"Error getting likes for post {post_id}: {e}")
                    post['likes_count'] = 0
                    post['user_liked'] = False
            else:
                post['likes_count'] = 0
                post['user_liked'] = False
        
        logger.info(f"Rendering feed with {len(posts)} posts")
        return render_template('feed.html', posts=posts, current_user_id=session['user_id'])
    except Exception as e:
        logger.error(f"Error in /feed: {str(e)}", exc_info=True)
        flash(f'Помилка завантаження постів: {str(e)}', 'error')
        return render_template('feed.html', posts=[], current_user_id=session['user_id'])


@app.route('/create_post', methods=['GET', 'POST'])
@login_required
def create_post():
    """Створення нового поста"""
    if request.method == 'POST':
        content_text = request.form.get('content_text')
        image = request.files.get('image')
        
        try:
            if image and image.filename:
                files = {'image': (image.filename, image.stream, image.content_type)}
                params = {
                    'user_id': session['user_id'],
                    'content_text': content_text
                }
                response = requests.post(
                    f"{API_BASE_URL}/api/posts",
                    files=files,
                    params=params,
                    timeout=10
                )
            else:
                data = {
                    'user_id': session['user_id'],
                    'content_text': content_text
                }
                response = requests.post(
                    f"{API_BASE_URL}/api/posts",
                    json=data,
                    timeout=5
                )
            
            result = response.json()
            if result.get('status') == 'success':
                flash('Пост створено успішно!', 'success')
                return redirect(url_for('feed'))
            else:
                flash(result.get('message', 'Помилка створення поста'), 'error')
        except Exception as e:
            flash(f'Помилка: {str(e)}', 'error')
    
    return render_template('create_post.html')


@app.route('/post/<int:post_id>/like', methods=['POST'])
@login_required
def like_post(post_id):
    """Лайк/дізлайк поста"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/posts/{post_id}/like",
            json={"user_id": session['user_id']},
            timeout=5
        )
        data = response.json()
        return jsonify(data)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/post/<int:post_id>/delete', methods=['DELETE', 'POST'])
@login_required
def delete_post(post_id):
    """Видалення поста"""
    try:
        # Спершу перевіримо, що пост належить користувачу
        response = requests.get(f"{API_BASE_URL}/api/posts", timeout=5)
        posts = response.json()
        if isinstance(posts, dict) and 'posts' in posts:
            posts = posts['posts']
        
        post = None
        for p in posts:
            if (p.get('id') == post_id or p.get('post_id') == post_id):
                post = p
                break
        
        if not post:
            return jsonify({"status": "error", "message": "Пост не знайдено"}), 404
        
        if post.get('user_id') != session['user_id']:
            return jsonify({"status": "error", "message": "Ви не можете видалити чужий пост"}), 403
        
        # Видаляємо пост через API
        response = requests.delete(
            f"{API_BASE_URL}/api/posts/{post_id}",
            timeout=5
        )
        
        if response.status_code == 200:
            return jsonify({"status": "success", "message": "Пост видалено"})
        else:
            return jsonify({"status": "error", "message": "Помилка видалення"}), 500
    except Exception as e:
        logger.error(f"Error in /post/delete: {str(e)}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/post/<int:post_id>/comments', methods=['GET', 'POST'])
@login_required
def post_comments(post_id):
    """Отримання та додавання коментарів"""
    if request.method == 'POST':
        comment_text = request.form.get('comment_text')
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/posts/{post_id}/comments",
                json={
                    "user_id": session['user_id'],
                    "comment_text": comment_text
                },
                timeout=5
            )
            data = response.json()
            if data.get('status') == 'success':
                flash('Коментар додано', 'success')
            else:
                flash(data.get('message', 'Помилка додавання коментаря'), 'error')
        except Exception as e:
            flash(f'Помилка: {str(e)}', 'error')
        
        return redirect(url_for('post_comments', post_id=post_id))
    
    # GET - отримання коментарів
    try:
        response = requests.get(f"{API_BASE_URL}/api/posts/{post_id}/comments", timeout=5)
        comments = response.json() if response.status_code == 200 else []
        return render_template('comments.html', post_id=post_id, comments=comments)
    except Exception as e:
        flash(f'Помилка: {str(e)}', 'error')
        return render_template('comments.html', post_id=post_id, comments=[])


@app.route('/messages')
@login_required
def messages():
    """Сторінка повідомлень"""
    try:
        # Отримуємо список користувачів
        response = requests.get(f"{API_BASE_URL}/api/users", timeout=5)
        users = response.json() if response.status_code == 200 else []
        
        # Переконфігуруємо користувачів - API повертає 'id' а не 'user_id'
        for user in users:
            if 'id' in user and 'user_id' not in user:
                user['user_id'] = user['id']
        
        # Фільтруємо поточного користувача
        users = [u for u in users if u.get('user_id') or u.get('id') != session['user_id']]
        return render_template('messages.html', users=users)
    except Exception as e:
        logger.error(f"Error in /messages: {str(e)}", exc_info=True)
        flash(f'Помилка: {str(e)}', 'error')
        return render_template('messages.html', users=[])


@app.route('/messages/<int:other_user_id>')
@login_required
def chat(other_user_id):
    """Чат з конкретним користувачем"""
    try:
        # Отримуємо інформацію про користувача
        users_response = requests.get(f"{API_BASE_URL}/api/users", timeout=5)
        users = users_response.json() if users_response.status_code == 200 else []
        
        # API повертає 'id' а не 'user_id'
        other_user = None
        for u in users:
            user_id = u.get('user_id') or u.get('id')
            if user_id == other_user_id:
                if 'user_id' not in u:
                    u['user_id'] = u.get('id')
                other_user = u
                break
        
        if not other_user:
            flash('Користувача не знайдено', 'error')
            return redirect(url_for('messages'))
        
        # Отримуємо повідомлення
        # Endpoint: GET /api/messages/<user1_id>/<user2_id>
        response = requests.get(
            f"{API_BASE_URL}/api/messages/{session['user_id']}/{other_user_id}",
            timeout=5
        )
        chat_messages = response.json() if response.status_code == 200 else []
        
        logger.info(f"Chat loaded: {len(chat_messages)} messages")
        
        return render_template('chat.html', 
                             other_user=other_user, 
                             messages=chat_messages,
                             current_user_id=session['user_id'])
    except Exception as e:
        logger.error(f"Error in /chat: {str(e)}", exc_info=True)
        flash(f'Помилка: {str(e)}', 'error')
        return redirect(url_for('messages'))


@app.route('/messages/send', methods=['POST'])
@login_required
def send_message():
    """Надіслати повідомлення"""
    data = request.get_json()
    receiver_id = data.get('receiver_id')
    message_text = data.get('message_text')
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/messages",
            json={
                "sender_id": session['user_id'],
                "receiver_id": receiver_id,
                "message_text": message_text
            },
            timeout=5
        )
        return jsonify(response.json())
    except Exception as e:
        logger.error(f"Error in /messages/send: {str(e)}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/api/messages/chat/<int:user1_id>/<int:user2_id>')
@login_required
def get_messages_api(user1_id, user2_id):
    """Отримати повідомлення між двома користувачами (AJAX endpoint)"""
    try:
        # Перевіримо, що користувач запитує свої повідомлення
        if user1_id != session['user_id']:
            logger.warning(f"Unauthorized message access attempt by user {session['user_id']}")
            return jsonify([]), 403
        
        response = requests.get(
            f"{API_BASE_URL}/api/messages/{user1_id}/{user2_id}",
            timeout=5
        )
        
        if response.status_code == 200:
            messages = response.json()
            return jsonify(messages)
        else:
            logger.warning(f"API returned {response.status_code} for messages")
            return jsonify([])
    except Exception as e:
        logger.error(f"Error in /api/messages/chat: {str(e)}", exc_info=True)
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route('/profile')
@login_required
def profile():
    """Профіль користувача"""
    try:
        # Отримуємо пости користувача
        response = requests.get(f"{API_BASE_URL}/api/posts", timeout=5)
        all_posts = response.json() if response.status_code == 200 else []
        
        # Фільтруємо пости поточного користувача
        user_posts = [p for p in all_posts if p.get('user_id') == session['user_id']]
        
        # Переконфігуруємо ключи та image_path для шаблону
        for post in user_posts:
            post['post_id'] = post.get('id') or post.get('post_id')
            if post.get('image_path'):
                post['image_url'] = f"{API_BASE_URL}/uploads/{post['image_path']}"
            else:
                post['image_url'] = None
        
        logger.info(f"Profile: found {len(user_posts)} posts for user {session['user_id']}")
        return render_template('profile.html', posts=user_posts)
    except Exception as e:
        logger.error(f"Error in /profile: {str(e)}", exc_info=True)
        flash(f'Помилка: {str(e)}', 'error')
        return render_template('profile.html', posts=[])


@app.route('/logout')
def logout():
    """Вихід з системи"""
    session.clear()
    flash('Ви вийшли з системи', 'info')
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
