<script setup>
import { computed } from 'vue';
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import { cn } from '@/lib/utils';

const props = defineProps({
  field: {
    type: Object,
    required: true,
  },
  isSelected: {
    type: Boolean,
    default: false,
  },
});

// Вычисляемое свойство для классов, чтобы сделать код чище
const cardClasses = computed(() => 
  cn(
    'hover:bg-secondary/50 cursor-pointer transition-all duration-200',
    props.isSelected && 'bg-secondary ring-2 ring-primary' // Классы для подсветки
  )
);
</script>

<template>
  <Card :class="cardClasses">
    <CardHeader>
      <CardTitle>{{ field.name }}</CardTitle>
      <CardDescription>{{ field.area_hectares.toFixed(2) }} га</CardDescription>
    </CardHeader>
  </Card>
</template>