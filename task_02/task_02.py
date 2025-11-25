import string
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import requests
import matplotlib.pyplot as plt
from bs4 import BeautifulSoup


def get_text(url):
    """Завантаження тексту з URL та очищення від HTML-тегів, якщо потрібно"""
    try:
        response = requests.get(url)
        response.raise_for_status()
        content_type = response.headers.get("Content-Type", "").lower()

        # Якщо це HTML-сторінка — парсимо через BeautifulSoup
        if "html" in content_type:
            soup = BeautifulSoup(response.text, "html.parser")
            return soup.get_text(separator=" ", strip=True)
        else:
            # Якщо це текстовий файл — повертаємо як є
            return response.text
    except requests.RequestException:
        return None


def remove_punctuation(text):
    """Видалення знаків пунктуації"""
    return text.translate(str.maketrans("", "", string.punctuation))


def map_function(word):
    """Map: кожне слово перетворюється на пару (слово, 1)"""
    return word.lower(), 1


def shuffle_function(mapped_values):
    """Shuffle: групування значень за ключем"""
    shuffled = defaultdict(list)
    for key, value in mapped_values:
        shuffled[key].append(value)
    return shuffled.items()


def reduce_function(key_values):
    """Reduce: підрахунок кількості повторів слова"""
    key, values = key_values
    return key, sum(values)


def map_reduce(text, search_words=None):
    """Виконання MapReduce"""
    text = remove_punctuation(text)
    words = text.split()

    if search_words:
        words = [word.lower() for word in words if word.lower() in search_words]

    with ThreadPoolExecutor() as executor:
        mapped_values = list(executor.map(map_function, words))

    shuffled_values = shuffle_function(mapped_values)

    with ThreadPoolExecutor() as executor:
        reduced_values = list(executor.map(reduce_function, shuffled_values))

    return dict(reduced_values)


def visualize_top_words(word_counts, top_n=10):
    """Візуалізація топ-N слів у вигляді горизонтальної гістограми"""
    sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]
    words, counts = zip(*sorted_words)

    plt.figure(figsize=(10, 6))
    plt.barh(words, counts, color="skyblue")
    plt.xlabel("Frequency")
    plt.ylabel("Words")
    plt.title(f"Top {top_n} Most Frequent Words")
    plt.gca().invert_yaxis()
    plt.show()


if __name__ == "__main__":
    while True:
        url = input("Введіть URL для завантаження тексту (або 'exit' для виходу): ").strip()
        if url.lower() == "exit":
            print("Вихід з програми.")
            break

        text = get_text(url)
        if not text:
            print("Помилка: Не вдалося отримати вхідний текст. Спробуйте ще раз.")
            continue

        result = map_reduce(text)
        print("Загальна кількість унікальних слів:", len(result))
        visualize_top_words(result, top_n=10)

