<script setup>
import { ref, watch, computed } from 'vue';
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
import Badge from '@/components/ui/Badge.vue';
import MapComponent from '@/components/MapComponent.vue';
import HistogramChart from '@/components/HistogramChart.vue'; // <-- Импорт компонента графика
import analysisService from '@/services/analysisService';
import fieldService from '@/services/fieldService';
import websocketService from '@/services/websocketService';

const props = defineProps({
  field: { type: Object, required: true },
  open: { type: Boolean, required: true },
});

const emit = defineEmits(['update:open', 'analysis-complete']); // <-- Добавляем emit

// --- Состояния ---
const detailedAnalysisState = ref('idle'); // 'idle', 'pending', 'success', 'error'
const detailedAnalysisResult = ref(null);
const detailedAnalysisError = ref(null);
const currentDetailedTaskId = ref(null);
const analysisHistory = ref([]);
const isHistoryLoading = ref(false);
const activeAccordionItem = ref('item-detailed');
const activeChart = ref('ndvi'); // ndvi, evi, ndwi, vari

// --- НОВЫЙ БЛОК: ОПИСАНИЯ МЕТРИК ДЛЯ ПОДСКАЗОК ---
const metrics = ref([
  { id: 'ndvi', label: 'NDVI', description: 'NDVI (Индекс вегетации): Оценивает здоровье и густоту растительности. Высокие значения указывают на здоровые растения.' },
  { id: 'evi', label: 'EVI', description: 'EVI (Улучшенный индекс вегетации): Похож на NDVI, но более чувствителен к изменениям в густой листве и менее подвержен атмосферным искажениям.' },
  { id: 'ndwi', label: 'NDWI', description: 'NDWI (Индекс влажности): Определяет содержание воды в растениях. Помогает выявить стресс от засухи или переувлажнение.' },
  { id: 'vari', label: 'VARI', description: 'VARI (Видимый индекс): Оценивает "зеленость" растительности в видимом спектре, устойчив к атмосферным помехам.' }
]);

// --- Вычисляемые свойства ---
const statusInfo = computed(() => {
  const status = detailedAnalysisResult.value?.health_status;
  switch (status) {
    case 'GOOD':
      return { text: 'Здоровое', variant: 'default', class: 'bg-green-600 hover:bg-green-700' };
    case 'NEEDS_ATTENTION':
      return { text: 'Требует внимания', variant: 'default', class: 'bg-yellow-500 hover:bg-yellow-600' };
    case 'POOR':
      return { text: 'Критическое', variant: 'destructive' };
    default:
      return { text: 'Нет данных', variant: 'secondary' };
  }
});

const cropLabel = computed(() => {
  const crop = props.field?.crop?.trim();
  return crop ? crop : 'Культура не указана';
});

const modelProbabilities = computed(() => {
  const probabilities = detailedAnalysisResult.value?.health_model?.probabilities;
  if (!probabilities) {
    return null;
  }
  return Object.entries(probabilities).map(([label, probability]) => ({
    label,
    value: Number(probability),
  }));
});

const chartData = computed(() => {
  return detailedAnalysisResult.value?.charts?.[`${activeChart.value}_histogram`] || [];
});

const chartConfig = computed(() => {
  switch (activeChart.value) {
    case 'ndvi': return { label: 'NDVI', color: '#16a34a' }; // green-600
    case 'evi': return { label: 'EVI', color: '#65a30d' };  // lime-600
    case 'ndwi': return { label: 'NDWI', color: '#0284c7' }; // sky-600
    case 'vari': return { label: 'VARI', color: '#ca8a04' }; // yellow-600
    default: return { label: 'Данные', color: '#cccccc' };
  }
});

// --- Функции ---
const resetDetailedAnalysisState = () => {
  detailedAnalysisState.value = 'idle';
  detailedAnalysisResult.value = null;
  detailedAnalysisError.value = null;
  currentDetailedTaskId.value = null;
};

const formatDate = (isoString) => {
  if (!isoString) return '...';
  return new Date(isoString).toLocaleString('ru-RU');
};

