<script setup>
import { provide, ref, watch } from 'vue'

const props = defineProps({
  open: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['update:open'])

// Внутреннее состояние, которое будут изменять дочерние компоненты (например, кнопка закрытия)
const internalOpen = ref(props.open)

// Когда внутреннее состояние меняется (например, при клике на крестик),
// мы "сообщаем" об этом родителю через emit.
watch(internalOpen, (newValue) => {
  if (newValue !== props.open) {
    emit('update:open', newValue)
  }
})

// Когда родитель изменяет prop `open` (например, при клике на карточку),
// мы обновляем наше внутреннее состояние.
watch(() => props.open, (newValue) => {
  internalOpen.value = newValue
})

// Предоставляем дочерним компонентам доступ к нашему внутреннему состоянию.
provide('open', internalOpen)
</script>

<template>
  <slot />
</template>