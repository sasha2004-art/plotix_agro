<script setup>
import { inject, computed } from 'vue';
import { cn } from '@/lib/utils';

const selectedItem = inject('selectedItem');
const value = inject('value');
const isOpen = computed(() => selectedItem.value === value);
</script>

<template>
  <div v-show="isOpen" class="overflow-hidden text-sm transition-all">
    <div :class="cn('pb-4 pt-0', $attrs.class)">
      <slot />
    </div>
  </div>
</template>