<template>
  <!-- 
    Основной контейнер теперь использует Flexbox.
    Он растягивается на всю высоту родителя (h-full) и располагает дочерние элементы в строку.
    'gap-6' добавляет отступ между колонками.
  -->
  <div class="flex h-full flex-col lg:flex-row gap-6">
    
    <!-- 
      ЛЕВАЯ КОЛОНКА (Панель с полями)
      - Занимает всю ширину на мобильных устройствах.
      - На больших экранах (lg) имеет фиксированную ширину 1/3.
      - 'flex flex-col' позволяет элементам внутри выстраиваться в колонку и управлять высотой.
    -->
    <aside class="w-full lg:w-1/3 flex flex-col h-full">
      <div class="flex justify-between items-center mb-4 flex-shrink-0">
        <h1 class="text-3xl font-bold">Мои поля</h1>
        <Button @click="startCreationMode">Создать новое поле</Button>
      </div>

      <!-- Форма создания -->
      <Card v-if="newGeometry" class="mb-4 flex-shrink-0">
        <CardHeader>
          <CardTitle>Новое поле</CardTitle>
          <CardDescription>Задайте название для выделенной области.</CardDescription>
        </CardHeader>
        <CardContent>
          <form @submit.prevent="handleCreateField" class="flex items-end space-x-4">
            <div class="flex-grow">
              <Label for="fieldName">Название поля</Label>
              <Input id="fieldName" v-model="newFieldName" placeholder="Например, 'Северное поле'" required />
            </div>
            <Button type="submit" :disabled="isSaving">
              {{ isSaving ? 'Сохранение...' : 'Сохранить' }}
            </Button>
            <Button variant="ghost" @click="cancelCreation">Отмена</Button>
          </form>
          <p v-if="error" class="text-destructive text-sm mt-2">{{ error }}</p>
        </CardContent>
      </Card>

      <!-- 
        Контейнер для списка полей
        - 'flex-1' заставляет этот блок занять всё оставшееся вертикальное пространство.
        - 'overflow-y-auto' добавляет прокрутку, если список полей не помещается.
      -->
      <div class="flex-1 overflow-y-auto pr-2">
        <!-- Состояние загрузки -->
        <div v-if="isLoading" class="space-y-4">
          <FieldCardSkeleton v-for="i in 3" :key="i" />
        </div>

        <!-- Состояние, когда полей нет -->
        <div v-else-if="!fields.length" class="h-full flex flex-col items-center justify-center text-center p-8 border-2 border-dashed rounded-lg">
          <h2 class="text-xl font-semibold text-foreground">У вас пока нет полей</h2>
          <p class="text-muted-foreground mt-2">
            Нажмите "Создать новое поле" и выделите область на карте, чтобы начать.
          </p>
        </div>

        <!-- Сетка с полями -->
        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-1 gap-4">
          <FieldCard v-for="field in fields" :key="field.id" :field="field" />
        </div>
      </div>
    </aside>

    <!-- 
      ПРАВАЯ КОЛОНКА (Карта)
      - 'flex-1' заставляет этот блок занять всё оставшееся горизонтальное пространство.
      - 'h-full' и 'min-h-[300px]' гарантируют, что у карты всегда будет высота.
      - 'rounded-lg overflow-hidden' для эстетики.
    -->
    <main class="flex-1 h-full min-h-[300px] lg:min-h-0 rounded-lg overflow-hidden relative">
        <div v-if="isCreationMode" class="absolute top-4 left-1/2 -translate-x-1/2 z-10 bg-background/80 text-foreground px-4 py-2 rounded-full shadow-lg animate-pulse">
            <p>Выделите ваше поле на карте, используя инструмент "Полигон".</p>
        </div>
      <MapComponent :fields="fields" @polygon-drawn="handlePolygonDrawn" />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import MapComponent from '@/components/MapComponent.vue';
import FieldCard from '@/components/FieldCard.vue';
// --- ИСПРАВЛЕННЫЙ ПУТЬ ---
import FieldCardSkeleton from '@/components/FieldCardSkeleton.vue';
import fieldService from '@/services/fieldService';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';
import Card from '@/components/ui/Card.vue';
import CardContent from '@/components/ui/CardContent.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';

const fields = ref([]);
const isLoading = ref(true);
const isSaving = ref(false);
const error = ref(null);

const newGeometry = ref(null);
const newFieldName = ref('');
const isCreationMode = ref(false);

const fetchFields = async () => {
  try {
    isLoading.value = true;
    error.value = null;
    const response = await fieldService.getFields();
    fields.value = response.data;
  } catch (err) {
    console.error("Ошибка при загрузке полей:", err);
    error.value = "Не удалось загрузить данные полей.";
  } finally {
    isLoading.value = false;
  }
};

const startCreationMode = () => {
    isCreationMode.value = true;
}

const handlePolygonDrawn = (geometry) => {
  newGeometry.value = geometry;
  isCreationMode.value = false; 
};

const cancelCreation = () => {
  newGeometry.value = null;
  newFieldName.value = '';
  isCreationMode.value = false;
}

const handleCreateField = async () => {
  if (!newFieldName.value.trim() || !newGeometry.value) return;

  try {
    isSaving.value = true;
    error.value = null;
    const fieldData = {
      name: newFieldName.value,
      geometry: newGeometry.value,
    };
    await fieldService.createField(fieldData);
    
    cancelCreation();
    await fetchFields();

  } catch (err) {
    console.error("Ошибка при создании поля:", err);
    error.value = "Не удалось сохранить поле. Попробуйте снова.";
  } finally {
    isSaving.value = false;
  }
};

onMounted(fetchFields);
</script>

<style>
.overflow-y-auto {
  scrollbar-width: thin;
  scrollbar-color: hsl(var(--muted)) hsl(var(--background));
}
.overflow-y-auto::-webkit-scrollbar {
  width: 8px;
}
.overflow-y-auto::-webkit-scrollbar-track {
  background: hsl(var(--background));
}
.overflow-y-auto::-webkit-scrollbar-thumb {
  background-color: hsl(var(--muted));
  border-radius: 10px;
  border: 3px solid hsl(var(--background));
}
</style>