<script setup>
import { inject } from 'vue'
import { X } from 'lucide-vue-next'
import { cn } from '@/lib/utils'

const open = inject('open')
</script>

<template>
  <div
    v-if="open"
    class="fixed inset-0 z-50 bg-black/80"
    @click="open = false"
  />
  <div
    v-if="open"
    :class="
      cn(
        'fixed left-1/2 top-1/2 z-50 grid w-full max-w-lg -translate-x-1/2 -translate-y-1/2 gap-4 border bg-background p-6 shadow-lg duration-200 sm:rounded-lg',
        $attrs.class ?? '',
      )
    "
  >
    <slot />

    <button
      class="absolute right-4 top-4 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:pointer-events-none data-[state=open]:bg-accent data-[state=open]:text-muted-foreground"
      @click="open = false"
    >
      <X class="w-4 h-4" />
      <span class="sr-only">Close</span>
    </button>
  </div>
</template>