<template>
  <ErrorLayout>
    <div class="flex justify-center mb-6">
      <div class="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-10 w-10 text-red-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
          <path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
        </svg>
      </div>
    </div>
    <h1 class="text-8xl font-bold text-red-600 tracking-tighter">500</h1>
    <h2 class="text-3xl font-semibold text-foreground mt-4">Внутренняя ошибка сервера</h2>
    <p class="text-muted-foreground mt-2 mb-8">
      Что-то пошло не так на нашей стороне. Мы уже работаем над устранением проблемы.
    </p>
    <div class="flex items-center justify-center gap-4">
       <Button variant="destructive" @click="reloadPage">Обновить страницу</Button>
       <Button as-child variant="outline">
        <router-link to="/">На главную</router-link>
      </Button>
    </div>
  </ErrorLayout>
</template>

<script setup>
import ErrorLayout from '@/layouts/ErrorLayout.vue';
import Button from '@/components/ui/Button.vue';

const reloadPage = () => {
  window.location.reload();
}
</script>