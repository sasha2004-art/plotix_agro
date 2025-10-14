<script setup>
import { provide, ref, inject, computed } from 'vue'
import { cn } from '@/lib/utils'

const props = defineProps({
  value: { type: String, required: true },
})

provide('value', props.value)
const selectedItem = inject('selectedItem')

const isSelected = computed(() => selectedItem.value === props.value);
</script>

<template>
  <div :class="cn('border-b', $attrs.class)">
    <slot />
  </div>
</template>