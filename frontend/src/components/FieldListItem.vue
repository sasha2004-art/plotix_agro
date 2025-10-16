<script setup>
import { computed } from 'vue';
import { ChevronRight } from 'lucide-vue-next';

const props = defineProps({
  field: {
    type: Object,
    required: true,
  },
});

const statusColor = computed(() => {
  switch (props.field.last_health_status) {
    case 'GOOD':
      return 'bg-green-500';
    case 'NEEDS_ATTENTION':
      return 'bg-yellow-500';
    case 'POOR':
      return 'bg-red-500';
    default:
      return 'bg-gray-400';
  }
});

const formattedDate = computed(() => {
  if (!props.field.last_analysis_at) {
    return 'Анализ не проводился';
  }
  return new Date(props.field.last_analysis_at).toLocaleDateString('ru-RU');
});

const cropLabel = computed(() => {
  const crop = props.field.crop?.trim();
  return crop ? crop : 'Культура не указана';
});
</script>

<template>
  <div class="flex justify-between items-center p-4 hover:bg-secondary/50 cursor-pointer transition-colors">
    <div class="flex items-center gap-4">
      <div class="w-3 h-3 rounded-full flex-shrink-0" :class="statusColor"></div>
      <div>
        <h3 class="font-semibold text-foreground">{{ field.name }}</h3>
        <p class="text-sm text-muted-foreground">{{ field.area_hectares.toFixed(2) }} га</p>
        <p class="text-sm text-muted-foreground">{{ cropLabel }}</p>
        <p class="text-sm text-muted-foreground mt-1">Последний анализ: {{ formattedDate }}</p>
      </div>
    </div>
    <ChevronRight class="h-5 w-5 text-muted-foreground" />
  </div>
</template>