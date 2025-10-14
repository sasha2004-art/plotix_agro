<script setup>
// Импортируем все необходимые UI компоненты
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
import MapComponent from '@/components/MapComponent.vue'

const props = defineProps({
  field: {
    type: Object,
    required: true,
  },
  open: {
    type: Boolean,
    required: true,
  },
})

const emit = defineEmits(['update:open'])

// Функция для закрытия окна
const handleClose = () => {
  emit('update:open', false)
}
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
              <p class="text-muted-foreground">
                Этот раздел будет содержать графики распределения вегетационных индексов (NDVI, EVI, VARI).
              </p>
              <Button>Запустить быстрый анализ</Button>
            </AccordionContent>
          </AccordionItem>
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
        <!-- 
          Вот ключевое изменение: добавлено :read-only="true"
          Теперь карта в модалке знает, что нужно скрыть кнопки рисования.
          Также передаем selectedFieldId для подсветки.
        -->
        <MapComponent
          :key="field.id"
          :fields="[field]"
          :selected-field-id="field.id"
          :read-only="true"
        />
      </div>
    </DialogContent>
  </Dialog>
</template>