<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import authService from '../services/authService';

// Я добавил базовые компоненты для демонстрации.
// В реальности их нужно будет создать с помощью `npx shadcn-vue@latest add`
import Button from '@/components/ui/Button.vue'; // Импортируем компонент по умолчанию
import Card from '@/components/ui/Card.vue';
import CardContent from '@/components/ui/CardContent.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';

const router = useRouter();
const email = ref('');
const password = ref('');
const error = ref(null);

const handleLogin = async () => {
  try {
    const response = await authService.login({
      email: email.value,
      password: password.value,
    });
    localStorage.setItem('access_token', response.data.access_token);
    router.push('/monitoring');
  } catch (err) {
    error.value = 'Не удалось войти. Проверьте email и пароль.';
    console.error(err);
  }
};
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-background p-4">
    <Card class="w-full max-w-sm">
      <CardHeader>
        <CardTitle class="text-2xl">
          С возвращением!
        </CardTitle>
        <CardDescription>
          Введите ваш email и пароль для входа в аккаунт.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form @submit.prevent="handleLogin" class="grid gap-4">
          <div class="grid gap-2">
            <Label for="email">Email</Label>
            <Input
              id="email"
              v-model="email"
              type="email"
              placeholder="m@example.com"
              required
            />
          </div>
          <div class="grid gap-2">
            <Label for="password">Пароль</Label>
            <Input id="password" v-model="password" type="password" required />
          </div>
          <div v-if="error" class="text-sm text-red-500">
            {{ error }}
          </div>
          <Button type="submit" class="w-full">
            Войти
          </Button>
        </form>
         <div class="mt-4 text-center text-sm">
          Нет аккаунта?
          <router-link to="/register" class="underline">
            Зарегистрироваться
          </router-link>
        </div>
      </CardContent>
    </Card>
  </div>
</template>