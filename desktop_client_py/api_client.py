import requests
from typing import Optional, Dict, List
import json
import sys

class ApiClient:
    def __init__(self, base_url: str = "http://127.0.0.1:18080"):
        self.base_url = base_url
        self.session = requests.Session()

    def _parse_response(self, response) -> Dict:
        """Безпечне парсування JSON відповіді"""
        try:
            # Спробуємо спочатку парсити JSON
            response_data = response.json()
            
            # Перевіряємо статус код відповіді
            if response.status_code >= 400:
                # Якщо є JSON, використовуємо його, інакше створюємо помилку
                if isinstance(response_data, dict):
                    return response_data
                return {
                    "status": "error",
                    "message": f"Server error: {response.status_code}"
                }
            return response_data
        except json.JSONDecodeError as e:
            # Якщо JSON невалідний, перевіримо статус код
            if response.status_code >= 400:
                text = response.text[:200] if response.text else "Empty response"
                return {
                    "status": "error",
                    "message": f"Server returned {response.status_code}: {text}"
                }
            # Для успішних відповідей без JSON
            return {
                "status": "success",
                "message": response.text[:200] if response.text else "OK"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error parsing response: {str(e)}"
            }

    def register(self, username: str, password: str) -> Dict:
        """Реєстрація нового користувача"""
        try:
            url = f"{self.base_url}/api/register"
            data = {"username": username, "password": password}
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except requests.exceptions.ConnectionError:
            return {
                "status": "error",
                "message": "Неможливо підключитися до сервера. Переконайтеся, що сервер запущено на http://127.0.0.1:18080"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Помилка підключення: {str(e)}"
            }

    def login(self, username: str, password: str) -> Dict:
        """Вхід користувача"""
        try:
            url = f"{self.base_url}/api/login"
            data = {"username": username, "password": password}
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except requests.exceptions.ConnectionError:
            return {
                "status": "error",
                "message": "Неможливо підключитися до сервера. Переконайтеся, що сервер запущено на http://127.0.0.1:18080"
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Помилка підключення: {str(e)}"
            }

    def create_post(self, user_id: int, content_text: str, image_path: Optional[str] = None) -> Dict:
        """Створення нового поста"""
        file_handle = None
        try:
            url = f"{self.base_url}/api/posts"
            
            print(f"НАЛАГОДЖЕННЯ: user_id={user_id} (тип: {type(user_id).__name__}), content_text={content_text}, image_path={image_path}")
            
            if image_path:
                # Відправляємо multipart/form-data з файлом
                # Передаємо user_id та content_text як параметри запиту
                file_handle = open(image_path, 'rb')
                files = {
                    'image': file_handle
                }
                params = {
                    'user_id': user_id,
                    'content_text': content_text
                }
                print(f"НАЛАГОДЖЕННЯ: Відправка multipart з параметрами запиту: {params}")
                response = self.session.post(url, files=files, params=params, timeout=10)
            else:
                # Відправляємо JSON без зображення
                data = {
                    "user_id": user_id,
                    "content_text": content_text,
                    "image_path": ""
                }
                print(f"НАЛАГОДЖЕННЯ: Відправка JSON з даними: {data}")
                response = self.session.post(url, json=data, timeout=5)
            
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Помилка при створенні поста: {str(e)}"
            }
        finally:
            # Закриваємо файл якщо він був відкритий
            if file_handle:
                file_handle.close()

    def get_posts(self) -> List[Dict]:
        """Отримання всіх постів"""
        try:
            url = f"{self.base_url}/api/posts"
            response = self.session.get(url, timeout=5)
            result = self._parse_response(response)
            
            # Якщо це список, повернути його, інакше повернути порожній список
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and result.get("status") == "error":
                return [result]
            return result if isinstance(result, list) else [result]
        except Exception as e:
            return [{"status": "error", "message": f"Error fetching posts: {str(e)}"}]

    def get_post(self, post_id: int) -> Dict:
        """Отримання конкретного поста"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}"
            response = self.session.get(url, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error fetching post: {str(e)}"
            }

    def delete_post(self, post_id: int) -> Dict:
        """Видалення поста"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}"
            response = self.session.delete(url, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error deleting post: {str(e)}"
            }

    def create_comment(self, post_id: int, user_id: int, comment_text: str) -> Dict:
        """Додавання коментаря до поста"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}/comments"
            data = {"user_id": user_id, "comment_text": comment_text}
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error creating comment: {str(e)}"
            }

    def get_comments(self, post_id: int) -> List[Dict]:
        """Отримання коментарів до поста"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}/comments"
            response = self.session.get(url, timeout=5)
            result = self._parse_response(response)
            
            # Якщо це список, повернути його, інакше повернути порожний список
            if isinstance(result, list):
                return result
            elif isinstance(result, dict) and result.get("status") == "error":
                return [result]
            return result if isinstance(result, list) else [result]
        except Exception as e:
            return [{"status": "error", "message": f"Error fetching comments: {str(e)}"}]

    def get_image_url(self, image_path: str) -> str:
        """Формування URL для зображення"""
        if not image_path:
            return ""
        return f"{self.base_url}/uploads/{image_path}"
    
    def like_post(self, post_id: int, user_id: int) -> Dict:
        """Поставити лайк посту"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}/like"
            data = {"user_id": user_id}
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error liking post: {str(e)}"
            }
    
    def unlike_post(self, post_id: int, user_id: int) -> Dict:
        """Видалити лайк з посту"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}/unlike"
            data = {"user_id": user_id}
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error unliking post: {str(e)}"
            }
    
    def get_likes(self, post_id: int) -> Dict:
        """Отримати інформацію про лайки посту"""
        try:
            url = f"{self.base_url}/api/posts/{post_id}/likes"
            response = self.session.get(url, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error fetching likes: {str(e)}"
            }
    
    def get_users(self) -> List[Dict]:
        """Отримання списку користувачів"""
        try:
            url = f"{self.base_url}/api/users"
            response = self.session.get(url, timeout=5)
            result = self._parse_response(response)
            
            if isinstance(result, list):
                return result
            return []
        except Exception as e:
            return []
    
    def send_message(self, sender_id: int, receiver_id: int, message_text: str) -> Dict:
        """Відправити повідомлення користувачу"""
        try:
            url = f"{self.base_url}/api/messages"
            data = {
                "sender_id": sender_id,
                "receiver_id": receiver_id,
                "message_text": message_text
            }
            response = self.session.post(url, json=data, timeout=5)
            return self._parse_response(response)
        except Exception as e:
            return {
                "status": "error",
                "message": f"Error sending message: {str(e)}"
            }
    
    def get_messages(self, user_id: int, other_user_id: int) -> List[Dict]:
        """Отримання повідомлень між двома користувачами"""
        try:
            url = f"{self.base_url}/api/messages/{user_id}/{other_user_id}"
            response = self.session.get(url, timeout=5)
            result = self._parse_response(response)
            
            if isinstance(result, list):
                return result
            return []
        except Exception as e:
            return []
