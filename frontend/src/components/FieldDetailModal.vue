<script setup>
import { ref, watch } from 'vue';
import { Icon } from '@iconify/vue';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import Accordion from '@/components/ui/Accordion.vue';
import AccordionContent from '@/components/ui/AccordionContent.vue';
import AccordionItem from '@/components/ui/AccordionItem.vue';
import AccordionTrigger from '@/components/ui/AccordionTrigger.vue';
import Button from '@/components/ui/Button.vue';
import MapComponent from '@/components/MapComponent.vue';
import analysisService from '@/services/analysisService';
import websocketService from '@/services/websocketService';

const props = defineProps({
  field: { type: Object, required: true },
  open: { type: Boolean, required: true },
});

const emit = defineEmits(['update:open']);

// --- Состояния анализа ---
const analysisState = ref('idle'); // 'idle', 'pending_initial', 'confirm_extended', 'pending_extended', 'success', 'error'
const analysisResult = ref(null);
const analysisError = ref(null);
const currentAnalysisTaskId = ref(null);

// --- Функция сброса состояния ---
const resetAnalysisState = () => {
  analysisState.value = 'idle';
  analysisResult.value = null;
  analysisError.value = null;
  currentAnalysisTaskId.value = null;
};

// --- Следим за сменой поля, чтобы сбросить состояние ---
watch(() => props.field, (newField, oldField) => {
  if (newField && (!oldField || newField.id !== oldField.id)) {
    resetAnalysisState();
  }
});

// --- Этап 1: Запуск первоначального анализа ---
const startInitialAnalysis = async () => {
  if (!props.field) return;
  resetAnalysisState();
  analysisState.value = 'pending_initial';
  try {
    const response = await analysisService.startFastAnalysis(props.field.id, 14); // Ищем за 14 дней
    currentAnalysisTaskId.value = response.data.task_id;
  } catch (error) {
    console.error("Ошибка сети при запуске анализа:", error);
    analysisError.value = "Ошибка сети при запуске анализа. Проверьте консоль.";
    analysisState.value = 'error';
  }
};

// --- Этап 2: Запуск расширенного анализа ---
const startExtendedAnalysis = async () => {
  if (!props.field) return;
  analysisState.value = 'pending_extended';
  try {
    // Используем тот же эндпоинт, но с другим параметром
    const response = await analysisService.startFastAnalysis(props.field.id, 90); // Ищем за 90 дней
    currentAnalysisTaskId.value = response.data.task_id;
  } catch (error) {
    console.error("Ошибка сети при запуске расширенного анализа:", error);
    analysisError.value = "Ошибка сети при запуске расширенного анализа. Проверьте консоль.";
    analysisState.value = 'error';
  }
};

// --- Обработка сообщений от WebSocket ---
watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage || !currentAnalysisTaskId.value || newMessage.task_id !== currentAnalysisTaskId.value) {
    return;
  }

  if (newMessage.status === 'SUCCESS') {
    const result = newMessage.result;
    if (result.status === 'found') {
      analysisResult.value = result;
      analysisState.value = 'success';
    } else if (result.status === 'not_found') {
      if (analysisState.value === 'pending_extended') {
        analysisError.value = "К сожалению, даже за 3 месяца подходящих снимков не найдено.";
        analysisState.value = 'error';
      } else {
        analysisState.value = 'confirm_extended';
      }
    }
  } else { // status === 'FAILED'
    analysisError.value = newMessage.result?.error || 'Произошла неизвестная ошибка в воркере.';
    analysisState.value = 'error';
  }
  currentAnalysisTaskId.value = null;
});

// --- Вспомогательные функции ---
const handleClose = () => {
  emit('update:open', false);
  resetAnalysisState();
};

const formatDate = (isoString) => {
  if (!isoString) return '';
  return new Date(isoString).toLocaleDateString('ru-RU', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  });
};
</script>

