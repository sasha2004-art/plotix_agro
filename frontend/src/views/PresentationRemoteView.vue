<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import websocketService from '@/services/websocketService';
import Button from '@/components/ui/Button.vue';
import { ChevronLeft, ChevronRight } from 'lucide-vue-next';

// Это должно соответствовать количеству слайдов в PresentationView.vue
const totalSlides = 18; // Всего 18 слайдов (индексы 0-17)

const currentSlide = ref(0);

const speakerNotes = [
  // Слайд 0: Титульный
  "Начало. Просто логотип. Молчим, ждем внимания.",
  // Слайд 1: Вступление
  "Добрый день. Сегодня мы поговорим не просто о технологиях. Мы переосмыслим то, как мы видим сельское хозяйство.",
  // Слайд 2: Проблема 1
  "Каждый год фермеры по всему миру сталкиваются с невидимой угрозой. Угрозой, которая съедает их прибыль.",
  // Слайд 3: Проблема 2
  "Это потери до 30% урожая. Почему? Скрытые болезни. Недостаток влаги. Неэффективное использование удобрений.",
  // Слайд 4: Проблема 3
  "Проблема в том, что эти угрозы невидимы для человеческого глаза... до тех пор, пока не станет слишком поздно.",
  // Слайд 5: Прорыв 1
  "Но что, если бы вы могли видеть невидимое? (Пауза)",
  // Слайд 6: Прорыв 2
  "Представляем Plotix Agro. Мы не просто анализируем данные. Мы даем вам зрение.",
  // Слайд 7: Прорыв 3
  "Используя комбинацию спутниковых данных и искусственного интеллекта, мы даем вам полное понимание каждого сантиметра вашего поля.",
  // Слайд 8: Демонстрация 1
  "И это невероятно просто. Давайте покажу, как это работает. Всего три шага.",
  // Слайд 9: Демонстрация 2 (ШАГ 1)
  "Шаг первый: вы просто очерчиваете ваше поле на карте. Никаких сложных настроек.",
  // Слайд 10: Демонстрация 3 (ШАГ 2)
  "Шаг второй: вы нажимаете всего одну кнопку. «Запустить детальный анализ».",
  // Слайд 11: Демонстрация 4 (ШАГ 3)
  "И шаг третий: вы мгновенно получаете ясные и конкретные рекомендации. Наш ИИ обнаружил проблему, объяснил ее и предложил решение.",
  // Слайд 12: Демонстрация 5 (Автономность)
  "Но это не всё. Plotix Agro работает на вас автономно. Система сама следит за новыми снимками и предупредит вас об ухудшении, даже когда вы не в системе.",
  // Слайд 13: Ценность 1
  "В конечном счете, это не о данных. Это об уверенности.",
  // Слайд 14: Ценность 2
  "Уверенности в каждом решении. В каждом гектаре. В каждом сезоне.",
  // Слайд 15: Будущее
  "И это только начало. Мы строим будущее, где ни один колос не будет потерян из-за недостатка информации.",
  // Слайд 16: Технический стек
  "В основе нашего решения лежит мощный технологический стек: FastAPI и Celery на бэкенде, Vue.js на фронтенде и, конечно, LLaMA 3.1 для генерации умных рекомендаций.",
  // Слайд 17: Финал
  "Plotix Agro. Умное поле. Богатый урожай. Спасибо.",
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
  font-size: 2.5rem;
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