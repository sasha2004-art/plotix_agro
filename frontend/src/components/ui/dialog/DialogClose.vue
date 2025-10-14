<script setup>
import { inject } from 'vue'
const open = inject('open')
</script>

<template>
  <button @click="open = false">
    <slot />
  </button>
</template>