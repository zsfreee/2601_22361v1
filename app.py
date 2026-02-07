import streamlit as st
import pandas as pd
import plotly.express as px
from src.models import StructuredClaim, EvidenceItem
from src.memory import EvidenceMemory
from src.agents.decomposer import DecomposerAgent
from src.agents.executor import ExecutorAgent
from src.utils import load_environment, get_openai_api_key

# Page config
st.set_page_config(
    page_title="MERMAID Demo",
    page_icon="🧜‍♀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment
load_environment()

# Initialize Session State
if "memory" not in st.session_state:
    st.session_state.memory = EvidenceMemory()
if "claims_queue" not in st.session_state:
    st.session_state.claims_queue = []
if "results" not in st.session_state:
    st.session_state.results = []

# Instantiate Agents
api_key = get_openai_api_key()
if not api_key:
    api_key = st.sidebar.text_input("OpenAI API Key", type="password")

decomposer = DecomposerAgent(api_key=api_key)
executor = ExecutorAgent(api_key=api_key)

# Sidebar
with st.sidebar:
    st.header("Настройки")
    if st.button("Очистить память"):
        st.session_state.memory.clear()
        st.session_state.results = []
        st.success("Память очищена!")
    
    st.divider()
    
    # Stats
    stats = st.session_state.memory.stats
    st.subheader("Статистика памяти")
    col1, col2 = st.columns(2)
    col1.metric("Всего записей", st.session_state.memory.stats.total_stores)
    col2.metric("Хиты памяти", st.session_state.memory.stats.cache_hits)
    
    if stats.total_recalls > 0:
        hit_rate = (stats.cache_hits / (stats.cache_hits + stats.cache_misses)) * 100
        st.metric("Эффективность (Hit Rate)", f"{hit_rate:.1f}%")

# Main Content
st.title("🧜‍♀️ MERMAID: Память доказательств")

tabs = st.tabs(["Демонстрация", "О проекте", "Как провести тест"])

# --- TAB 1: DEMO ---
with tabs[0]:
    col_input, col_queue = st.columns([2, 1])
    
    with col_input:
        st.subheader("1. Ввод утверждения")
        new_claim = st.text_area("Введите утверждение для проверки:", height=100)
        if st.button("Добавить в очередь"):
            if new_claim:
                st.session_state.claims_queue.append(new_claim)
                st.success("Добавлено!")
            else:
                st.warning("Введите текст.")
    
    with col_queue:
        st.subheader("2. Очередь")
        if st.session_state.claims_queue:
            for i, claim in enumerate(st.session_state.claims_queue):
                st.markdown(f"**{i+1}.** {claim}")
            
            if st.button("Запустить проверку очереди", type="primary"):
                with st.spinner("Проверка утверждений..."):
                    results = []
                    progress_bar = st.progress(0)
                    total = len(st.session_state.claims_queue)
                    
                    for i, claim_text in enumerate(st.session_state.claims_queue):
                        # 1. Decompose
                        with st.status(f"Анализ: {claim_text[:30]}..."):
                            st.write("Разложение на сущности...")
                            structured = decomposer.decompose(claim_text)
                            st.json(structured, expanded=False)
                            
                            st.write("Поиск доказательств...")
                            result = executor.execute_verification(
                                structured, st.session_state.memory
                            )
                            results.append(result)
                        
                        progress_bar.progress((i + 1) / total)
                    
                    st.session_state.results.extend(results)
                    st.session_state.claims_queue = [] # Clear queue
                    st.success("Готово!")
        else:
            st.info("Очередь пуста.")

    st.divider()
    
    # Results View
    if st.session_state.results:
        st.subheader("3. Результаты проверки")
        for res in reversed(st.session_state.results):
            with st.expander(f"{res.verdict.value.upper()}: {res.claim}"):
                col_res1, col_res2 = st.columns(2)
                with col_res1:
                    st.markdown(f"**Вердикт:** {res.verdict.value}")
                    st.markdown(f"**Рассуждение:** {res.reasoning}")
                with col_res2:
                    st.markdown("**Использование памяти:**")
                    st.markdown(f"- Найдено в памяти: {res.evidence_from_memory}")
                    st.markdown(f"- Новый поиск: {res.evidence_from_search}")
                
                if res.react_trajectory:
                    st.markdown("**Траектория рассуждений (ReAct):**")
                    for step in res.react_trajectory:
                        st.text(f"Thought: {step.thought}\nAction: {step.action}\nObservation: {step.observation}")

    st.divider()
    
    # Memory Viewer
    st.subheader("🗄️ Содержимое памяти")
    if st.session_state.memory._store:
        entities = st.session_state.memory.get_all_entities()
        selected_entity = st.selectbox("Выберите сущность:", entities)
        
        if selected_entity:
            evidence_list = st.session_state.memory.recall(selected_entity)
            if evidence_list:
                for ev in evidence_list:
                    st.info(f"Source: {ev.source}\n\n{ev.content}")
    else:
        st.write("Память пока пуста.")

# --- TAB 2: ABOUT ---
with tabs[1]:
    st.markdown("""
    ## О проекте MERMAID

    ### Цель
    Это приложение демонстрирует, как **персистентная память доказательств** может сократить количество повторных поисков при автоматической проверке фактов. Система запоминает найденные доказательства и переиспользует их для похожих утверждений.

    ### Основано на исследовании
    - **Статья:** MERMAID: Memory-Enhanced Retrieval and Reasoning with Multi-Agent Iterative Knowledge Grounding for Veracity Assessment
    - **Авторы:** Yupeng Cao, Chengyang He, Yangyang Yu, Ping Wang, K.P. Subbalakshmi (Stevens Institute of Technology)
    
    ### Как это работает
    1. **Декомпозиция** — Утверждение разбивается на сущности (субъекты, объекты).
    2. **Поиск в памяти** — Система проверяет, есть ли уже данные по этим сущностям.
    3. **Внешний поиск** — Если данных нет, выполняется поиск (в демо - симуляция по базе знаний).
    4. **Обновление памяти** — Новые данные сохраняются.
    5. **Верификация** — LLM делает вывод на основе всех данных.

    ### Результаты (из статьи)
    Использование памяти сокращает количество поисковых запросов на **16.7%** в среднем, и до **29.9%** на сложных задачах.
    """)

# --- TAB 3: HOW TO TEST ---
with tabs[2]:
    st.markdown("""
    ## Как провести тест

    Чтобы увидеть эффективность памяти, попробуйте следующий сценарий:

    ### Шаг 1: Первое утверждение (Холодный запуск)
    Введите утверждение:
    > **Albert Einstein won the Nobel Prize in 1921**
    
    Нажмите "Добавить в очередь", затем "Запустить проверку".
    - Система найдет сущности "Albert Einstein", "Nobel Prize".
    - Память пуста -> Будет выполнен "Новый поиск".
    - Доказательства сохранятся в памяти.

    ### Шаг 2: Второе утверждение (Использование памяти)
    Введите утверждение:
    > **Einstein was born in Germany**
    
    Запустите проверку.
    - Система найдет сущность "Einstein".
    - **Внимание на статистику:** Вы увидите, что часть доказательств взята из памяти ("Найдено в памяти"), а поиск выполнен только для недостающих данных.

    ### Шаг 3: Сложное утверждение
    Попробуйте:
    > **Jack Dorsey is the co-founder of Twitter**
    
    Это новая сущность, система снова выполнит поиск и запомнит данные о Джеке Дорси.
    """)
