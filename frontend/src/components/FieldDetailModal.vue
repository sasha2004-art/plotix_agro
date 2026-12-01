<script setup>
import { ref, watch, computed, onUnmounted } from 'vue';
import { Icon } from '@iconify/vue';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import Accordion from '@/components/ui/Accordion.vue';
import AccordionContent from '@/components/ui/AccordionContent.vue';
import AccordionItem from '@/components/ui/AccordionItem.vue';
import AccordionTrigger from '@/components/ui/AccordionTrigger.vue';
import Button from '@/components/ui/Button.vue';
import Badge from '@/components/ui/Badge.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';
import MapComponent from '@/components/MapComponent.vue';
import HistogramChart from '@/components/HistogramChart.vue'; // <-- Импорт компонента графика
import analysisService from '@/services/analysisService';
import fieldService from '@/services/fieldService';
import websocketService from '@/services/websocketService';
import { cropOptions } from '@/lib/crops';

const props = defineProps({
  field: { type: Object, required: true },
  open: { type: Boolean, required: true },
  initialTaskId: { type: String, default: null },
});

const emit = defineEmits(['update:open', 'analysis-complete', 'field-updated', 'field-deleted', 'analysis-started']); // <-- Добавляем emit

// --- Состояния ---
const detailedAnalysisState = ref('idle'); // 'idle', 'pending', 'success', 'error'
const detailedAnalysisResult = ref(null);
const detailedAnalysisError = ref(null);
const currentDetailedTaskId = ref(null);
const analysisHistory = ref([]);
const isHistoryLoading = ref(false);
const activeAccordionItem = ref('item-detailed');
const activeChart = ref('ndvi'); // ndvi, evi, ndwi, vari
const currentAnalysisMeta = ref(null);
const pendingHistorySelectionId = ref(null);
const editableName = ref('');
const editableCrop = ref('');
const isUpdating = ref(false);
const updateError = ref(null);
const isDeleteConfirmOpen = ref(false);
const isDeleting = ref(false);
const deleteError = ref(null);
const analysisDate = ref('');
const todayIso = new Date().toISOString().slice(0, 10);
let analysisPollTimer = null;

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

const isViewingHistorical = computed(() => currentAnalysisMeta.value?.source === 'history');

const originalName = computed(() => props.field?.name?.trim() ?? '');
const originalCrop = computed(() => props.field?.crop?.trim() ?? '');
const hasSettingsChanges = computed(() => {
  const nextName = editableName.value.trim();
  const nextCrop = editableCrop.value.trim();
  return nextName !== originalName.value || nextCrop !== originalCrop.value;
});
const isUpdateDisabled = computed(() => {
  if (isUpdating.value) return true;
  if (!editableName.value.trim()) return true;
  return !hasSettingsChanges.value;
});

// --- Функции ---
const stopAnalysisPolling = () => {
  if (analysisPollTimer) {
    clearInterval(analysisPollTimer);
    analysisPollTimer = null;
  }
};

const handleAnalysisSuccess = (result, taskId) => {
  if (currentDetailedTaskId.value !== taskId) return;
  pendingHistorySelectionId.value = null;
  applyAnalysisResult(result, {
    id: taskId,
    createdAt: null,
    analysis_type: 'DETAILED',
    status: 'SUCCESS',
    source: 'latest'
  });
  currentDetailedTaskId.value = null;
  stopAnalysisPolling();
  fetchHistory();
  emit('analysis-complete');
};

const startAnalysisPolling = (taskId) => {
  stopAnalysisPolling();
  if (!taskId || !props.field?.id) return;
  analysisPollTimer = setInterval(async () => {
    if (!currentDetailedTaskId.value || currentDetailedTaskId.value !== taskId) {
      stopAnalysisPolling();
      return;
    }
    try {
      const response = await fieldService.getAnalysisHistory(props.field.id);
      const history = Array.isArray(response.data) ? response.data : [];
      analysisHistory.value = history;
      const matched = history.find((item) => item.id === taskId);
      if (matched && matched.status === 'SUCCESS' && matched.result_data) {
        handleAnalysisSuccess(matched.result_data, taskId);
      } else if (matched && matched.status === 'FAILED') {
        detailedAnalysisError.value = matched.result_data?.error || 'Произошла ошибка в воркере.';
        detailedAnalysisState.value = 'error';
        currentDetailedTaskId.value = null;
        stopAnalysisPolling();
      }
    } catch (error) {
      // сетевые ошибки игнорируем, попробуем на следующем тике
    }
  }, 2000);
};

