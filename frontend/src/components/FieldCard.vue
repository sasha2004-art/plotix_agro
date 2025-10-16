<script setup>
import { computed } from 'vue';
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import Badge from '@/components/ui/Badge.vue';
import { cn } from '@/lib/utils';

const props = defineProps({
  field: {
    type: Object,
    required: true,
  },
});

const statusInfo = computed(() => {
  switch (props.field.last_health_status) {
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
  const crop = props.field.crop?.trim();
  return crop ? crop : 'Культура не указана';
});
</script>

<template>
  <Card class="hover:bg-secondary/50 cursor-pointer transition-colors">
    <CardHeader>
      <div class="flex justify-between items-start">
        <CardTitle>{{ field.name }}</CardTitle>
        <Badge :variant="statusInfo.variant" :class="statusInfo.class">
          {{ statusInfo.text }}
        </Badge> 
      </div>
      <CardDescription class="pt-1">
        {{ field.area_hectares.toFixed(2) }} га · {{ cropLabel }}
      </CardDescription>
    </CardHeader>
  </Card>
</template>