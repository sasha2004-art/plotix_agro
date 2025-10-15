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
import Badge from '@/components/ui/Badge.vue';
import MapComponent from '@/components/MapComponent.vue';
import analysisService from '@/services/analysisService';
import fieldService from '@/services/fieldService';
import websocketService from '@/services/websocketService';

const props = defineProps({
  field: { type: Object, required: true },
  open: { type: Boolean, required: true },
});

const emit = defineEmits(['update:open']);

// --- Состояния ---
const analysisState = ref('idle');
const analysisResult = ref(null);
const analysisError = ref(null);
const currentAnalysisTaskId = ref(null);
const analysisHistory = ref([]);
const isHistoryLoading = ref(false);
const activeAccordionItem = ref('item-1');
const activeMapLayers = ref([]); // <-- НОВОЕ СОСТОЯНИЕ ДЛЯ СЛОЕВ КАРТЫ

// --- Функции ---
const resetAnalysisState = (keepResult = false) => {
  analysisState.value = keepResult ? 'success' : 'idle';
  currentAnalysisTaskId.value = null;
  analysisError.value = null;
  if (!keepResult) {
    analysisResult.value = null;
    activeMapLayers.value = []; // <-- Сбрасываем слои карты
  }
};

const formatDate = (isoString) => {
  if (!isoString) return 'В процессе...';
  const date = new Date(isoString);
  return date.toLocaleString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: Intl.DateTimeFormat().resolvedOptions().timeZone,
  });
};

const fetchHistory = async () => {
  if (!props.field?.id) return;
  isHistoryLoading.value = true;
  try {
    const response = await fieldService.getAnalysisHistory(props.field.id);
    analysisHistory.value = response.data;
  } catch (error) {
    console.error("Не удалось загрузить историю анализов:", error);
  } finally {
    isHistoryLoading.value = false;
  }
};

const startInitialAnalysis = async () => {
  if (!props.field) return;
  resetAnalysisState();
  analysisState.value = 'pending_initial';
  try {
    const response = await analysisService.startFastAnalysis(props.field.id, 14);
    currentAnalysisTaskId.value = response.data.task_id;
  } catch (error) {
    console.error("Ошибка сети при запуске анализа:", error);
    analysisError.value = "Ошибка сети при запуске анализа.";
    analysisState.value = 'error';
  }
};

const startExtendedAnalysis = async () => {
  if (!props.field) return;
  analysisState.value = 'pending_extended';
  try {
    const response = await analysisService.startFastAnalysis(props.field.id, 90);
    currentAnalysisTaskId.value = response.data.task_id;
  } catch (error) {
    console.error("Ошибка сети при запуске расширенного анализа:", error);
    analysisError.value = "Ошибка сети при запуске расширенного анализа.";
    analysisState.value = 'error';
  }
};

// --- Watchers ---
watch(() => props.open, (isOpen) => {
  if (isOpen) {
    resetAnalysisState();
    fetchHistory();
    activeAccordionItem.value = 'item-1';
  }
});

watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage) return;

  if (newMessage.field_id === props.field?.id) {
    fetchHistory();
  }
  
  if (!currentAnalysisTaskId.value || newMessage.task_id !== currentAnalysisTaskId.value) return;

  if (newMessage.status === 'SUCCESS') {
    const result = newMessage.result;
    if (result.status === 'found') {
      analysisResult.value = result;
      analysisState.value = 'success';
      // <-- ОБНОВЛЯЕМ СЛОЙ КАРТЫ ПРИ УСПЕХЕ
      activeMapLayers.value = [{
        id: `analysis-layer-${newMessage.task_id}`,
        type: 'image',
        url: result.image_thumbnail,
        geometry: props.field.geometry,
      }];
    } else if (result.status === 'not_found') {
      if (analysisState.value === 'pending_extended') {
        analysisError.value = "К сожалению, даже за 3 месяца подходящих снимков не найдено.";
        analysisState.value = 'error';
      } else {
        analysisState.value = 'confirm_extended';
      }
    }
  } else {
    analysisError.value = newMessage.result?.error || 'Произошла ошибка в воркере.';
    analysisState.value = 'error';
  }
});

// --- Обработчики UI ---
const handleClose = () => {
  emit('update:open', false);
};

