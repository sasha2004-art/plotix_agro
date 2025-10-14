<script setup>
import { provide, ref } from 'vue'

const props = defineProps({
  type: { type: String, required: true },
  collapsible: { type: Boolean, required: false },
  defaultValue: { type: [String, Array], required: false },
})

const selectedItem = ref(props.defaultValue)
provide('selectedItem', selectedItem)
provide('collapsible', props.collapsible)
</script>

<template>
  <div class="space-y-2">
    <slot />
  </div>
</template>