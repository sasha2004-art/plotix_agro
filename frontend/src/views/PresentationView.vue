<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import websocketService from '@/services/websocketService';

const slidesNodeList = ref(null);
const slidesArray = ref([]);
const currentSlide = ref(0);

// --- ЛОГИКА АНИМАЦИЙ (ИЗ ВАШЕГО КОДА) ---
const showSlide = (index) => {
  slidesArray.value.forEach((slide, i) => {
    if (i === index) {
      slide.classList.add('active');
      const animatedElements = slide.querySelectorAll('.fade-in-up');
      animatedElements.forEach(el => {
        // Удаляем класс, чтобы сбросить состояние
        el.classList.remove('is-animating');
        // Принудительный reflow, чтобы браузер заметил удаление
        void el.offsetWidth;
        // Возвращаем класс, чтобы запустить анимацию заново
        el.classList.add('is-animating');
      });
    } else {
      slide.classList.remove('active');
    }
  });
};

const nextSlide = () => {
  currentSlide.value = (currentSlide.value + 1) % slidesArray.value.length;
  showSlide(currentSlide.value);
};

const prevSlide = () => {
  currentSlide.value = (currentSlide.value - 1 + slidesArray.value.length) % slidesArray.value.length;
  showSlide(currentSlide.value);
};

const handleKeydown = (e) => {
  if (e.key === 'ArrowRight') nextSlide();
  else if (e.key === 'ArrowLeft') prevSlide();
};

const handleClick = (e) => {
  if (e.target.closest('.nav-arrow')) return;
  if (e.clientX > window.innerWidth / 2) nextSlide();
  else prevSlide();
};

onMounted(() => {
  // Инициализируем слайды, но делаем активным первый только после небольшой задержки,
  // чтобы Vue успел смонтировать DOM и анимации сработали корректно при первой загрузке.
  slidesArray.value = Array.from(slidesNodeList.value.children).filter(child => child.classList.contains('slide'));
  setTimeout(() => {
      showSlide(currentSlide.value);
  }, 50);
  
  document.addEventListener('keydown', handleKeydown);
  
  // --- ЛОГИКА WEBSOCKET ---
  // Убедитесь, что сервис настроен корректно в вашем проекте
  if (websocketService && websocketService.connect) {
      websocketService.connect();
  }
});

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown);
  if (websocketService && websocketService.disconnect) {
      websocketService.disconnect();
  }
});

// --- СЛУШАЕМ СООБЩЕНИЯ ОТ ПУЛЬТА ---
watch(() => websocketService.lastMessage, (newMessage) => {
  if (!newMessage) return;
  
  // Используем опциональную цепочку на случай, если структура сообщения отличается
  if (newMessage?.action === 'presentation_next') {
    nextSlide();
  } else if (newMessage?.action === 'presentation_prev') {
    prevSlide();
  }
}, { deep: true });
</script>