const resetDetailedAnalysisState = () => {
  detailedAnalysisState.value = 'idle';
  detailedAnalysisResult.value = null;
  detailedAnalysisError.value = null;
  currentDetailedTaskId.value = null;
  currentAnalysisMeta.value = null;
  pendingHistorySelectionId.value = null;
  stopAnalysisPolling();
};

const formatDate = (isoString) => {
  if (!isoString) return '...';
  return new Date(isoString).toLocaleString('ru-RU');
};

const applyAnalysisResult = (result, meta) => {
  if (!result) {
    detailedAnalysisError.value = 'Нет данных для отображения.';
    detailedAnalysisState.value = 'error';
    currentAnalysisMeta.value = null;
    return;
  }

  detailedAnalysisResult.value = result;
  detailedAnalysisState.value = 'success';
  detailedAnalysisError.value = null;
  currentAnalysisMeta.value = meta;
};

const viewAnalysisFromHistory = (entry) => {
  if (!entry || entry.status !== 'SUCCESS' || !entry.result_data) {
    return;
  }

  pendingHistorySelectionId.value = null;
  applyAnalysisResult(entry.result_data, {
    id: entry.id,
    createdAt: entry.created_at,
    analysis_type: entry.analysis_type,
    status: entry.status,
    source: 'history'
  });
  activeAccordionItem.value = 'item-detailed';
};

const isCurrentAnalysis = (analysisId) => currentAnalysisMeta.value?.id === analysisId;
const getAnalysisTypeLabel = (type) => (type === 'FAST' ? 'Быстрый' : 'Детальный');

const fetchHistory = async () => {
  if (!props.field?.id) return;
  isHistoryLoading.value = true;
  try {
    const response = await fieldService.getAnalysisHistory(props.field.id);
    const history = Array.isArray(response.data) ? response.data : [];
    analysisHistory.value = history;

    if (pendingHistorySelectionId.value) {
      const matched = history.find((item) => item.id === pendingHistorySelectionId.value);
      if (matched && matched.status === 'SUCCESS' && matched.result_data) {
        applyAnalysisResult(matched.result_data, {
          id: matched.id,
          createdAt: matched.created_at,
          analysis_type: matched.analysis_type,
          status: matched.status,
          source: 'latest'
        });
      }
      pendingHistorySelectionId.value = null;
    }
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
    const response = await analysisService.startDetailedAnalysis(props.field.id, analysisDate.value || undefined);
    currentDetailedTaskId.value = response.data.task_id;
    emit('analysis-started', { fieldId: props.field.id, taskId: response.data.task_id });
  } catch (error) {
    detailedAnalysisError.value = "Ошибка сети при запуске анализа.";
    detailedAnalysisState.value = 'error';
  }
};

const handleUpdateField = async () => {
  if (!props.field?.id) return;
  if (!editableName.value.trim()) {
    updateError.value = 'Название поля не может быть пустым.';
    return;
  }

  if (!hasSettingsChanges.value) {
    updateError.value = 'Нет изменений для сохранения.';
    return;
  }

  isUpdating.value = true;
  updateError.value = null;
  try {
    await fieldService.updateField(props.field.id, {
      name: editableName.value.trim(),
      crop: editableCrop.value.trim() || null,
    });
    emit('field-updated');
  } catch (error) {
    console.error("Ошибка при обновлении поля:", error);
    updateError.value = 'Не удалось сохранить изменения.';
  } finally {
    isUpdating.value = false;
  }
};

const openDeleteConfirmation = () => {
  deleteError.value = null;
  isDeleteConfirmOpen.value = true;
};

const handleDeleteField = async () => {
  if (!props.field?.id) return;
  isDeleting.value = true;
  deleteError.value = null;
  try {
    await fieldService.deleteField(props.field.id);
    emit('field-deleted');
    isDeleteConfirmOpen.value = false;
    emit('update:open', false);
  } catch (error) {
    console.error("Ошибка при удалении поля:", error);
    deleteError.value = 'Не удалось удалить поле. Попробуйте позже.';
  } finally {
    isDeleting.value = false;
  }
};