const fetchHistory = async () => {
  if (!props.field?.id) return;
  isHistoryLoading.value = true;
  try {
    analysisHistory.value = (await fieldService.getAnalysisHistory(props.field.id)).data;
  } catch (error) {
    console.error("Не удалось загрузить историю анализов:", error);
  } finally {
    isHistoryLoading.value = false;
  }
};

const startDetailedAnalysis = async () => {
  if (!props.field) return;
  resetDetailedAnalysisState();
  detailedAnalysisState.value = 'pending';
  try {
    const response = await analysisService.startDetailedAnalysis(props.field.id);
    currentDetailedTaskId.value = response.data.task_id;
  } catch (error) {
    detailedAnalysisError.value = "Ошибка сети при запуске анализа.";
    detailedAnalysisState.value = 'error';
  }
};

// --- Watchers ---
watch(() => props.open, (isOpen) => {
  if (isOpen) {
    resetDetailedAnalysisState();
    fetchHistory();
    activeAccordionItem.value = 'item-detailed';
  }
});

watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage) return;
  
  if (newMessage.event === "detailed_analysis_complete" && newMessage.task_id === currentDetailedTaskId.value) {
    if (newMessage.status === 'SUCCESS') {
      detailedAnalysisResult.value = newMessage.result;
      detailedAnalysisState.value = 'success';
      fetchHistory(); // Обновляем историю
      emit('analysis-complete'); // Сообщаем родителю, что надо обновить список полей
    } else {
      detailedAnalysisError.value = newMessage.result?.error || 'Произошла ошибка в воркере.';
      detailedAnalysisState.value = 'error';
    }
  } else if (newMessage.field_id === props.field?.id) {
      fetchHistory(); // Обновляем историю, если пришел апдейт по этому полю
  }
});

</script>

