"""
Тестування продуктивності серва при різних навантаженнях
Проводить тести на швидкість відповіді серва
"""

import requests
import time
import json
import statistics
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import threading
import random
import string

# Конфігурація
API_BASE_URL = "http://127.0.0.1:18080"
TEST_RESULTS_FILE = "performance_results.json"

# Стилі для графіків
plt.style.use('seaborn-v0_8-darkgrid')
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']


class PerformanceTester:
    def __init__(self):
        self.results = defaultdict(list)
        self.test_users = []
        self.test_posts = []
        self.total_requests = 0
        self.failed_requests = 0
        self.errors = []

    def log(self, message):
        """Логування з часовою міткою"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {message}")

    def check_server(self):
        """Перевірка доступності серва"""
        try:
            response = requests.get(f"{API_BASE_URL}/api/posts", timeout=5)
            if response.status_code == 200:
                self.log("✅ Сервер доступний")
                return True
        except Exception as e:
            self.log(f"❌ Сервер недоступний: {e}")
            return False
        return False

    def create_test_user(self, username):
        """Створення тестового користувача"""
        try:
            password = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            response = requests.post(
                f"{API_BASE_URL}/api/register",
                json={"username": username, "password": password},
                timeout=5
            )
            self.total_requests += 1
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    user_id = data.get('user_id')
                    self.test_users.append({
                        'username': username,
                        'user_id': user_id,
                        'password': password
                    })
                    return user_id
        except Exception as e:
            self.failed_requests += 1
            self.errors.append(f"Помилка реєстрації: {e}")
        return None

    def create_test_post(self, user_id, content):
        """Створення тестового поста"""
        try:
            response = requests.post(
                f"{API_BASE_URL}/api/posts",
                json={
                    "user_id": user_id,
                    "content_text": content
                },
                timeout=5
            )
            self.total_requests += 1
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return data.get('post_id')
        except Exception as e:
            self.failed_requests += 1
            self.errors.append(f"Помилка створення поста: {e}")
        return None

    def measure_response_time(self, url, method='GET', data=None, count=10, label=""):
        """Вимірювання часу відповіді для endpoint'а"""
        response_times = []
        
        for i in range(count):
            try:
                start_time = time.time()
                
                if method == 'GET':
                    response = requests.get(url, timeout=10)
                elif method == 'POST':
                    response = requests.post(url, json=data, timeout=10)
                
                elapsed_time = (time.time() - start_time) * 1000  # в мілісекундах
                self.total_requests += 1
                
                if response.status_code == 200:
                    response_times.append(elapsed_time)
                else:
                    self.failed_requests += 1
            except requests.exceptions.Timeout:
                self.failed_requests += 1
                self.errors.append(f"Timeout при запиті до {url}")
            except Exception as e:
                self.failed_requests += 1
                self.errors.append(f"Помилка при запиті: {e}")
        
        if response_times:
            stats = {
                'min': min(response_times),
                'max': max(response_times),
                'avg': statistics.mean(response_times),
                'median': statistics.median(response_times),
                'stdev': statistics.stdev(response_times) if len(response_times) > 1 else 0,
                'all_times': response_times
            }
            self.results[label] = response_times
            return stats
        return None

    def test_get_posts_performance(self, post_count):
        """Тест: Отримання постів з різною кількістю записів"""
        self.log(f"\n📊 Тест 1: Отримання постів (очікується {post_count} постів)")
        
        # Підготовка: створюємо тестові пости
        if len(self.test_users) == 0:
            self.log("  → Створення тестового користувача...")
            user_id = self.create_test_user(f"test_user_{int(time.time())}")
            if not user_id:
                self.log("  ❌ Не вдалося створити користувача")
                return None

        # Перевіримо скільки постів вже в базі
        try:
            response = requests.get(f"{API_BASE_URL}/api/posts", timeout=5)
            self.total_requests += 1
            current_posts = len(response.json()) if response.status_code == 200 else 0
        except:
            current_posts = 0

        user_id = self.test_users[0]['user_id'] if self.test_users else 1

        # Додаємо необхідну кількість постів
        posts_needed = max(0, post_count - current_posts)
        if posts_needed > 0:
            self.log(f"  → Додавання {posts_needed} тестових постів...")
            for i in range(posts_needed):
                self.create_test_post(user_id, f"Тестовий пост #{i+1}")
                if (i + 1) % 10 == 0:
                    self.log(f"    • Додано {i+1}/{posts_needed} постів")

        # Тест отримання постів
        self.log(f"  → Вимірювання часу отримання постів (10 запитів)...")
        stats = self.measure_response_time(
            f"{API_BASE_URL}/api/posts",
            method='GET',
            count=10,
            label=f"GET /posts ({post_count} записів)"
        )
        
        if stats:
            self.log(f"  ✅ Результати:")
            self.log(f"     • Мін: {stats['min']:.2f} мс")
            self.log(f"     • Макс: {stats['max']:.2f} мс")
            self.log(f"     • Середнє: {stats['avg']:.2f} мс")
            self.log(f"     • Медіана: {stats['median']:.2f} мс")
        
        return stats

    def test_concurrent_requests(self, num_threads=5, requests_per_thread=10):
        """Тест: Конкурентні запити"""
        self.log(f"\n📊 Тест 2: Конкурентні запити ({num_threads} потоків, {requests_per_thread} запитів на потік)")
        
        results = []
        errors = []
        lock = threading.Lock()

        def worker(thread_id):
            for req_id in range(requests_per_thread):
                try:
                    start_time = time.time()
                    response = requests.get(f"{API_BASE_URL}/api/posts", timeout=10)
                    elapsed_time = (time.time() - start_time) * 1000
                    
                    with lock:
                        self.total_requests += 1
                        if response.status_code == 200:
                            results.append(elapsed_time)
                        else:
                            self.failed_requests += 1
                except Exception as e:
                    with lock:
                        self.failed_requests += 1
                        errors.append(f"Потік {thread_id}: {e}")

        # Запуск потоків
        threads = []
        start_time = time.time()
        
        for i in range(num_threads):
            thread = threading.Thread(target=worker, args=(i,))
            threads.append(thread)
            thread.start()

        # Очікування завершення всіх потоків
        for thread in threads:
            thread.join()

        total_time = time.time() - start_time

        if results:
            stats = {
                'min': min(results),
                'max': max(results),
                'avg': statistics.mean(results),
                'median': statistics.median(results),
                'stdev': statistics.stdev(results) if len(results) > 1 else 0,
                'all_times': results,
                'total_time': total_time,
                'requests_per_second': len(results) / total_time
            }
            self.results[f"Конкурентні запити ({num_threads}x{requests_per_thread})"] = results
            
            self.log(f"  ✅ Результати:")
            self.log(f"     • Кількість успішних запитів: {len(results)}")
            self.log(f"     • Мін: {stats['min']:.2f} мс")
            self.log(f"     • Макс: {stats['max']:.2f} мс")
            self.log(f"     • Середнє: {stats['avg']:.2f} мс")
            self.log(f"     • Кількість запитів/сек: {stats['requests_per_second']:.2f}")
            
            return stats
        return None

    def test_create_posts_performance(self, num_posts=10):
        """Тест: Створення постів"""
        self.log(f"\n📊 Тест 3: Створення постів ({num_posts} постів)")
        
        if len(self.test_users) == 0:
            self.log("  → Створення тестового користувача...")
            user_id = self.create_test_user(f"test_user_{int(time.time())}")
            if not user_id:
                self.log("  ❌ Не вдалося створити користувача")
                return None
        else:
            user_id = self.test_users[0]['user_id']

        response_times = []
        
        self.log(f"  → Створення {num_posts} постів...")
        for i in range(num_posts):
            try:
                start_time = time.time()
                response = requests.post(
                    f"{API_BASE_URL}/api/posts",
                    json={
                        "user_id": user_id,
                        "content_text": f"Пост для тестування #{i+1} {datetime.now()}"
                    },
                    timeout=10
                )
                elapsed_time = (time.time() - start_time) * 1000
                self.total_requests += 1
                
                if response.status_code == 200:
                    response_times.append(elapsed_time)
                else:
                    self.failed_requests += 1
                    
                if (i + 1) % 2 == 0:
                    self.log(f"    • Створено {i+1}/{num_posts} постів")
            except Exception as e:
                self.failed_requests += 1
                self.errors.append(f"Помилка при створенні поста: {e}")

        if response_times:
            stats = {
                'min': min(response_times),
                'max': max(response_times),
                'avg': statistics.mean(response_times),
                'median': statistics.median(response_times),
                'stdev': statistics.stdev(response_times) if len(response_times) > 1 else 0,
                'all_times': response_times
            }
            self.results[f"POST /posts ({num_posts} постів)"] = response_times
            
            self.log(f"  ✅ Результати:")
            self.log(f"     • Мін: {stats['min']:.2f} мс")
            self.log(f"     • Макс: {stats['max']:.2f} мс")
            self.log(f"     • Середнє: {stats['avg']:.2f} мс")
            
            return stats
        return None

    def test_api_endpoints(self):
        """Тест: Різні API endpoints"""
        self.log(f"\n📊 Тест 4: Тестування різних endpoints")
        
        endpoints = [
            ("GET /api/posts", f"{API_BASE_URL}/api/posts", "GET"),
        ]
        
        endpoint_stats = {}
        
        for name, url, method in endpoints:
            self.log(f"  → Тестування {name}...")
            stats = self.measure_response_time(url, method=method, count=15, label=name)
            if stats:
                endpoint_stats[name] = stats
                self.log(f"    ✅ Середнє: {stats['avg']:.2f} мс")
        
        return endpoint_stats

    def generate_performance_table(self):
        """Генерація таблиці з результатами"""
        self.log("\n" + "="*80)
        self.log("📋 ТАБЛИЦЯ РЕЗУЛЬТАТІВ ТЕСТУВАННЯ ПРОДУКТИВНОСТІ")
        self.log("="*80)
        
        table_data = []
        
        for test_name, response_times in self.results.items():
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                min_time = min(response_times)
                max_time = max(response_times)
                avg_time = statistics.mean(response_times)
                median_time = statistics.median(response_times)
                stdev = statistics.stdev(response_times) if len(response_times) > 1 else 0
                
                table_data.append({
                    'Тест': test_name,
                    'Кількість': len(response_times),
                    'Мін (мс)': f"{min_time:.2f}",
                    'Макс (мс)': f"{max_time:.2f}",
                    'Середнє (мс)': f"{avg_time:.2f}",
                    'Медіана (мс)': f"{median_time:.2f}",
                    'StdDev (мс)': f"{stdev:.2f}"
                })
        
        # Вивід таблиці
        if table_data:
            # Заголовок
            headers = ['Тест', 'К-сть', 'Мін (мс)', 'Макс (мс)', 'Середнє (мс)', 'Медіана (мс)', 'StdDev']
            col_widths = [40, 8, 12, 12, 14, 14, 12]
            
            # Вивід заголовку
            header_line = "| " + " | ".join(
                f"{headers[i]:<{col_widths[i]-2}}" for i in range(len(headers))
            ) + " |"
            self.log(header_line)
            self.log("|" + "-" * (len(header_line) - 2) + "|")
            
            # Вивід даних
            for data in table_data:
                row = "| " + " | ".join([
                    f"{data['Тест']:<{col_widths[0]-2}}",
                    f"{data['Кількість']:>{col_widths[1]-2}}",
                    f"{data['Мін (мс)']:>{col_widths[2]-2}}",
                    f"{data['Макс (мс)']:>{col_widths[3]-2}}",
                    f"{data['Середнє (мс)']:>{col_widths[4]-2}}",
                    f"{data['Медіана (мс)']:>{col_widths[5]-2}}",
                    f"{data['StdDev (мс)']:>{col_widths[6]-2}}"
                ]) + " |"
                self.log(row)
        
        self.log("="*80)

    def save_results_to_json(self):
        """Збереження результатів у JSON"""
        results_dict = {}
        
        for test_name, response_times in self.results.items():
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                results_dict[test_name] = {
                    'min': min(response_times),
                    'max': max(response_times),
                    'avg': statistics.mean(response_times),
                    'median': statistics.median(response_times),
                    'stdev': statistics.stdev(response_times) if len(response_times) > 1 else 0,
                    'count': len(response_times)
                }
        
        results_dict['summary'] = {
            'total_requests': self.total_requests,
            'failed_requests': self.failed_requests,
            'success_rate': f"{(100 * (self.total_requests - self.failed_requests) / self.total_requests) if self.total_requests > 0 else 0:.2f}%",
            'timestamp': datetime.now().isoformat()
        }
        
        with open(TEST_RESULTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(results_dict, f, indent=2, ensure_ascii=False)
        
        self.log(f"\n✅ Результати збережені у файл: {TEST_RESULTS_FILE}")

    def generate_charts(self):
        """Генерація графіків"""
        if not self.results or all(not v for v in self.results.values()):
            self.log("⚠️ Немає даних для генерації графіків")
            return

        # График 1: Порівняння середніх часів відповіді
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('📊 Аналіз продуктивності серва', fontsize=16, fontweight='bold')

        # Graph 1: Average response times
        ax1 = axes[0, 0]
        test_names = []
        avg_times = []
        
        for test_name, response_times in self.results.items():
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                test_names.append(test_name)
                avg_times.append(statistics.mean(response_times))

        if test_names:
            bars1 = ax1.barh(test_names, avg_times, color=colors[:len(test_names)])
            ax1.set_xlabel('Середній час відповіді (мс)', fontweight='bold')
            ax1.set_title('Середній час відповіді за тестами', fontweight='bold')
            ax1.grid(axis='x', alpha=0.3)
            
            # Додаємо значення на графік
            for i, (bar, value) in enumerate(zip(bars1, avg_times)):
                ax1.text(value, i, f' {value:.2f} мс', va='center')

        # Graph 2: Min/Max comparison
        ax2 = axes[0, 1]
        test_names_2 = []
        min_times = []
        max_times = []
        
        for test_name, response_times in self.results.items():
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                test_names_2.append(test_name)
                min_times.append(min(response_times))
                max_times.append(max(response_times))

        if test_names_2:
            x = np.arange(len(test_names_2))
            width = 0.35
            
            bars1 = ax2.bar(x - width/2, min_times, width, label='Мінімум', color='#4ECDC4')
            bars2 = ax2.bar(x + width/2, max_times, width, label='Максимум', color='#FF6B6B')
            
            ax2.set_ylabel('Час (мс)', fontweight='bold')
            ax2.set_title('Мінімальний і максимальний час відповіді', fontweight='bold')
            ax2.set_xticks(x)
            ax2.set_xticklabels(test_names_2, rotation=45, ha='right')
            ax2.legend()
            ax2.grid(axis='y', alpha=0.3)

        # Graph 3: Distribution of response times (boxplot)
        ax3 = axes[1, 0]
        box_data = []
        box_labels = []
        
        for test_name, response_times in self.results.items():
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                box_data.append(response_times)
                box_labels.append(test_name)

        if box_data:
            bp = ax3.boxplot(box_data, labels=box_labels, patch_artist=True)
            
            # Заповнювання кольорами
            for patch, color in zip(bp['boxes'], colors):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
            
            ax3.set_ylabel('Час відповіді (мс)', fontweight='bold')
            ax3.set_title('Розподіл часу відповіді (Box Plot)', fontweight='bold')
            ax3.set_xticklabels(box_labels, rotation=45, ha='right')
            ax3.grid(axis='y', alpha=0.3)

        # Graph 4: Request counts and success rate
        ax4 = axes[1, 1]
        
        success_count = self.total_requests - self.failed_requests
        failed_count = self.failed_requests
        
        sizes = [success_count, failed_count]
        labels_pie = [f'Успішні\n({success_count})', f'Помилки\n({failed_count})']
        colors_pie = ['#4ECDC4', '#FF6B6B']
        explode = (0.05, 0.1)
        
        wedges, texts, autotexts = ax4.pie(
            sizes, 
            labels=labels_pie, 
            autopct='%1.1f%%',
            colors=colors_pie,
            explode=explode,
            startangle=90
        )
        
        ax4.set_title(f'Загальна статистика запитів\nВсього: {self.total_requests}', fontweight='bold')
        
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        plt.tight_layout()
        
        # Збереження графіків
        charts_file = 'performance_charts.png'
        plt.savefig(charts_file, dpi=300, bbox_inches='tight')
        self.log(f"\n✅ Графіки збережені у файл: {charts_file}")
        
        # Показ графіків
        plt.show()

    def generate_detailed_charts(self):
        """Генерація детальних графіків по часам відповіді"""
        if not self.results:
            return

        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        fig.suptitle('📈 Детальний аналіз часів відповіді', fontsize=14, fontweight='bold')

        # Graph 1: Гістограма часів відповіді для першого найбільшого тесту
        ax1 = axes[0]
        largest_test = max(self.results.items(), key=lambda x: len(x[1]) if isinstance(x[1], list) else 0)
        
        if largest_test and len(largest_test[1]) > 0:
            ax1.hist(largest_test[1], bins=20, color='#45B7D1', edgecolor='black', alpha=0.7)
            ax1.set_xlabel('Час відповіді (мс)', fontweight='bold')
            ax1.set_ylabel('Частота', fontweight='bold')
            ax1.set_title(f'Розподіл часів відповіді: {largest_test[0]}', fontweight='bold')
            ax1.grid(axis='y', alpha=0.3)

        # Graph 2: Лінійний графік часів відповіді за порядком
        ax2 = axes[1]
        for test_name, response_times in list(self.results.items())[:3]:
            if response_times and isinstance(response_times, list) and len(response_times) > 0:
                ax2.plot(range(len(response_times)), response_times, marker='o', label=test_name, linewidth=2)

        ax2.set_xlabel('Номер запиту', fontweight='bold')
        ax2.set_ylabel('Час відповіді (мс)', fontweight='bold')
        ax2.set_title('Часи відповіді за порядком запитів', fontweight='bold')
        ax2.legend()
        ax2.grid(alpha=0.3)

        plt.tight_layout()
        
        charts_file = 'performance_detailed_charts.png'
        plt.savefig(charts_file, dpi=300, bbox_inches='tight')
        self.log(f"✅ Детальні графіки збережені у файл: {charts_file}")
        
        plt.show()

    def run_all_tests(self):
        """Запуск всіх тестів"""
        self.log("\n" + "="*80)
        self.log("🚀 ЗАПУСК КОМПЛЕКСНОГО ТЕСТУВАННЯ ПРОДУКТИВНОСТІ СЕРВА")
        self.log("="*80)
        
        # Перевірка серва
        if not self.check_server():
            self.log("❌ Не вдалося підключитися до серва. Переконайтеся, що сервер запущено.")
            return

        # Запуск тестів
        try:
            # Тест 1: Отримання постів з різними навантаженнями
            self.test_get_posts_performance(10)
            self.test_get_posts_performance(50)
            self.test_get_posts_performance(100)

            # Тест 2: Конкурентні запити
            self.test_concurrent_requests(num_threads=5, requests_per_thread=5)
            self.test_concurrent_requests(num_threads=10, requests_per_thread=5)

            # Тест 3: Створення постів
            self.test_create_posts_performance(5)

            # Тест 4: API endpoints
            self.test_api_endpoints()

        except Exception as e:
            self.log(f"❌ Помилка під час тестування: {e}")

        # Генерація результатів
        self.generate_performance_table()
        self.save_results_to_json()
        self.generate_charts()
        self.generate_detailed_charts()

        # Фінальна статистика
        self.log("\n" + "="*80)
        self.log("📊 ФІНАЛЬНА СТАТИСТИКА")
        self.log("="*80)
        self.log(f"✓ Всього запитів: {self.total_requests}")
        self.log(f"✓ Успішних запитів: {self.total_requests - self.failed_requests}")
        self.log(f"✓ Помилок: {self.failed_requests}")
        if self.total_requests > 0:
            success_rate = (self.total_requests - self.failed_requests) / self.total_requests * 100
            self.log(f"✓ Коефіцієнт успіху: {success_rate:.2f}%")
        
        if self.errors and len(self.errors) <= 10:
            self.log("\n⚠️ Помилки:")
            for error in self.errors[:10]:
                self.log(f"  • {error}")
        
        self.log("="*80)


def main():
    """Основна функція"""
    tester = PerformanceTester()
    tester.run_all_tests()


if __name__ == "__main__":
    main()
