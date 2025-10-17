<template>
  <div class="flex h-full flex-col lg:flex-row gap-6">
    <aside class="w-full lg:w-1/3 flex flex-col h-[50vh] lg:h-full">
      <div class="flex justify-between items-center mb-4 flex-shrink-0">
        <h1 class="text-3xl font-bold">Мои поля</h1>
        <Button @click="startCreationMode">Создать новое поле</Button>
      </div>

      <Card v-if="newGeometry" class="mb-4 flex-shrink-0">
        <CardHeader>
          <CardTitle>Новое поле</CardTitle>
          <CardDescription>Задайте название для выделенной области.</CardDescription>
        </CardHeader>
        <CardContent>
          <form @submit.prevent="handleCreateField" class="flex flex-wrap items-end gap-4">
            <div class="flex-1 min-w-[160px]">
              <Label for="fieldName">Название поля</Label>
              <Input
                id="fieldName"
                v-model="newFieldName"
                placeholder="Например, 'Северное поле'"
                required
              />
            </div>
            <div class="flex-1 min-w-[160px]">
              <Label for="fieldCrop">Культура</Label>
              <Input
                id="fieldCrop"
                list="fieldCropOptions"
                v-model="newFieldCrop"
                placeholder="Например, 'Пшеница'"
                required
                autocomplete="off"
              />
              <datalist id="fieldCropOptions">
                <option v-for="crop in filteredCropOptions" :key="crop" :value="crop" />
              </datalist>
            </div>
            <div class="flex items-center gap-2">
              <Button type="submit" :disabled="isSaving">{{ isSaving ? "Сохранение..." : "Сохранить" }}</Button>
              <Button variant="ghost" type="button" @click="cancelCreation">Отмена</Button>
            </div>
          </form>
          <p v-if="error" class="text-destructive text-sm mt-2">{{ error }}</p>
        </CardContent>
      </Card>

      <div class="flex-1 overflow-y-auto pr-2 border rounded-lg">
        <div v-if="isLoading" class="divide-y">
          <FieldListItemSkeleton v-for="i in 4" :key="i" />
        </div>
        <div v-else-if="!fields.length" class="h-full flex flex-col items-center justify-center text-center p-8">
          <h2 class="text-xl font-semibold">У вас пока нет полей</h2>
          <p class="text-muted-foreground mt-2">Нажмите "Создать новое поле", чтобы начать.</p>
        </div>
        <div v-else class="divide-y">
          <FieldListItem
            v-for="field in fields"
            :key="field.id"
            :field="field"
            @click="openFieldModal(field)"
          />
        </div>
      </div>
    </aside>

    <main class="flex-1 h-full min-h-[300px] lg:min-h-0 rounded-lg overflow-hidden relative">
      <div
        v-if="isCreationMode"
        class="absolute top-4 left-1/2 -translate-x-1/2 z-10 bg-background/80 text-foreground px-4 py-2 rounded-full shadow-lg animate-pulse"
      >
        <p>Выделите ваше поле на карте, используя инструмент "Полигон".</p>
      </div>
      <MapComponent
        :fields="fields"
        @polygon-drawn="handlePolygonDrawn"
        @field-clicked="handleFieldClick"
      />
    </main>

    <FieldDetailModal
      v-if="selectedFieldForModal"
      v-model:open="isModalOpen"
      :field="selectedFieldForModal"
      :initial-task-id="runningAnalyses[selectedFieldForModal.id] || null"
      @analysis-complete="fetchFields"
      @field-updated="handleFieldUpdated"
      @field-deleted="handleFieldDeleted"
      @analysis-started="handleAnalysisStarted"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import MapComponent from "@/components/MapComponent.vue";
