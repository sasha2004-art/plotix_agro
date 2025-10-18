<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import websocketService from '@/services/websocketService';
import Button from '@/components/ui/Button.vue';
import { ChevronLeft, ChevronRight } from 'lucide-vue-next';

// Это должно соответствовать количеству слайдов в PresentationView.vue
const totalSlides = 19; // ИЗМЕНЕНО: 19 слайдов (индексы 0-18)

const currentSlide = ref(0);

const speakerNotes = [
    // # Слайд 0
    "Доброе утро. Сегодня мы поговорим о сельском хозяйстве. Одной из древнейших и важнейших индустрий мира.\n",

    // # Слайд 1
    "...И о том, как его изменить. Навсегда. В этой индустрии есть одна проблема, о которой все знают, но с которой смирились.",

    // # Слайд 2
    "Потери. Каждый год мы теряем до трети потенциального урожая.",

    // # Слайд 3
    "Почему? Всё просто. Проблемы не видны вовремя.\nСкрытые болезни. Недостаток влаги. Дефицит питания. ",

    // # Слайд 4
    "Представьте, что вы агроном. Каждый день вы принимаете решения, от которых зависит продовольствие для тысяч людей. Но вы работаете практически вслепую. Доверяя интуиции и опыту. Пока проблема не становится очевидной... и необратимой.",

    // # Слайд 5
    "Мы считаем, что должен быть способ лучше. И мы его создали. ",

    // # Слайд 6
    "Он называется Plotix Agro. Это не просто приложение. Это новый инструмент. По сути — новое чувство для агронома. ",

    // # Слайд 7
    "Мы взяли снимки со спутников... и научили искусственный интеллект понимать язык полей. И это приводит нас к самому главному. Plotix Agro — это не про данные. Это про ясность. Он заменяет догадки — знанием. Тревогу — контролем.\nДаёт уверенность в каждом решении.\nНа каждом гектаре.\nВ каждом сезоне. И это только первый шаг. Мы хотим дать этот инструмент каждому фермеру на планете.",

    // # Слайд 8
    "А теперь — самое интересное. Давайте посмотрим, как это работает. Это невероятно просто.",

    // # Слайд 9
    "Шаг первый. Вы открываете карту и просто очерчиваете своё поле. Вот так. Никаких сложных форм.",

    // # Слайд 10
    "Шаг второй. Вы нажимаете одну кнопку. В этот момент начинается волшебство.",

    // # Слайд 11
    "И через несколько минут... вы получаете не диаграммы и сложные графики. Вы получаете ответ.\nПосмотрите. Система говорит: «Здесь проблема». И сразу же: «Вот что нужно сделать». Она предлагает конкретное удобрение и даже рассчитывает примерную стоимость. Это просто работает.",

    // # Слайд 12
    "Но и это ещё не всё. Вам больше не нужно постоянно проверять.\nPlotix Agro делает это за вас. Он сам следит за полем и сообщит, если что-то пойдёт не так. Он просто... работает в фоне.",

    // # Слайд 13
    "Это не о данных, это об уверенности",

    // # Слайд 14
    "В каждом гектаре В каждом сезоне",

    // # Слайд 15
    "Как нам удалось добиться такой простоты? Благодаря элегантным технологиям.",

    // # Слайд 16 (продолжение)
    "Наш бэкенд на FastAPI и Python — это наш движок, он невероятно быстрый. Задачи по обработке гигабайтов снимков выполняет Celery.\nИнтерфейс на Vue.js и Mapbox — лёгкий, отзывчивый и интуитивно понятный. Мы потратили сотни часов, чтобы вам не пришлось думать, куда нажать.\nИ, наконец, интеллект. Мы анализируем снимки Sentinel-2 с помощью Rasterio. А большая языковая модель LLaMA 3.1 — это наш переводчик. Она берёт сложный язык спутников... и говорит с вами на простом человеческом.",
    
    // # Слайд 17 (Финальный)
    "Спасибо за внимание. Plotix Agro — это умное поле и богатый урожай. Отсканируйте код или перейдите по ссылке, чтобы попробовать прямо сейчас!"
];

const currentNote = computed(() => speakerNotes[currentSlide.value] || "Конец презентации.");

const sendControlCommand = (action) => {
  websocketService.sendMessage({ type: 'presentation_control', action });
};

const next = () => {
  if (currentSlide.value < totalSlides - 1) {
    currentSlide.value++;
    sendControlCommand('next');
  }
};

const prev = () => {
  if (currentSlide.value > 0) {
    currentSlide.value--;
    sendControlCommand('prev');
  }
};

onMounted(() => {
  websocketService.connect();
});

onUnmounted(() => {
  websocketService.disconnect();
});
</script>
<template>
  <div class="remote-container">
    <header class="remote-header">
      <h1>Пульт управления презентацией</h1>
      <p>Слайд {{ currentSlide + 1 }} / {{ totalSlides }}</p>
    </header>

    <main class="speaker-notes">
      <p>{{ currentNote }}</p>
    </main>

    <footer class="remote-controls">
      <Button @click="prev" :disabled="currentSlide === 0" class="control-button">
        <ChevronLeft class="h-8 w-8" />
        <span>Назад</span>
      </Button>
      <Button @click="next" :disabled="currentSlide >= totalSlides - 1" class="control-button">
        <span>Вперед</span>
        <ChevronRight class="h-8 w-8" />
      </Button>
    </footer>
  </div>
</template>
<style scoped>
.remote-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #111827; /* gray-900 */
  color: #d1d5db; /* gray-300 */
  padding: 2rem;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  box-sizing: border-box; 
}
.remote-header {
  text-align: center;
  border-bottom: 1px solid #374151; /* gray-700 */
  padding-bottom: 1rem;
  flex-shrink: 0;
}
.remote-header h1 {
  font-size: 1.5rem;
  font-weight: 600;
  color: #f9fafb; /* gray-50 */
}
.remote-header p {
  font-size: 1rem;
  color: #9ca3af; /* gray-400 */
}
.speaker-notes {
  flex-grow: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem 0;
}
.speaker-notes p {
  font-size: 1.8rem; /* ИЗМЕНЕНО */
  line-height: 1.4;
  text-align: center;
  max-width: 80%;
  color: #f9fafb; /* gray-50 */
}

.remote-controls {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #374151; /* gray-700 */
  flex-shrink: 0;
}
.control-button {
  flex-grow: 1;
  height: 100px;
  font-size: 2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
  background-color: #1f2937; /* gray-800 */
  color: #f9fafb;
}
.control-button:hover {
    background-color: #374151; /* gray-700 */
}
.control-button:disabled {
    background-color: #111827;
    color: #4b5563; /* gray-600 */
    opacity: 0.5;
}
</style>