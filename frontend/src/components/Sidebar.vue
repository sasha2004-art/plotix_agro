<template>
  <aside class="w-64 flex-shrink-0 bg-card p-6">
    <h1 class="text-2xl font-bold text-primary mb-8">Plotix-Agro</h1>
    <nav class="space-y-2">
      <router-link
        to="/dashboard"
        class="flex items-center space-x-3 px-4 py-2 rounded-md hover:bg-secondary"
        active-class="bg-secondary text-primary-foreground font-semibold"
      >
        <span>Дашборд</span>
      </router-link>
       <!-- Другие ссылки можно добавить здесь -->
    </nav>
    <div class="absolute bottom-6">
      <Button @click="logout" variant="outline">Выйти</Button>
    </div>
  </aside>
</template>

<script setup>
import { useRouter } from 'vue-router';
import Button from '@/components/ui/Button.vue';
import authService from '@/services/authService';

const router = useRouter();

const logout = () => {
  authService.logout();
  router.push('/login');
};
</script>