const showHistoryResult = (historyItem) => {
  if (historyItem.status === 'SUCCESS' && historyItem.result_data?.status === 'found') {
    resetAnalysisState(true); 
    analysisResult.value = historyItem.result_data;
    // <-- ОБНОВЛЯЕМ СЛОЙ КАРТЫ ПРИ ПРОСМОТРЕ ИСТОРИИ
    activeMapLayers.value = [{
      id: `analysis-layer-${historyItem.id}`,
      type: 'image',
      url: historyItem.result_data.image_thumbnail,
      geometry: props.field.geometry,
    }];
    activeAccordionItem.value = 'item-1';
  }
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
        <Accordion type="single" collapsible class="w-full" v-model="activeAccordionItem">
          
          <AccordionItem value="item-1">
            <AccordionTrigger>Быстрый анализ</AccordionTrigger>
            <AccordionContent class="space-y-4">
              
              <div v-if="analysisState === 'idle'">
                <Button @click="startInitialAnalysis">Запустить новый анализ</Button>
              </div>

              <div v-if="analysisState === 'pending_initial' || analysisState === 'pending_extended'" class="flex items-center space-x-2 text-muted-foreground">
                <Icon icon="svg-spinners:3-dots-bounce" class="h-5 w-5" />
                <span>{{ analysisState === 'pending_initial' ? 'Ищем свежий снимок (14 дней)...' : 'Ищем снимок за 3 месяца...' }}</span>
              </div>

              <div v-if="analysisState === 'confirm_extended'" class="p-4 border rounded-lg bg-amber-500/10 space-y-3">
                <p class="text-amber-700 dark:text-amber-400 font-medium">Свежие снимки (за 14 дней) не найдены.</p>
                <p class="text-sm text-muted-foreground">Продолжить поиск снимков за последние 3 месяца?</p>
                <div class="flex gap-4">
                  <Button @click="startExtendedAnalysis">Продолжить</Button>
                  <Button variant="ghost" @click="resetAnalysisState()">Отмена</Button>
                </div>
              </div>

              <div v-if="analysisState === 'success' && analysisResult">
                <div class="mt-4 p-4 border rounded-lg bg-secondary/50">
                  <h4 class="font-semibold text-lg mb-2">Результат анализа</h4>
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

              <p v-if="analysisState === 'error'" class="text-sm text-destructive mt-2">{{ analysisError }}</p>

            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-2">
            <AccordionTrigger>История анализов</AccordionTrigger>
            <AccordionContent>
              
              <div v-if="isHistoryLoading" class="text-muted-foreground flex items-center space-x-2">
                <Icon icon="svg-spinners:3-dots-bounce" class="h-5 w-5" />
                <span>Загрузка истории...</span>
              </div>
              
              <div v-else-if="!analysisHistory.length" class="text-muted-foreground p-4 text-center border-2 border-dashed rounded-lg">
                История анализов для этого поля пуста.
              </div>
              
              <div v-else class="space-y-3">
                <div 
                  v-for="item in analysisHistory" 
                  :key="item.id" 
                  class="p-3 border rounded-md flex justify-between items-center transition-colors hover:bg-secondary/50"
                >
                  <div>
                    <p class="font-medium">
                      {{ item.analysis_type === 'FAST' ? 'Быстрый анализ' : 'Детальный анализ' }}
                    </p>
                    <p class="text-sm text-muted-foreground">Запущен: {{ formatDate(item.created_at) }}</p>
                  </div>
                  <div class="flex items-center gap-4">
                     <Badge :variant="item.status === 'SUCCESS' ? 'default' : (item.status === 'PENDING' || item.status === 'PROCESSING' ? 'secondary' : 'destructive')">
                       {{ item.status }}
                     </Badge>
                     <Button 
                       v-if="item.status === 'SUCCESS' && item.result_data?.status === 'found'" 
                       @click="showHistoryResult(item)"
                       variant="outline"
                       size="sm"
                     >
                       Посмотреть результат
                     </Button>
                  </div>
                </div>
              </div>

            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-3">
            <AccordionTrigger>Настройки</AccordionTrigger>
            <AccordionContent>
              <p class="text-muted-foreground">
                Здесь можно будет переименовать или удалить поле.
              </p>
            </AccordionContent>
          </AccordionItem>
        </Accordion>
      </div>

      <div class="flex-shrink-0 h-1/2 mt-4 rounded-lg overflow-hidden border">
        <!-- V-BIND ДЛЯ ПЕРЕДАЧИ СЛОЕВ НА КАРТУ -->
        <MapComponent 
          :key="field.id" 
          :fields="[field]" 
          :selected-field-id="field.id" 
          :read-only="true"
          :active-layers="activeMapLayers"
        />
      </div>
    </DialogContent>
  </Dialog>
</template>
