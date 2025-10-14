<script setup>
import { cn } from '@/lib/utils'
</script>

<template>
  <h2 :class="cn('text-lg font-semibold leading-none tracking-tight', $attrs.class ?? '')">
    <slot />
  </h2>
</template>