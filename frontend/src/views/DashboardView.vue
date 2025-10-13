<template>
  <div class="h-full flex flex-col space-y-6">
    <div class="flex justify-between items-center">
      <h1 class="text-3xl font-bold">Дашборд</h1>
      <!-- Кнопку создания поля можно вернуть позже -->
    </div>

    <!-- Модальное окно для создания нового поля -->
    <div v-if="newGeometry" class="p-4 bg-card border rounded-lg shadow-md">
       <h2 class="text-lg font-semibold mb-3">Сохранить новое поле</h2>
       <form @submit.prevent="handleCreateField" class="flex items-end space-x-4">
         <div class="flex-grow">
           <Label for="fieldName">Название поля</Label>
           <Input id="fieldName" v-model="newFieldName" placeholder="Например, 'Северное поле'" required />
         </div>
         <Button type="submit">Сохранить</Button>
         <Button variant="ghost" @click="cancelCreation">Отмена</Button>
       </form>
       <p v-if="error" class="text-red-500 text-sm mt-2">{{ error }}</p>
    </div>

    <!-- Карта -->
    <div class="flex-1 relative">
       <div v-if="isLoading" class="absolute inset-0 bg-background/80 flex items-center justify-center z-10">
         <p>Загрузка полей...</p>
       </div>
       <MapComponent :fields="fields" @polygon-drawn="handlePolygonDrawn" />
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import MapComponent from '@/components/MapComponent.vue';
import fieldService from '@/services/fieldService';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';

const fields = ref([]);
const isLoading = ref(true);
const error = ref(null);

const newGeometry = ref(null);
const newFieldName = ref('');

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

const handlePolygonDrawn = (geometry) => {
  newGeometry.value = geometry;
};

const cancelCreation = () => {
  newGeometry.value = null;
  newFieldName.value = '';
}

const handleCreateField = async () => {
  if (!newFieldName.value.trim() || !newGeometry.value) return;

  try {
    error.value = null;
    const fieldData = {
      name: newFieldName.value,
      geometry: newGeometry.value,
    };
    await fieldService.createField(fieldData);
    
    // Сброс формы и обновление списка полей
    cancelCreation();
    await fetchFields();

  } catch (err) {
    console.error("Ошибка при создании поля:", err);
    error.value = "Не удалось сохранить поле. Попробуйте снова.";
  }
};


onMounted(fetchFields);
</script>