<template>
    <div class="presentation-container" @click="handleClick">
        
        <div id="nav-prev" class="nav-arrow" @click.stop="prevSlide()">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>
        </div>
        <div id="nav-next" class="nav-arrow" @click.stop="nextSlide()">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>
        </div>

        <div ref="slidesNodeList">
            <!-- Слайд 0: Титульный -->
            <section class="slide">
                <div class="slide-content">
                    <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" class="logo-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
                        </div>
                        <span>Plotix Agro</span>
                    </div>
                </div>
            </section>

            <!-- Слайд 1: Вступление -->
            <section class="slide">
                <div class="slide-content">
                    <h1 class="fade-in-up">Сегодня мы переосмыслим то, <br>как мы видим сельское хозяйство.</h1>
                </div>
            </section>

            <!-- Слайд 2: Проблема 1 -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Каждый год фермеры сталкиваются с невидимой угрозой.</h2>
                    <h1 class="fade-in-up delay-1">Потери до 30% урожая.</h1>
                </div>
            </section>

            <!-- Слайд 3: Проблема 2 -->
            <section class="slide">
                <div class="slide-content">
                    <h1 class="fade-in-up">Почему?</h1>
                    <h3 class="fade-in-up delay-1">Скрытые болезни. Недостаток влаги. Неэффективные удобрения.</h3>
                </div>
            </section>
            
            <!-- Слайд 4: Проблема 3 -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Проблема невидима для человеческого глаза.</h2>
                    <h1 class="fade-in-up delay-1">До тех пор, пока не станет слишком поздно.</h1>
                </div>
            </section>

            <!-- Слайд 5: Прорыв 1 -->
            <section class="slide" style="background-color: #1f2937; color: white;">
                <div class="slide-content">
                    <h1 class="fade-in-up">Что, если бы вы могли <br><span class="green-text">видеть невидимое?</span></h1>
                </div>
            </section>

            <!-- Слайд 6: Прорыв 2 (С ЛОГО) -->
            <section class="slide">
                <div class="slide-content">
                    <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" class="logo-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
                        </div>
                        <span>Plotix Agro</span>
                    </div>
                    <h2 class="fade-in-up delay-1">Мы не просто анализируем. <br>Мы даем вам зрение.</h2>
                </div>
            </section>

            <!-- Слайд 7: Прорыв 3 -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Спутниковые данные + Искусственный интеллект</h2>
                    <h1 class="fade-in-up delay-1 green-text">= Полное понимание вашего поля.</h1>
                </div>
            </section>

            <!-- Слайд 8: Демонстрация 1 -->
            <section class="slide">
                <div class="slide-content">
                    <h1 class="fade-in-up">Как это работает?</h1>
                    <h3 class="fade-in-up delay-1">Всего три простых шага.</h3>
                </div>
            </section>

            <!-- Слайд 9: Демонстрация 2 (ШАГ 1 - ОБНОВЛЕН) -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 1: Просто очертите ваше поле.</h2>
                    <div class="demo-mockup fade-in-up delay-1">
                         <!-- Картинку demo_step1_draw.png нужно положить в frontend/public/static/ -->
                         <img src="/static/demo_step1_draw.png" alt="Очерчивание поля на карте" class="mockup-image">
                    </div>
                 </div>
            </section>
            
            <!-- Слайд 10: Демонстрация 3 (ШАГ 2 - ИЗМЕНЕН) -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 2: Нажмите одну кнопку.</h2>
                     <div class="demo-mockup fade-in-up delay-1" style="align-items: flex-start; padding-top: 4rem; justify-content: center;">
                         <!-- Это стилизованный HTML-элемент, имитирующий кнопку из интерфейса -->
                         <button class="demo-button">Запустить детальный анализ</button>
                    </div>
                 </div>
            </section>
            
            <!-- Слайд 11: Демонстрация 4 (ШАГ 3 - ИЗМЕНЕН) -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 3: Получите ясные рекомендации. Мгновенно.</h2>
                    <div class="demo-mockup fade-in-up delay-1 demo-results-mockup">
                        <!-- Это HTML-блок, имитирующий карточку с результатами анализа -->
                        <div class="results-header">
                            <div class="results-title">Сводка Анализа</div>
                            <div class="results-status-badge">Требует внимания</div>
                        </div>
                        <div class="results-body">
                            <div class="results-section">
                                <h4>Выводы ИИ:</h4>
                                <p>Обнаружены участки с пониженным NDVI в южной части поля, что может свидетельствовать о дефиците азота или локальном стрессе растений.</p>
                            </div>
                            <div class="results-section">
                                <h4>Рекомендации:</h4>
                                <ul>
                                    <li>Провести точечное внесение азотных удобрений (Аммиачная селитра).</li>
                                    <li>Проверить систему полива в южной части поля.</li>
                                    <li>Запланировать повторный анализ через 7-10 дней.</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                 </div>
            </section>

            <!-- Слайд 12: Демонстрация 5 (ИЗМЕНЕН) -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Но это не всё.</h2>
                    <h1 class="fade-in-up delay-1">
                        <span class="inline-logo-container">
                            <span class="inline-logo-icon">
                                <svg xmlns="http://www.w3.org/2000/svg" class="inline-logo-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
                            </span>
                            Plotix Agro
                        </span>
                        работает на вас <span class="green-text">автономно.</span>
                    </h1>
                    <p class="fade-in-up delay-2">Система сама следит за новыми снимками и предупредит вас, если состояние поля ухудшится.</p>
                </div>
            </section>

            <!-- Слайд 13: Значение 1 -->
            <section class="slide">
                 <div class="slide-content">
                    <h1 class="fade-in-up">Это не о данных. <br>Это об <span class="green-text">уверенности.</span></h1>
                 </div>
            </section>

            <!-- Слайд 14: Значение 2 -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Уверенность в каждом решении.</h2>
                    <h2 class="fade-in-up delay-1">В каждом гектаре.</h2>
                    <h2 class="fade-in-up delay-2">В каждом сезоне.</h2>
                </div>
            </section>

            <!-- Слайд 15: Будущее -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Это только начало.</h2>
                    <h1 class="fade-in-up delay-1">Мы строим будущее, где ни один колос не будет потерян.</h1>
                </div>
            </section>
            
            <!-- СЛАЙД 16: Техническая информация -->
            <section class="slide">
                <div class="slide-content tech-slide">
                    <h2 class="fade-in-up">Технологический стек</h2>
                    <div class="tech-stack fade-in-up delay-1">
                        <div class="tech-column">
                            <h3>Backend</h3>
                            <ul>
                                <li>FastAPI (Python)</li>
                                <li>PostgreSQL</li>
                                <li>Celery & Redis</li>
                                <li>Docker</li>
                            </ul>
                        </div>
                        <div class="tech-column">
                            <h3>Frontend</h3>
                            <ul>
                                <li>Vue.js 3</li>
                                <li>Mapbox GL JS</li>
                                <li>Tailwind CSS</li>
                            </ul>
                        </div>
                        <div class="tech-column">
                            <h3>AI & Data</h3>
                            <ul>
                                <li>LLaMA 3.1 (Groq)</li>
                                <li>PySTAC & Rasterio</li>
                                <li>Sentinel-2 Imagery</li>
                                <li>NumPy / SciPy</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Слайд 17: Финал (С ЛОГО) -->
            <section class="slide">
                <div class="slide-content">
                     <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" class="logo-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
                        </div>
                        <span>Plotix Agro</span>
                    </div>
                    <h3 class="fade-in-up delay-1">Умное поле. Богатый урожай.</h3>
                </div>
            </section>
        </div>
    </div>
