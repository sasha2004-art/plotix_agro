<script setup>
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import CardContent from '@/components/ui/CardContent.vue';
import Badge from '@/components/ui/Badge.vue'; // <-- Импортируем Badge
import { cn } from '@/lib/utils';

defineProps({
  field: {
    type: Object,
    required: true,
  },
});
</script>

<template>
  <Card class="hover:bg-secondary/50 cursor-pointer transition-colors">
    <CardHeader>
      <div class="flex justify-between items-start">
        <CardTitle>{{ field.name }}</CardTitle>
        <!-- Временный статус -->
        <Badge variant="secondary">Готово</Badge> 
      </div>
      <CardDescription class="pt-1">{{ field.area_hectares.toFixed(2) }} га</CardDescription>
    </CardHeader>
  </Card>
</template>