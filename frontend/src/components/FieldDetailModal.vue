<script setup>
import { ref, watch } from 'vue';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import Accordion from '@/components/ui/Accordion.vue'
import AccordionContent from '@/components/ui/AccordionContent.vue'
import AccordionItem from '@/components/ui/AccordionItem.vue'
import AccordionTrigger from '@/components/ui/AccordionTrigger.vue'
import Button from '@/components/ui/Button.vue'
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';
import MapComponent from '@/components/MapComponent.vue'

const props = defineProps({
  field: { type: Object, required: true },
  open: { type: Boolean, required: true },
})

const emit = defineEmits(['update:open', 'field-updated', 'field-deleted'])

// Состояния для режима редактирования
const isEditMode = ref(false);
const editableName = ref(props.field.name);
const editableGeometry = ref(JSON.parse(JSON.stringify(props.field.geometry))); // Глубокая копия

const handleClose = () => {
  emit('update:open', false)
  // Сбрасываем режим редактирования при закрытии
  isEditMode.value = false;
}

const startEditMode = () => {
  isEditMode.value = true;
};

const cancelEdit = () => {
  // Возвращаем исходные значения
  editableName.value = props.field.name;
  editableGeometry.value = JSON.parse(JSON.stringify(props.field.geometry));
  isEditMode.value = false;
};

const saveChanges = () => {
  const updatedData = {
    name: editableName.value,
    geometry: editableGeometry.value
  };
  emit('field-updated', props.field.id, updatedData);
  isEditMode.value = false;
};

const handleDelete = () => {
  if (window.confirm(`Вы уверены, что хотите удалить поле "${props.field.name}"? Это действие необратимо.`)) {
    emit('field-deleted', props.field.id);
  }
};

// Обновляем геометрию, когда карта сообщает об изменениях
const onGeometryUpdate = (newGeometry) => {
  editableGeometry.value = newGeometry;
};

// Сбрасываем состояние при смене поля
watch(() => props.field, (newField) => {
  if (newField) {
    isEditMode.value = false;
    editableName.value = newField.name;
    editableGeometry.value = JSON.parse(JSON.stringify(newField.geometry));
  }
});
</script>

<template>
  <Dialog :open="open" @update:open="handleClose">
    <DialogContent class="max-w-4xl h-[90vh] flex flex-col">
      <DialogHeader>
        <DialogTitle class="text-2xl">{{ field.name }}</DialogTitle>
        <DialogDescription>
          {{ field.area_hectares.toFixed(2) }} га. Здесь вы можете управлять полем и просматривать аналитику.
        </DialogDescription>
      </DialogHeader>

      <div class="flex-grow overflow-y-auto pr-4">
        <Accordion type="single" collapsible class="w-full" default-value="'item-1'">
          <AccordionItem value="item-1">
            <AccordionTrigger>Статистика</AccordionTrigger>
            <AccordionContent class="space-y-4">
               <p class="text-muted-foreground">Этот раздел будет содержать графики.</p>
               <Button>Запустить быстрый анализ</Button>
            </AccordionContent>
          </AccordionItem>
          <AccordionItem value="item-2">
            <AccordionTrigger>История анализов</AccordionTrigger>
             <AccordionContent><p class="text-muted-foreground">Здесь будет таблица.</p></AccordionContent>
          </AccordionItem>
          <AccordionItem value="item-3">
            <AccordionTrigger>Настройки</AccordionTrigger>
            <AccordionContent class="space-y-6">
              <div v-if="!isEditMode">
                <p class="text-muted-foreground mb-4">Вы можете изменить название, геометрию или удалить это поле.</p>
                <div class="flex gap-4">
                  <Button @click="startEditMode">Редактировать поле</Button>
                  <Button variant="destructive" @click="handleDelete">Удалить поле</Button>
                </div>
              </div>
              <div v-else class="space-y-4">
                <div>
                  <Label for="edit-field-name">Название поля</Label>
                  <Input id="edit-field-name" v-model="editableName" />
                </div>
                <p class="text-sm text-muted-foreground">
                  Измените границы поля на карте ниже. Точки можно перетаскивать, а также добавлять новые, кликая на середины отрезков.
                </p>
                <div class="flex gap-4">
                  <Button @click="saveChanges">Сохранить изменения</Button>
                  <Button variant="ghost" @click="cancelEdit">Отмена</Button>
                </div>
              </div>
            </AccordionContent>
          </AccordionItem>
        </Accordion>
      </div>

      <div class="flex-shrink-0 h-1/2 mt-4 rounded-lg overflow-hidden border">
        <MapComponent
          :key="field.id + (isEditMode ? '-edit' : '-view')"
          :fields="[field]"
          :selected-field-id="field.id"
          :read-only="!isEditMode"
          :edit-geometry="isEditMode ? editableGeometry : null"
          @geometry-updated="onGeometryUpdate"
        />
      </div>
    </DialogContent>
  </Dialog>
</template>