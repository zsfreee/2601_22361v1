# MERMAID Evidence Memory Demo 🧜‍♀️

Демонстрационное приложение для проверки фактов с использованием персистентной памяти доказательств.
Основано на исследовании: **"MERMAID: Memory-Enhanced Retrieval and Reasoning with Multi-Agent Iterative Knowledge Grounding for Veracity Assessment"**.

## Особенности

- **Декомпозиция утверждений**: Разбиение текста на сущности и тройки знаний (Knowledge Triplets).
- **Память доказательств**: Сохранение найденных фактов для повторного использования.
- **Интеграция с OpenAI**: Использование LLM для анализа и верификации (опционально).
- **Русская локализация**: Полностью переведенный интерфейс.

## Установка

1. **Клонируйте репозиторий:**
    ```bash
    git clone <repository_url>
    cd <project_directory>
    ```

2. **Создайте виртуальное окружение:**
    ```bash
    python -m venv .venv
    source .venv/Scripts/activate  # Для Windows (Git Bash)
    # или
    .venv\Scripts\activate       # Для Windows (CMD)
    ```

3. **Установите зависимости:**
    ```bash
    pip install -r requirements.txt
    ```

4. **Настройте переменные окружения:**
   Создайте файл `.env` на основе `.env_example` и добавьте ваш API ключ OpenAI:
   ```
   OPENAI_API_KEY=sk-...
   ```

## Запуск

```bash
streamlit run app.py
```

## Как использовать

1. Перейдите на вкладку **"Демонстрация"**.
2. Введите утверждение (например, "Albert Einstein won the Nobel Prize").
3. Нажмите **"Добавить в очередь"**, затем **"Запустить проверку очереди"**.
4. Следите за результатами и статистикой использования памяти.

## Оригинальное исследование

**Проект основан на научной статье:**
> **MERMAID: Memory-Enhanced Retrieval and Reasoning with Multi-Agent Iterative Knowledge Grounding for Veracity Assessment**

**Авторы:**
*   Yupeng Cao
*   Chengyang He
*   Yangyang Yu
*   Ping Wang
*   K.P. Subbalakshmi

**Организация:** Stevens Institute of Technology

---
*Разработано в рамках Vibe Coding.*
