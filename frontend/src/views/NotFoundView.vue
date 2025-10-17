<template>
  <ErrorLayout>
    <div class="flex justify-center mb-6">
      <div class="w-20 h-20 bg-green-100 dark:bg-green-900/50 rounded-full flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="h-10 w-10 text-green-600"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path></svg>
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