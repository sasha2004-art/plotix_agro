<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { LayoutGrid, Map, Settings, HelpCircle, LogOut, Leaf } from 'lucide-vue-next';
import authService from '@/services/authService';
import userService from '@/services/userService';

const router = useRouter();
const user = ref(null);

const navLinks = [
  { to: '/monitoring', icon: LayoutGrid, text: 'Мониторинг' },
  // { to: '/monitoring/map', icon: Map, text: 'Карта полей' },
  { to: '/monitoring/settings', icon: Settings, text: 'Настройки' },
  { to: '/monitoring/help', icon: HelpCircle, text: 'Помощь' },
];

const fetchUser = async () => {
  try {
    const response = await userService.getMe();
    user.value = response.data;
  } catch (error) {
    console.error("Не удалось получить данные пользователя:", error);
    // В случае ошибки (например, истек токен), выходим из системы
    logout();
  }
};

const logout = () => {
  authService.logout();
  router.push('/login');
};

onMounted(() => {
  fetchUser();
});
</script>

<template>
  <aside class="w-64 flex-shrink-0 bg-background border-r flex flex-col p-4">
    <div class="flex-grow">
      <!-- Logo -->
      <div class="flex items-center gap-3 px-3 mb-8">
        <div class="bg-green-600 p-2 rounded-lg">
          <Leaf class="h-6 w-6 text-white" />
        </div>
        <h1 class="text-xl font-bold text-foreground">Plotix-Agro</h1>
      </div>

      <!-- Navigation -->
      <nav class="space-y-2">
        <router-link
          v-for="link in navLinks"
          :key="link.to"
          :to="link.to"
          class="flex items-center space-x-3 px-3 py-2.5 rounded-lg text-muted-foreground hover:bg-secondary hover:text-foreground transition-colors text-sm font-medium"
          active-class="bg-green-100/80 dark:bg-green-900/50 text-green-700 dark:text-green-300 font-semibold"
        >
          <component :is="link.icon" class="h-5 w-5" />
          <span>{{ link.text }}</span>
        </router-link>
      </nav>
    </div>

    <!-- User Profile -->
    <div class="flex-shrink-0 border-t pt-4">
      <div v-if="user" class="flex items-center justify-between">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-full bg-secondary flex items-center justify-center font-bold text-primary">
            {{ user.full_name.charAt(0) }}
          </div>
          <div>
            <p class="text-sm font-semibold text-foreground">{{ user.full_name }}</p>
            <p class="text-xs text-muted-foreground">{{ user.email }}</p>
          </div>
        </div>
        <button @click="logout" class="p-2 rounded-md text-muted-foreground hover:bg-secondary">
          <LogOut class="h-5 w-5" />
        </button>
      </div>
      <div v-else class="h-10 animate-pulse bg-secondary rounded-md"></div>
    </div>
  </aside>
</template>