<script setup>
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardDescription from '@/components/ui/CardDescription.vue';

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
      <CardTitle>{{ field.name }}</CardTitle>
      <CardDescription>{{ field.area_hectares.toFixed(2) }} га</CardDescription>
    </CardHeader>
  </Card>
</template>