// --- Watchers ---
watch(() => props.open, (isOpen) => {
  if (isOpen) {
    resetDetailedAnalysisState();
    if (props.initialTaskId) {
      detailedAnalysisState.value = 'pending';
      currentDetailedTaskId.value = props.initialTaskId;
    }
    fetchHistory();
    activeAccordionItem.value = 'item-detailed';
    editableName.value = props.field?.name ?? '';
    editableCrop.value = props.field?.crop ?? '';
    updateError.value = null;
    deleteError.value = null;
    isDeleteConfirmOpen.value = false;
  } else {
    resetDetailedAnalysisState();
    isDeleteConfirmOpen.value = false;
    isUpdating.value = false;
    isDeleting.value = false;
    analysisHistory.value = [];
    isHistoryLoading.value = false;
  }
});

watch(() => props.field, (field) => {
  if (!field || !props.open) return;
  editableName.value = field.name ?? '';
  editableCrop.value = field.crop ?? '';
}, { deep: false });

watch([editableName, editableCrop], () => {
  if (updateError.value) {
    updateError.value = null;
  }
});

watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage) return;
  
  if (newMessage.event === "detailed_analysis_complete" && newMessage.task_id === currentDetailedTaskId.value) {
    if (newMessage.status === 'SUCCESS') {
      handleAnalysisSuccess(newMessage.result, newMessage.task_id);
    } else {
      detailedAnalysisError.value = newMessage.result?.error || 'Произошла ошибка в воркере.';
      detailedAnalysisState.value = 'error';
      currentAnalysisMeta.value = null;
      currentDetailedTaskId.value = null;
    }
  } else if (newMessage.field_id === props.field?.id) {
      fetchHistory(); // Обновляем историю, если пришел апдейт по этому полю
  }
});

watch(currentDetailedTaskId, (id) => {
  if (id) startAnalysisPolling(id);
  else stopAnalysisPolling();
});

onUnmounted(() => {
  stopAnalysisPolling();
});

</script>

