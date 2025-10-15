<!-- frontend/src/components/FieldDetailModal.vue -->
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

// --- Состояния для анализа ---
const analysisState = ref('idle'); // 'idle', 'pending', 'success', 'error'
const analysisResult = ref(null);
const analysisError = ref(null);
let currentAnalysisTaskId = null;

const triggerFastAnalysis = async () => {
  if (!props.field) return;
  analysisState.value = 'pending';
  analysisError.value = null;
  analysisResult.value = null;
  try {
    const response = await analysisService.startFastAnalysis(props.field.id);
    currentAnalysisTaskId = response.data.task_id;
  } catch (error) {
    console.error("Ошибка при запуске анализа:", error);
    analysisError.value = "Не удалось запустить анализ. Попробуйте снова.";
    analysisState.value = 'error';
  }
};

watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage || newMessage.task_id !== currentAnalysisTaskId) return;

  if (newMessage.event === 'fast_analysis_complete') {
    if (newMessage.status === 'SUCCESS') {
      analysisResult.value = newMessage.result;
      analysisState.value = 'success';
    } else {
      analysisError.value = newMessage.result?.error || 'Произошла неизвестная ошибка в воркере.';
      analysisState.value = 'error';
    }
  }
});

const handleClose = () => {
  emit('update:open', false);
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
        <!-- ВОЗВРАЩАЕМ АККОРДЕОН -->
        <Accordion type="single" collapsible class="w-full" default-value="'item-1'">
          
          <!-- Секция Быстрого анализа -->
          <AccordionItem value="item-1">
            <AccordionTrigger>Быстрый анализ</AccordionTrigger>
            <AccordionContent class="space-y-4">
              
              <!-- Кнопка запуска -->
              <Button @click="triggerFastAnalysis" :disabled="analysisState === 'pending'">
                <Icon v-if="analysisState === 'pending'" icon="svg-spinners:3-dots-bounce" class="mr-2 h-4 w-4" />
                {{ analysisState === 'pending' ? 'Анализ выполняется...' : 'Запустить новый анализ' }}
              </Button>

              <!-- Область результата -->
              <div v-if="analysisState === 'success' && analysisResult" class="mt-4 p-4 border rounded-lg bg-secondary/50">
                <h4 class="font-semibold text-lg mb-2">Анализ завершен</h4>
                
                <div v-if="!analysisResult.is_recent" class="mb-4 p-3 bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-500/20 rounded-md text-sm">
                  <p>
                    <strong>Внимание:</strong> Свежий снимок без облаков не найден. Анализ проведен на основе ближайшего доступного снимка от <strong>{{ formatDate(analysisResult.image_date) }}</strong>.
                  </p>
                </div>

                <div class="flex gap-4 items-start">
                  <img :src="analysisResult.image_thumbnail" alt="Спутниковый снимок" class="w-32 h-32 rounded-md object-cover"/>
                  <div class="space-y-2 text-sm">
                    <p><strong>Средний NDVI:</strong> <span class="font-mono text-lg text-primary">{{ analysisResult.average_ndvi }}</span></p>
                    <p><strong>Дата снимка:</strong> {{ formatDate(analysisResult.image_date) }}</p>
                    <p><strong>Облачность:</strong> {{ analysisResult.cloud_cover }}%</p>
                  </div>
                </div>
              </div>

              <!-- Ошибка -->
              <p v-if="analysisState === 'error'" class="text-sm text-destructive mt-2">{{ analysisError }}</p>

            </AccordionContent>
          </AccordionItem>
          
          <!-- Остальные секции аккордеона -->
          <AccordionItem value="item-2">
            <AccordionTrigger>История анализов</AccordionTrigger>
            <AccordionContent>
              <p class="text-muted-foreground">
                Здесь будет таблица со всеми предыдущими анализами для этого поля.
              </p>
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
        <MapComponent :key="field.id" :fields="[field]" :selected-field-id="field.id" :read-only="true"/>
      </div>
    </DialogContent>
  </Dialog>
</template>