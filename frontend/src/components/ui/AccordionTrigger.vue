<script setup>
import { inject } from 'vue';
import { ChevronDown } from 'lucide-vue-next'
import { cn } from '@/lib/utils'

const selectedItem = inject('selectedItem')
const collapsible = inject('collapsible', false)
const value = inject('value')

const toggleItem = () => {
  if (collapsible && selectedItem.value === value) {
    selectedItem.value = undefined;
    return;
  }
  selectedItem.value = value
}
</script>

<template>
  <button :class="cn('flex flex-1 items-center justify-between py-4 font-medium transition-all hover:underline', $attrs.class)" @click="toggleItem">
    <slot />
    <ChevronDown class="h-4 w-4 shrink-0 transition-transform duration-200" :class="selectedItem === value && 'rotate-180'" />
  </button>
</template>