</template>

<style scoped>
:root {
    --base-green: #34d399; /* emerald-400 */
    --dark-green: #059669; /* emerald-600 */
    --text-primary: #1f2937; /* gray-800 */
    --text-secondary: #4b5563; /* gray-600 */
    --background: #ffffff;
    /* ОБНОВЛЕННЫЙ ШРИФТ */
    --font-family: 'Myriad Set Pro', 'Myriad Pro', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

.presentation-container {
    background-color: var(--background);
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 9999;
    font-family: var(--font-family);
    color: var(--text-primary);
}

.slide {
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 5vw;
    box-sizing: border-box;
    opacity: 0;
    visibility: hidden;
    transition: opacity 0.7s ease-in-out, visibility 0.7s;
    background-color: var(--background);
}

.slide.active {
    opacity: 1;
    visibility: visible;
    z-index: 2;
}

.slide-content {
    max-width: 900px;
    width: 100%;
}

/* --- Типографика и Логотип --- */

.slide h1 {
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 600;
    margin: 0;
    line-height: 1.1;
    letter-spacing: -0.02em;
    color: inherit;
}

.slide h2 {
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 500;
    margin: 0;
    line-height: 1.2;
    letter-spacing: -0.01em;
    color: inherit;
}

.slide:not([style*="background-color"]) h2 {
     color: var(--text-secondary);
}

.slide h3 {
    font-size: clamp(1.5rem, 3vw, 2.5rem);
    font-weight: 400;
    margin: 20px 0 0 0;
    color: inherit;
}
.slide:not([style*="background-color"]) h3 {
     color: var(--text-secondary);
}

.slide p {
    font-size: clamp(1rem, 2vw, 1.5rem);
    line-height: 1.6;
    margin-top: 20px;
    color: var(--text-secondary);
}

.green-text {
    color: var(--base-green);
}

.logo {
    display: flex;
    align-items: center;
    gap: 15px;
    font-weight: 600;
    font-size: clamp(2rem, 4vw, 3rem);
    color: inherit;
    justify-content: center;
    letter-spacing: -0.02em;
}

.logo-icon {
    width: clamp(40px, 6vw, 60px);
    height: clamp(40px, 6vw, 60px);
    background-color: var(--base-green);
    border-radius: 12px;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-shrink: 0;
}

.logo-svg {
    width: 60%;
    height: 60%;
    color: white;
}

/* --- НОВЫЕ СТИЛИ ДЛЯ ВСТРОЕННОГО ЛОГОТИПА --- */
.inline-logo-container {
    display: inline-flex;
    align-items: center;
    vertical-align: middle; /* Выравнивание контейнера с текстом */
}
.inline-logo-icon {
    width: 1.1em; /* Размер зависит от размера шрифта h1 */
    height: 1.1em;
    background-color: var(--base-green);
    border-radius: 0.25em;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-shrink: 0;
    margin-right: 0.25em; /* Отступ справа от иконки */
}
.inline-logo-svg {
    width: 60%;
    height: 60%;
    color: white;
}
/* --- КОНЕЦ НОВЫХ СТИЛЕЙ --- */


/* --- Демо-мокап и новые визуалы --- */
.demo-mockup {
    width: 100%;
    max-width: 800px;
    margin: 40px auto 0;
    aspect-ratio: 16/9;
    background-color: #f9fafb;
    border-radius: 20px;
    box-shadow: 0 25px 50px -12px rgba(0,0,0,0.15);
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #e5e7eb;
    padding: 1.5rem;
    box-sizing: border-box;
    overflow: hidden;
}

.mockup-image {
    width: 100%;
    height: 100%;
    object-fit: cover;
    border-radius: 8px;
}

.mockup-image-small {
    max-width: 50%;
    height: auto;
}

/* --- Стили для демо-элементов на слайдах 10 и 11 --- */
.demo-button {
    background-color: #1f2937; /* gray-800, имитация primary */
    color: #f9fafb; /* gray-50, имитация primary-foreground */
    padding: 0.75rem 1.5rem;
    font-size: 1.125rem;
    font-weight: 500;
    border-radius: 0.5rem;
    border: none;
    cursor: default;
    box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
    transition: transform 0.2s;
}
.demo-button:hover {
    transform: translateY(-2px);
}

.demo-results-mockup {
    padding: 2.5rem;
    text-align: left;
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}
.results-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 1rem;
    border-bottom: 1px solid #e5e7eb;
}
.results-title {
    font-size: 1.75rem;
    font-weight: 600;
    color: var(--text-primary);
}
.results-status-badge {
    background-color: #f59e0b; /* yellow-500 */
    color: white;
    padding: 0.5rem 1rem;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 1rem;
}
.results-body {
    display: flex;
    flex-direction: column;
    gap: 1.5rem;
}
.results-section h4 {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
    color: var(--text-primary);
}
.results-section p, .results-section li {
    font-size: 1.1rem;
    color: var(--text-secondary);
    line-height: 1.6;
}
.results-section ul {
    list-style-position: inside;
    list-style-type: '✓ ';
    padding-left: 0.5rem;
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
}