<template>
  <Dialog :open="open" @update:open="$emit('update:open', $event)">
    <DialogContent class="max-w-4xl h-[90vh] flex flex-col">
      <DialogHeader>
        <DialogTitle class="text-2xl">{{ field.name }}</DialogTitle>
        <DialogDescription>
          {{ field.area_hectares.toFixed(2) }} га · {{ cropLabel }}
        </DialogDescription>
      </DialogHeader>

      <div class="flex-grow overflow-y-auto pr-4 space-y-4">
        <Accordion type="single" collapsible class="w-full" v-model="activeAccordionItem">
          
          <AccordionItem value="item-detailed">
            <AccordionTrigger class="text-lg">Детальный AI-анализ</AccordionTrigger>
            <AccordionContent class="space-y-4 pt-4">
              
              <div v-if="detailedAnalysisState === 'idle'">
                <Button @click="startDetailedAnalysis">Запустить детальный анализ</Button>
              </div>

              <div v-if="detailedAnalysisState === 'pending'" class="flex items-center space-x-2 text-muted-foreground">
                <Icon icon="svg-spinners:3-dots-bounce" class="h-5 w-5" />
                <span>Выполняется комплексный анализ... Это может занять несколько минут.</span>
              </div>
              
              <div v-if="detailedAnalysisState === 'error'" class="p-4 border rounded-lg bg-destructive/10 text-destructive">
                <p class="font-medium">Ошибка анализа</p>
                <p class="text-sm">{{ detailedAnalysisError }}</p>
              </div>

              <div v-if="detailedAnalysisState === 'success' && detailedAnalysisResult" class="space-y-6">
                <!-- --- ОБНОВЛЕННЫЙ БЛОК ДЛЯ МИНИАТЮРЫ --- -->
                <!-- <div v-if="detailedAnalysisResult.source_image?.thumbnail_base64 || detailedAnalysisResult.source_image?.thumbnail_url" class="border rounded-lg p-4">
                    <h4 class="font-semibold text-primary mb-2">Снимок, использованный для анализа</h4>
                    <p class="text-sm text-muted-foreground mb-3">
                        Дата съемки: {{ formatDate(detailedAnalysisResult.source_image.datetime) }}. 
                        Облачность: {{ detailedAnalysisResult.source_image.cloud_cover }}%.
                    </p>
                    <img 
                        :src="detailedAnalysisResult.source_image.thumbnail_base64 || detailedAnalysisResult.source_image.thumbnail_url" 
                        alt="Satellite image used for analysis"
                        class="rounded-md border"
                    />
                    <p class="text-xs text-muted-foreground mt-2">Это изображение может отличаться от карты-подложки, так как оно является самым актуальным на момент анализа.</p>
                </div> -->
                <!-- --- КОНЕЦ ОБНОВЛЕННОГО БЛОКА --- -->

                <!-- Блок "Сводка Анализа" -->
                <div class="p-4 border rounded-lg bg-card">
                  <h3 class="text-xl font-semibold mb-3">Сводка Анализа</h3>
                  <div class="flex items-center gap-4 mb-4">
                    <span class="font-medium">Общее состояние:</span>
                    <Badge :variant="statusInfo.variant" :class="statusInfo.class" class="text-base px-4 py-1">
                      {{ statusInfo.text }}
                    </Badge>
                  </div>
                  <div class="space-y-4">
                    <div>
                      <h4 class="font-semibold text-primary mb-1">Выводы:</h4>
                      <p class="text-muted-foreground">{{ detailedAnalysisResult.interpretation.summary }}</p>
                    </div>
                    <div v-if="modelProbabilities" class="space-y-1">
                      <h4 class="font-semibold text-primary">Вероятности модели:</h4>
                      <ul class="text-sm text-muted-foreground space-y-0.5">
                        <li v-for="item in modelProbabilities" :key="item.label">
                          {{ item.label }} — {{ (item.value * 100).toFixed(1) }}%
                        </li>
                      </ul>
                    </div>
                    <div>
                      <h4 class="font-semibold text-primary mb-2">Рекомендации:</h4>
                      <ul class="list-disc list-inside space-y-1 text-muted-foreground">
                        <li v-for="(rec, index) in detailedAnalysisResult.interpretation.recommendations" :key="index">
                          {{ rec }}
                        </li>
                      </ul>
                    </div>
                  </div>
                </div>
                <Button @click="startDetailedAnalysis" variant="outline">Провести анализ заново</Button>
              </div>

            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-charts" v-if="detailedAnalysisState === 'success' && detailedAnalysisResult">
            <AccordionTrigger class="text-lg">Детальная статистика</AccordionTrigger>
            <AccordionContent class="pt-4 space-y-4">
              <!-- --- ИЗМЕНЕННЫЙ БЛОК С КНОПКАМИ И ПОДСКАЗКАМИ --- -->
              <div class="flex gap-2">
                <div v-for="metric in metrics" :key="metric.id" class="relative group">
                  <Button
                    :variant="activeChart === metric.id ? 'default' : 'outline'"
                    @click="activeChart = metric.id"
                  >
                    {{ metric.label }}
                  </Button>
                  <div class="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 w-64 p-3 bg-card border rounded-lg shadow-lg text-sm text-foreground opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                    {{ metric.description }}
                  </div>
                </div>
              </div>
              <!-- --- КОНЕЦ ИЗМЕНЕННОГО БЛОКА --- -->
              <HistogramChart 
                :key="activeChart"
                :histogram-data="chartData" 
                :label="chartConfig.label"
                :color="chartConfig.color"
              />
            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-history">
            <AccordionTrigger class="text-lg">История анализов</AccordionTrigger>
            <AccordionContent class="pt-4">
              <!-- Реализация истории -->
              <div v-if="isHistoryLoading" class="text-muted-foreground">Загрузка...</div>
              <div v-else class="space-y-2">
                <div v-for="item in analysisHistory" :key="item.id" class="p-3 border rounded-md">
                   <p class="font-medium">{{ item.analysis_type === 'FAST' ? 'Быстрый' : 'Детальный' }} анализ от {{ formatDate(item.created_at) }}</p>
                   <p>Статус: {{ item.status }}</p>
                </div>
              </div>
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