import FieldListItem from "@/components/FieldListItem.vue"; // <-- ИЗМЕНЕНО
import FieldListItemSkeleton from "@/components/FieldListItemSkeleton.vue"; // <-- ИЗМЕНЕНО
import FieldDetailModal from "@/components/FieldDetailModal.vue";
import fieldService from "@/services/fieldService";
import websocketService from "@/services/websocketService";
import Button from "@/components/ui/Button.vue";
import Input from "@/components/ui/Input.vue";
import Label from "@/components/ui/Label.vue";
import Card from "@/components/ui/Card.vue";
import CardContent from "@/components/ui/CardContent.vue";
import CardDescription from "@/components/ui/CardDescription.vue";
import CardHeader from "@/components/ui/CardHeader.vue";
import CardTitle from "@/components/ui/CardTitle.vue";
import { cropOptions } from "@/lib/crops";

// --- Переменные состояния компонента ---
const fields = ref([]);
const isLoading = ref(true);
const isSaving = ref(false);
const error = ref(null);
const newGeometry = ref(null);
const newFieldName = ref("");
const newFieldCrop = ref("");
const isCreationMode = ref(false);
const isModalOpen = ref(false);
const selectedFieldId = ref(null);
const runningAnalyses = ref({}); 

const selectedFieldForModal = computed(() => {
  return fields.value.find((field) => field.id === selectedFieldId.value) || null;
});

const filteredCropOptions = computed(() => {
  const query = newFieldCrop.value.trim().toLowerCase();
  if (!query) {
    return cropOptions;
  }
  return cropOptions.filter((crop) => crop.toLowerCase().includes(query)).slice(0, 10);
});

// --- Функции ---
const openFieldModal = (field) => {
  selectedFieldId.value = field.id;
  isModalOpen.value = true;
};

const handleFieldClick = (fieldId) => {
  const clickedField = fields.value.find((f) => f.id === fieldId);
  if (clickedField) {
    openFieldModal(clickedField);
  }
};

const fetchFields = async () => {
  try {
    isLoading.value = true;
    error.value = null;
    const activeFieldId = selectedFieldForModal.value?.id || null;
    const response = await fieldService.getFields();
    fields.value = response.data;
    if (activeFieldId) {
      const updatedField = response.data.find((field) => field.id === activeFieldId) || null;
      if (updatedField) {
        selectedFieldId.value = updatedField.id;
      } else {
        selectedFieldId.value = null;
        isModalOpen.value = false;
      }
    }
  } catch (err) {
    console.error("Ошибка при загрузке полей:", err);
    error.value = "Не удалось загрузить данные полей.";
  } finally {
    isLoading.value = false;
  }
};

const startCreationMode = () => {
  isCreationMode.value = true;
};

const handlePolygonDrawn = (geometry) => {
  newGeometry.value = geometry;
  isCreationMode.value = false;
};

const cancelCreation = () => {
  newGeometry.value = null;
  newFieldName.value = "";
  newFieldCrop.value = "";
  isCreationMode.value = false;
};

const handleCreateField = async () => {
  if (!newFieldName.value.trim() || !newFieldCrop.value.trim() || !newGeometry.value) return;
  try {
    isSaving.value = true;
    error.value = null;
    await fieldService.createField({
      name: newFieldName.value,
      crop: newFieldCrop.value,
      geometry: newGeometry.value,
    });
    cancelCreation();
    await fetchFields();
  } catch (err) {
    console.error("Ошибка при создании поля:", err);
    error.value = "Не удалось сохранить поле.";
  } finally {
    isSaving.value = false;
  }
};

const handleFieldUpdated = async () => {
  await fetchFields();
};

const handleFieldDeleted = async () => {
  selectedFieldId.value = null;
  isModalOpen.value = false;
  await fetchFields();
};

const handleAnalysisStarted = ({ fieldId, taskId }) => {
  runningAnalyses.value[fieldId] = taskId;
};

// --- Хуки жизненного цикла и WebSocket ---
onMounted(() => {
  fetchFields();
  websocketService.connect();
});

onUnmounted(() => {
  websocketService.disconnect();
});

watch(websocketService.lastMessage, (newMessage) => {
  if (!newMessage) return;
  
  const { event, field_id } = newMessage;
  
  if (event === "detailed_analysis_complete" || event === "fast_analysis_complete") {
     fetchFields();
     if (field_id && runningAnalyses.value[field_id]) {
       delete runningAnalyses.value[field_id];
     }
  }
});
</script>

<style scoped>
/* Стили для DashboardView */
</style>