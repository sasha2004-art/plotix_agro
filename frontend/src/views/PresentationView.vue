<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const slidesNodeList = ref(null);
const slidesArray = ref([]);
const currentSlide = ref(0);

const showSlide = (index) => {
  slidesArray.value.forEach((slide, i) => {
    if (i === index) {
      slide.classList.add('active');
      // Перезапускаем анимации для элементов на активном слайде
      const animatedElements = slide.querySelectorAll('.fade-in-up');
      animatedElements.forEach(el => {
        el.style.animation = 'none';
        el.offsetHeight; /* reflow */
        el.style.animation = null;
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
  if (e.key === 'ArrowRight') {
    nextSlide();
  } else if (e.key === 'ArrowLeft') {
    prevSlide();
  }
};

const handleClick = (e) => {
  // Игнорируем клики по самим стрелкам, чтобы избежать двойного срабатывания
  if (e.target.closest('.nav-arrow')) {
    return;
  }
  // Переключаем слайд в зависимости от половины экрана, по которой кликнули
  if (e.clientX > window.innerWidth / 2) {
    nextSlide();
  } else {
    prevSlide();
  }
};

onMounted(() => {
  // Получаем DOM-узлы после того, как компонент будет смонтирован
  slidesArray.value = Array.from(slidesNodeList.value.children).filter(child => child.classList.contains('slide'));
  showSlide(currentSlide.value);
  
  // Добавляем слушатели событий
  document.addEventListener('keydown', handleKeydown);
});

onUnmounted(() => {
  // Удаляем слушатели при уничтожении компонента
  document.removeEventListener('keydown', handleKeydown);
});
</script>

<template>
    <div class="presentation-container" @click="handleClick">
        
        <!-- Навигация -->
        <div id="nav-prev" class="nav-arrow" @click.stop="prevSlide()">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>
        </div>
        <div id="nav-next" class="nav-arrow" @click.stop="nextSlide()">
          <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>
        </div>

        <div ref="slidesNodeList">
            <!-- Слайд 0: Титульный -->
            <section class="slide active">
                <div class="slide-content">
                    <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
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

            <!-- Слайд 3: Проблема 2 (С ВИЗУАЛОМ) -->
            <section class="slide full-bleed" style="background-image: url('https://i.imgur.com/8zL4XfE.jpeg');">
                <div class="slide-content">
                    <h1 class="fade-in-up">Почему?</h1>
                    <h3 class="fade-in-up delay-1">Скрытые болезни. Недостаток влаги. Неэффективные удобрения.</h3>
                </div>
            </section>
            
            <!-- Слайд 4: Проблема 3 (С ВИЗУАЛОМ) -->
            <section class="slide full-bleed" style="background-image: url('https://i.imgur.com/a4yPmh7.jpeg');">
                <div class="slide-content">
                    <h2 class="fade-in-up">Проблема невидима для человеческого глаза.</h2>
                    <h1 class="fade-in-up delay-1">До тех пор, пока не станет слишком поздно.</h1>
                </div>
            </section>

            <!-- Слайд 5: Прорыв 1 -->
            <section class="slide" style="background-color: #1f2937; color: white;">
                <div class="slide-content">
                    <h1 class="fade-in-up">Что, если бы вы могли <br><span style="color: var(--base-green);">видеть невидимое?</span></h1>
                </div>
            </section>

            <!-- Слайд 6: Прорыв 2 -->
            <section class="slide">
                <div class="slide-content">
                    <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
                        </div>
                        <span>Plotix Agro</span>
                    </div>
                    <h2 class="fade-in-up delay-1">Мы не просто анализируем. <br>Мы даем вам зрение.</h2>
                </div>
            </section>

            <!-- Слайд 7: Прорыв 3 (С ВИЗУАЛОМ) -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Спутниковые данные + Искусственный интеллект</h2>
                    <h1 class="fade-in-up delay-1 green-text">= Полное понимание вашего поля.</h1>
                    <img src="https://i.imgur.com/uNf8N3U.jpeg" alt="Спутник над Землей" class="slide-image fade-in-up delay-2">
                </div>
            </section>

            <!-- Слайд 8: Демонстрация 1 -->
            <section class="slide">
                <div class="slide-content">
                    <h1 class="fade-in-up">Как это работает?</h1>
                    <h3 class="fade-in-up delay-1">Всего три простых шага.</h3>
                </div>
            </section>

            <!-- Слайд 9: Демонстрация 2 -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 1: Просто очертите ваше поле.</h2>
                    <div class="demo-mockup fade-in-up delay-1">
                         <div class="demo-map">
                            <img src="https://i.imgur.com/r6w5g3B.jpeg" alt="Карта поля">
                         </div>
                    </div>
                 </div>
            </section>
            
            <!-- Слайд 10: Демонстрация 3 -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 2: Нажмите одну кнопку.</h2>
                     <div class="demo-mockup fade-in-up delay-1">
                         <p>Запустить детальный анализ</p>
                    </div>
                 </div>
            </section>
            
            <!-- Слайд 11: Демонстрация 4 -->
            <section class="slide">
                 <div class="slide-content">
                    <h2 class="fade-in-up">Шаг 3: Получите ясные рекомендации. Мгновенно.</h2>
                    <div class="demo-mockup fade-in-up delay-1">
                         <div class="demo-result">
                             <div class="demo-map">
                                <img src="https://i.imgur.com/1I2n89w.jpeg" alt="NDVI Карта">
                             </div>
                             <div class="demo-info">
                                <div class="badge">Требует внимания</div>
                                <h4>Выводы ИИ:</h4>
                                <p>Обнаружены участки с пониженной вегетацией в юго-западной части поля, что может указывать на недостаток влаги или питательных веществ.</p>
                                <br>
                                <h4>Рекомендации:</h4>
                                <ul>
                                  <li>Провести точечный отбор проб почвы.</li>
                                  <li>Скорректировать норму полива.</li>
                                </ul>
                             </div>
                         </div>
                    </div>
                 </div>
            </section>

            <!-- Слайд 12: Демонстрация 5 -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Но это не всё.</h2>
                    <h1 class="fade-in-up delay-1">Plotix Agro работает на вас <span class="green-text">автономно.</span></h1>
                    <p class="fade-in-up delay-2">Система сама следит за новыми снимками и предупредит вас, если состояние поля ухудшится.</p>
                </div>
            </section>

            <!-- Слайд 13: Значение 1 -->
            <section class="slide">
                 <div class="slide-content">
                    <h1 class="fade-in-up">Это не о данных. <br>Это об <span class="green-text">уверенности.</span></h1>
                    <img src="https://i.imgur.com/gK98l1J.jpeg" alt="Фермер с планшетом" class="slide-image fade-in-up delay-1">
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

            <!-- Слайд 15: Будущее (С ВИЗУАЛОМ) -->
            <section class="slide">
                <div class="slide-content">
                    <h2 class="fade-in-up">Это только начало.</h2>
                    <h1 class="fade-in-up delay-1">Мы строим будущее, где ни один колос не будет потерян.</h1>
                    <img src="https://i.imgur.com/J3a5m5T.jpeg" alt="Комбайн на закате" class="slide-image fade-in-up delay-2">
                </div>
            </section>
            
            <!-- НОВЫЙ СЛАЙД 16: Техническая информация -->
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
                                <li>LLaMA 3.1</li>
                                <li>PySTAC & Rasterio</li>
                                <li>Sentinel-2 Imagery</li>
                                <li>Scikit-Image</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Слайд 17: Финал -->
            <section class="slide">
                <div class="slide-content">
                     <div class="logo fade-in-up">
                        <div class="logo-icon">
                            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.42 12.61a2.1 2.1 0 1 1 2.97 2.97L7.95 21 4 22l.99-3.95 5.43-5.44Z"/><path d="M14 4c6.42 6.5 10 14 10 14"/><path d="M13.5 8.5c4.5 4.5 8 10 8 10"/></svg>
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
/* Убрал @import, так как локально подключить Myriad невозможно. 
   Шрифт будет работать, если он есть в системе пользователя. */

:root {
    --base-green: #34d399; /* emerald-400 */
    --dark-green: #059669; /* emerald-600 */
    --light-green-bg: rgba(52, 211, 153, 0.05);
    --text-primary: #1f2937; /* gray-800 */
    --text-secondary: #4b5563; /* gray-600 */
    --background: #ffffff;
    /* ИЗМЕНЕНИЕ: Новый font stack, который ставит Myriad в приоритет. */
    --font-family: 'Myriad Set Pro', 'Myriad Pro', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}

/* Принудительно устанавливаем фон для контейнера, т.к. `body` вне зоны `scoped` */
.presentation-container {
    background-color: var(--background);
}

html, body {
    margin: 0;
    padding: 0;
    height: 100%;
    width: 100%;
    overflow: hidden;
    background-color: var(--background);
    font-family: var(--font-family);
    color: var(--text-primary);
}

.presentation-container {
    position: relative;
    width: 100vw;
    height: 100vh;
    /* Убедимся что компонент занимает весь экран */
    position: fixed;
    top: 0;
    left: 0;
    z-index: 100;
}

.slide {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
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

/* НОВЫЙ СТИЛЬ: Для слайдов с фоновым изображением */
.slide.full-bleed {
    color: white; /* Делаем текст белым по умолчанию */
    background-size: cover;
    background-position: center center;
}
/* НОВЫЙ СТИЛЬ: Псевдо-элемент для затемняющего оверлея */
.slide.full-bleed::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; bottom: 0;
    background-color: rgba(0, 0, 0, 0.4);
    z-index: 1;
}
/* НОВЫЙ СТИЛЬ: Контент должен быть над оверлеем */
.slide.full-bleed .slide-content {
    position: relative;
    z-index: 2;
}
/* НОВЫЙ СТИЛЬ: Тень для текста для лучшей читаемости */
.slide.full-bleed h1, .slide.full-bleed h2, .slide.full-bleed h3 {
    color: white;
    text-shadow: 0 2px 10px rgba(0,0,0,0.5);
}

.slide.active {
    opacity: 1;
    visibility: visible;
    z-index: 2; /* Увеличим z-index чтобы был выше стрелок */
}

.slide-content {
    max-width: 900px;
}

/* --- Стили слайдов --- */

.slide h1 {
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 600;
    margin: 0;
    line-height: 1.2;
    color: var(--text-primary);
}

.slide h2 {
    font-size: clamp(2rem, 5vw, 3.5rem);
    font-weight: 500;
    margin: 0;
    color: var(--text-secondary);
}

.slide h3 {
    font-size: clamp(1.5rem, 3vw, 2.5rem);
    font-weight: 400;
    margin: 20px 0 0 0;
    color: var(--text-secondary);
}

.slide p {
    font-size: clamp(1rem, 2vw, 1.5rem);
    line-height: 1.6;
    margin-top: 20px;
    color: var(--text-secondary);
}

.green-text {
    color: var(--dark-green);
}

.logo {
    display: flex;
    align-items: center;
    gap: 15px;
    font-weight: 600;
    font-size: clamp(2rem, 4vw, 3rem);
    color: var(--text-primary);
    justify-content: center;
}

.logo-icon {
    width: clamp(40px, 6vw, 60px);
    height: clamp(40px, 6vw, 60px);
    background-color: var(--base-green);
    border-radius: 12px;
    display: flex;
    justify-content: center;
    align-items: center;
}

.logo-icon svg {
    width: 60%;
    height: 60%;
    color: white;
}

.slide-image {
    max-width: 80%;
    max-height: 60vh; /* Уменьшил чтобы текст не прилипал к краям */
    border-radius: 20px;
    margin-top: 40px;
    box-shadow: 0 20px 40px rgba(0,0,0,0.1);
}

/* Стили для демо-мокапа */
.demo-mockup {
    width: 100%;
    max-width: 800px;
    aspect-ratio: 16/9;
    background-color: #f9fafb; /* gray-50 */
    border-radius: 20px;
    box-shadow: 0 25px 50px -12px rgba(0,0,0,0.15);
    display: flex;
    align-items: center;
    justify-content: center;
    border: 1px solid #e5e7eb; /* gray-200 */
    padding: 20px;
    box-sizing: border-box;
    transition: all 0.5s ease-in-out;
}

.demo-mockup p {
    font-size: 1.5rem;
    color: var(--text-secondary);
}

.demo-result {
    display: flex;
    justify-content: space-around;
    width: 100%;
    align-items: center;
    text-align: left;
    gap: 20px;
}

.demo-map {
    width: 50%;
    aspect-ratio: 1/1;
    background-color: #e5e7eb; /* gray-200 */
    border-radius: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 500;
    color: var(--text-secondary);
    font-size: 1rem;
    position: relative;
    overflow: hidden;
}
.demo-map img {
   width: 100%;
   height: 100%;
   object-fit: cover;
   filter: saturate(1.2);
}

.demo-info {
    width: 45%;
}

.demo-info .badge {
    display: inline-block;
    padding: 8px 16px;
    border-radius: 99px;
    font-weight: 500;
    color: white;
    background-color: var(--base-green);
    margin-bottom: 15px;
}

.demo-info h4 {
    font-size: 1.2rem;
    font-weight: 600;
    margin: 0 0 10px 0;
    color: var(--text-primary);
}

.demo-info p, .demo-info ul {
    font-size: 0.9rem;
    color: var(--text-secondary);
    margin: 0;
}
.demo-info ul {
  list-style-position: inside;
  padding-left: 0;
}

/* НОВЫЕ СТИЛИ: для технического слайда */
.tech-slide h2 {
    margin-bottom: 40px;
}
.tech-stack {
    display: flex;
    justify-content: space-around;
    gap: 40px;
    width: 100%;
    text-align: left;
}
.tech-column h3 {
    font-size: 1.5rem;
    font-weight: 500;
    color: var(--text-primary);
    border-bottom: 2px solid var(--base-green);
    padding-bottom: 10px;
    margin-bottom: 15px;
}
.tech-column ul {
    list-style: none;
    padding: 0;
    margin: 0;
}
.tech-column li {
    font-size: 1.1rem;
    color: var(--text-secondary);
    margin-bottom: 10px;
}


/* Анимации для появления элементов */
.fade-in-up {
    animation: fadeInUp 1s ease-out forwards;
}

.fade-in-up.delay-1 { animation-delay: 0.3s; }
.fade-in-up.delay-2 { animation-delay: 0.6s; }
.fade-in-up.delay-3 { animation-delay: 0.9s; }

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Навигация */
.nav-arrow {
    position: fixed;
    top: 50%;
    transform: translateY(-50%);
    width: 50px;
    height: 50px;
    z-index: 10;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0.2;
    transition: opacity 0.3s;
    color: var(--text-primary);
}
.nav-arrow:hover {
  opacity: 0.6;
}

#nav-prev { left: 20px; }
#nav-next { right: 20px; }
</style>