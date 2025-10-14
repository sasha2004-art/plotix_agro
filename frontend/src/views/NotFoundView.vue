<template>
  <ErrorLayout>
    <div class="flex justify-center mb-6">
      <div class="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 text-green-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
      </div>
    </div>
    <h1 class="text-8xl font-bold text-green-600 tracking-tighter">404</h1>
    <h2 class="text-3xl font-semibold text-foreground mt-4">Страница не найдена</h2>
    <p class="text-muted-foreground mt-2 mb-8">
      К сожалению, запрашиваемая страница не существует или была перемещена.
    </p>
    <div class="flex items-center justify-center gap-4">
      <Button as-child>
        <router-link to="/">На главную</router-link>
      </Button>
      <Button variant="ghost" @click="$router.back()">Назад</Button>
    </div>
  </ErrorLayout>
</template>

<script setup>
import ErrorLayout from '@/layouts/ErrorLayout.vue';
import Button from '@/components/ui/Button.vue';
</script>