<template>
  <Dialog :open="open" @update:open="$emit('update:open', $event)">
    <DialogContent class="max-w-4xl w-[95vw] sm:w-full h-[90vh] flex flex-col">
      <DialogHeader>
        <DialogTitle class="text-xl sm:text-2xl">{{ field.name }}</DialogTitle>
        <DialogDescription>
          {{ field.area_hectares.toFixed(2) }} га · {{ cropLabel }}
        </DialogDescription>
      </DialogHeader>

      <div class="flex-grow overflow-y-auto pr-2 sm:pr-4 space-y-4">
        <Accordion type="single" collapsible class="w-full" v-model="activeAccordionItem">
          
          <AccordionItem value="item-detailed">
            <AccordionTrigger class="text-base sm:text-lg">Детальный AI-анализ</AccordionTrigger>
            <AccordionContent class="space-y-4 pt-4">
              
              <div v-if="detailedAnalysisState === 'idle'" class="space-y-3">
                <div class="max-w-xs">
                  <Label for="analysisDate" class="text-sm">Дата снимка (необязательно)</Label>
                  <Input id="analysisDate" v-model="analysisDate" type="date" :max="todayIso" class="mt-1" />
                  <p class="text-xs text-muted-foreground mt-1">
                    Если не указать — возьмётся самый свежий снимок. ИИ учтёт сезон и дату.
                  </p>
                </div>
                <Button @click="startDetailedAnalysis">Запустить детальный анализ</Button>
              </div>

              <div v-if="detailedAnalysisState === 'pending'" class="flex items-center space-x-2 text-muted-foreground">
                <Icon icon="svg-spinners:3-dots-bounce" class="h-5 w-5" />
                <span>Выполняется анализ...</span>
              </div>
              
              <div v-if="detailedAnalysisState === 'error'" class="p-4 border rounded-lg bg-destructive/10 text-destructive">
                <p class="font-medium">Ошибка анализа</p>
                <p class="text-sm">{{ detailedAnalysisError }}</p>
              </div>

              <div v-if="detailedAnalysisState === 'success' && detailedAnalysisResult" class="space-y-6">
                <!-- Блок "Сводка Анализа" -->
                <div class="p-4 border rounded-lg bg-card">
                  <h3 class="text-lg sm:text-xl font-semibold mb-3">Сводка Анализа</h3>
                  <div
                    v-if="currentAnalysisMeta"
                    class="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-muted-foreground mb-4"
                  >
                    <span>{{ getAnalysisTypeLabel(currentAnalysisMeta.analysis_type) }} анализ</span>
                    <span v-if="currentAnalysisMeta.createdAt">
                      от {{ formatDate(currentAnalysisMeta.createdAt) }}
                    </span>
                    <Badge v-if="isViewingHistorical" variant="outline">Из истории</Badge>
                  </div>
                  <div
                    v-if="detailedAnalysisResult.source_image"
                    class="text-xs text-muted-foreground mb-3 space-y-0.5"
                  >
                    <p v-if="detailedAnalysisResult.source_image.datetime">
                      Снимок Sentinel-2: {{ formatDate(detailedAnalysisResult.source_image.datetime) }}
                      <span v-if="detailedAnalysisResult.source_image.cloud_cover != null">
                        · облачность {{ Number(detailedAnalysisResult.source_image.cloud_cover).toFixed(1) }}%
                      </span>
                    </p>
                    <p v-if="detailedAnalysisResult.source_image.note">{{ detailedAnalysisResult.source_image.note }}</p>
                  </div>
                  <div class="flex items-center gap-4 mb-4">
                    <span class="font-medium">Состояние:</span>
                    <Badge :variant="statusInfo.variant" :class="statusInfo.class" class="text-sm sm:text-base px-3 sm:px-4 py-1">
                      {{ statusInfo.text }}
                    </Badge>
                  </div>
                  <div class="space-y-4">
                    <div>
                      <h4 class="font-semibold text-primary mb-1">Выводы:</h4>
                      <p class="text-muted-foreground">{{ detailedAnalysisResult.interpretation.summary }}</p>
                    </div>

                    <!-- ================= НОВЫЙ БЛОК РЕКОМЕНДАЦИЙ ================= -->
                    <div>
                      <h4 class="font-semibold text-primary mb-2">Рекомендации:</h4>
                      <div class="space-y-4">
                        <div 
                          v-for="(rec, index) in detailedAnalysisResult.interpretation.detailed_recommendations" 
                          :key="index"
                          class="p-4 border rounded-lg bg-secondary/30"
                        >
                          <div class="flex flex-col sm:flex-row justify-between items-start gap-4">
                            <h5 class="text-base sm:text-lg font-semibold text-primary">{{ rec.product_name }}</h5>
                            <div class="text-left sm:text-right flex-shrink-0 w-full sm:w-auto">
                               <p class="text-sm text-muted-foreground">Примерная смета</p>
                               <p class="text-lg sm:text-xl font-bold text-green-600">
                                {{ new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB' }).format(rec.estimated_cost) }}
                               </p>
                            </div>
                          </div>

                          <div class="mt-3 space-y-3 text-sm">
                            <div>
                              <p class="font-medium text-primary">Технология применения:</p>
                              <p class="text-muted-foreground">{{ rec.application_method }}</p>
                            </div>
                             <div>
                              <p class="font-medium text-primary">Обоснование ИИ:</p>
                              <p class="text-muted-foreground">{{ rec.rationale }}</p>
                            </div>
                          </div>
                        </div>

                         <div v-if="!detailedAnalysisResult.interpretation.detailed_recommendations || detailedAnalysisResult.interpretation.detailed_recommendations.length === 0" class="text-muted-foreground">
                            Конкретных агрохимических решений не предложено.
                          </div>

                        <p class="text-xs text-muted-foreground pt-2">
                          * Представленные решения и расчеты являются примерными. Рекомендуется консультация со специалистом.
                        </p>
                      </div>
                    </div>
                    <!-- ================= КОНЕЦ НОВОГО БЛОКА ================= -->

                  </div>
                </div>
                <div class="flex flex-wrap items-end gap-3">
                  <div>
                    <Label for="analysisDateAgain" class="text-sm">Дата снимка для нового анализа</Label>
                    <Input id="analysisDateAgain" v-model="analysisDate" type="date" :max="todayIso" class="mt-1 w-44" />
                  </div>
                  <Button @click="startDetailedAnalysis" variant="outline">Провести анализ заново</Button>
                </div>
              </div>

            </AccordionContent>
          </AccordionItem>
          
          <AccordionItem value="item-charts" v-if="detailedAnalysisState === 'success' && detailedAnalysisResult">
            <AccordionTrigger class="text-base sm:text-lg">Детальная статистика</AccordionTrigger>
            <AccordionContent class="pt-4 space-y-4">
              <!-- --- ИЗМЕНЕННЫЙ БЛОК С КНОПКАМИ И ПОДСКАЗКАМИ --- -->
              <div class="flex gap-2 flex-wrap">
                <div v-for="metric in metrics" :key="metric.id" class="relative group">
                  <Button
                    :variant="activeChart === metric.id ? 'default' : 'outline'"
                    @click="activeChart = metric.id"
                    size="sm"
                  >
                    {{ metric.label }}
                  </Button>
                  <div class="absolute top-full left-0 mt-2 w-64 p-3 bg-card border rounded-lg shadow-lg text-sm text-foreground opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-20">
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
            <AccordionTrigger class="text-base sm:text-lg">История анализов</AccordionTrigger>
            <AccordionContent class="pt-4">
              <!-- Реализация истории -->
              <div v-if="isHistoryLoading" class="text-muted-foreground">Загрузка...</div>
                <div v-else-if="!analysisHistory.length" class="text-muted-foreground">
                  История анализов пуста.
                </div>
                <div v-else class="space-y-3">
                  <div
                    v-for="item in analysisHistory"
                    :key="item.id"
                    :class="[
                      'p-3 border rounded-md space-y-3 transition-colors',
                      isCurrentAnalysis(item.id) ? 'border-primary bg-primary/5' : ''
                    ]"
                  >
                    <div class="flex flex-col sm:flex-row sm:justify-between gap-2">
                      <div>
                        <p class="font-medium">{{ getAnalysisTypeLabel(item.analysis_type) }} анализ</p>
                        <p class="text-sm text-muted-foreground">Статус: {{ item.status }}</p>
                      </div>
                      <div class="text-sm text-muted-foreground">{{ formatDate(item.created_at) }}</div>
                    </div>
                    <div class="flex items-center gap-2">
                      <Button
                        size="sm"
                        variant="secondary"
                        type="button"
                        :disabled="item.status !== 'SUCCESS' || !item.result_data"
                        @click="viewAnalysisFromHistory(item)"
                      >
                        Посмотреть результат
                      </Button>
                      <Badge v-if="isCurrentAnalysis(item.id)" variant="outline">Текущий</Badge>
                    </div>
                  </div>
              </div>
            </AccordionContent>
          </AccordionItem>

          <AccordionItem value="item-settings">
            <AccordionTrigger class="text-base sm:text-lg">Настройки</AccordionTrigger>
            <AccordionContent class="pt-4 space-y-8">
              <form @submit.prevent="handleUpdateField" class="space-y-4">
                <div>
                  <Label for="editFieldName">Название поля</Label>
                  <Input id="editFieldName" v-model="editableName" autocomplete="off" />
                </div>
                <div>
                  <Label for="editFieldCrop">Культура</Label>
                  <Input
                    id="editFieldCrop"
                    list="editFieldCropOptions"
                    v-model="editableCrop"
                    autocomplete="off"
                  />
                  <datalist id="editFieldCropOptions">
                    <option v-for="crop in cropOptions" :key="crop" :value="crop" />
                  </datalist>
                </div>
                <Button type="submit" :disabled="isUpdateDisabled">
                  {{ isUpdating ? 'Сохранение...' : 'Сохранить изменения' }}
                </Button>
                <p v-if="updateError" class="text-destructive text-sm mt-2">{{ updateError }}</p>
              </form>

              <div class="p-4 border border-destructive/50 rounded-lg space-y-3">
                <h4 class="font-semibold text-destructive">Опасная зона</h4>
                <p class="text-sm text-muted-foreground">
                  Удаление поля — необратимое действие.
                </p>
                <Button variant="destructive" type="button" @click="openDeleteConfirmation">Удалить поле</Button>
              </div>
            </AccordionContent>
          </AccordionItem>

        </Accordion>
      </div>

      <div class="flex-shrink-0 h-1/3 mt-4 rounded-lg overflow-hidden border">
        <MapComponent :key="field.id" :fields="[field]" :selected-field-id="field.id" :read-only="true"/>
      </div>

    </DialogContent>
  </Dialog>

  <Dialog :open="isDeleteConfirmOpen" @update:open="isDeleteConfirmOpen = $event">
    <DialogContent>
      <DialogHeader>
        <DialogTitle>Вы уверены?</DialogTitle>
        <DialogDescription>
          Вы собираетесь навсегда удалить поле "{{ field.name }}". Это действие нельзя будет отменить.
        </DialogDescription>
      </DialogHeader>
      <DialogFooter>
        <Button variant="outline" type="button" @click="isDeleteConfirmOpen = false">Отмена</Button>
        <Button
          variant="destructive"
          type="button"
          :disabled="isDeleting"
          @click="handleDeleteField"
        >
          {{ isDeleting ? 'Удаление...' : 'Удалить навсегда' }}
        </Button>
      </DialogFooter>
      <p v-if="deleteError" class="text-destructive text-sm mt-2">{{ deleteError }}</p>
    </DialogContent>
  </Dialog>
</template>