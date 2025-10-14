<script setup>
import { provide, ref } from 'vue'

const open = ref(false)
const onOpenChange = (value) => {
  open.value = value
}
provide('open', open)
</script>

<template>
  <slot :open="open" />
</template>