<template>
  <Dialog :open="open" @update:open="handleClose">
    <DialogContent class="max-w-4xl h-[90vh] flex flex-col">
      <DialogHeader>
        <DialogTitle class="text-2xl">{{ field.name }}</DialogTitle>
        <DialogDescription>
          {{ field.area_hectares.toFixed(2) }} га.
        </DialogDescription>
      </DialogHeader>

      <div class="flex-grow overflow-y-auto pr-4">
        <Accordion type="single" collapsible class="w-full" default-value="'item-1'">
          <AccordionItem value="item-1">
            <AccordionTrigger>Быстрый анализ</AccordionTrigger>
            <AccordionContent class="space-y-4">
              
              <!-- Состояние 1: Кнопка запуска по умолчанию -->
              <Button v-if="analysisState === 'idle'" @click="startInitialAnalysis">
                Запустить новый анализ
              </Button>

              <!-- Состояние 2: Загрузка -->
              <div v-if="analysisState === 'pending_initial' || analysisState === 'pending_extended'" class="flex items-center space-x-2 text-muted-foreground">
                <Icon icon="svg-spinners:3-dots-bounce" class="h-5 w-5" />
                <span>{{ analysisState === 'pending_initial' ? 'Ищем свежий снимок (14 дней)...' : 'Ищем снимок за 3 месяца...' }}</span>
              </div>

              <!-- Состояние 3: Предложение продолжить поиск -->
              <div v-if="analysisState === 'confirm_extended'" class="p-4 border rounded-lg bg-amber-500/10 space-y-3">
                <p class="text-amber-700 dark:text-amber-400 font-medium">Свежие снимки (за 14 дней) не найдены.</p>
                <p class="text-sm text-muted-foreground">Продолжить поиск снимков за последние 3 месяца?</p>
                <div class="flex gap-4">
                  <Button @click="startExtendedAnalysis">Продолжить</Button>
                  <Button variant="ghost" @click="resetAnalysisState">Отмена</Button>
                </div>
              </div>

              <!-- Состояние 4: Успешный результат -->
              <div v-if="analysisState === 'success' && analysisResult">
                <div class="mt-4 p-4 border rounded-lg bg-secondary/50">
                  <h4 class="font-semibold text-lg mb-2">Анализ завершен</h4>
                  <div class="flex gap-4 items-start">
                    <img :src="analysisResult.image_thumbnail" alt="Спутниковый снимок" class="w-32 h-32 rounded-md object-cover"/>
                    <div class="space-y-2 text-sm">
                      <p><strong>Средний NDVI:</strong> <span class="font-mono text-lg text-primary">{{ analysisResult.average_ndvi }}</span></p>
                      <p><strong>Дата снимка:</strong> {{ formatDate(analysisResult.image_date) }}</p>
                      <p><strong>Облачность:</strong> {{ Number(analysisResult.cloud_cover).toFixed(2) }}%</p>
                    </div>
                  </div>
                </div>
                <Button @click="startInitialAnalysis" variant="outline" class="mt-4">
                  Провести анализ заново
                </Button>
              </div>

              <!-- Состояние 5: Ошибка -->
              <p v-if="analysisState === 'error'" class="text-sm text-destructive mt-2">{{ analysisError }}</p>

            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-2">
            <AccordionTrigger>История анализов</AccordionTrigger>
            <AccordionContent>
              <p class="text-muted-foreground">Здесь будет таблица со всеми предыдущими анализами для этого поля.</p>
            </AccordionContent>
          </AccordionItem>

          <AccordionItem value="item-3">
            <AccordionTrigger>Настройки</AccordionTrigger>
            <AccordionContent>
              <p class="text-muted-foreground">Здесь можно будет переименовать или удалить поле.</p>
            </AccordionContent>
          </AccordionItem>
        </Accordion>
      </div>

      <div class="flex-shrink-0 h-1/2 mt-4 rounded-lg overflow-hidden border">
        <MapComponent :key="field.id" :fields="[field]" :selected-field-id="field.id" :read-only="true"/>
      </div>
    </DialogContent>
  </Dialog>
</template>