/* --- Технический слайд --- */
.tech-slide h2 {
    margin-bottom: 50px;
    color: var(--text-primary) !important;
}
.tech-stack {
    display: flex;
    justify-content: center;
    gap: 60px;
    width: 100%;
    text-align: left;
}
.tech-column h3 {
    font-size: 1.2rem;
    font-weight: 600;
    color: var(--text-primary) !important;
    border-bottom: 2px solid var(--base-green);
    padding-bottom: 10px;
    margin: 0 0 15px 0;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.tech-column ul {
    list-style: none;
    padding: 0;
    margin: 0;
}
.tech-column li {
    font-size: 1.1rem;
    color: var(--text-secondary);
    margin-bottom: 12px;
    font-weight: 400;
}

/* --- Анимации --- */
.fade-in-up {
    opacity: 0;
    transform: translateY(30px);
}

.fade-in-up.is-animating {
    animation: fadeInUp 1s cubic-bezier(0.25, 0.46, 0.45, 0.94) forwards;
}

.fade-in-up.delay-1 { animation-delay: 0.2s; }
.fade-in-up.delay-2 { animation-delay: 0.4s; }

@keyframes fadeInUp {
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* --- Навигация --- */
.nav-arrow {
    position: fixed;
    top: 50%;
    transform: translateY(-50%);
    width: 60px;
    height: 60px;
    z-index: 10;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.3s, background-color 0.3s;
    color: var(--text-primary);
    border-radius: 50%;
}
.presentation-container:hover .nav-arrow {
    opacity: 0.3;
}
.nav-arrow:hover {
  opacity: 0.8 !important;
  background-color: rgba(0,0,0,0.05);
}

#nav-prev { left: 20px; }
#nav-next { right: 20px; }

/* --- Адаптивность --- */
@media (max-width: 768px) {
    .tech-stack { flex-direction: column; gap: 30px; align-items: center; }
    .tech-column { width: 100%; max-width: 300px; text-align: center; }
    .tech-column h3 { border-bottom: none; text-decoration: underline; text-decoration-color: var(--base-green);}
}
</style>