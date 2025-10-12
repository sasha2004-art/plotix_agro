<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router';
import authService from '../services/authService'

import Button from '@/components/ui/Button.vue';
import Card from '@/components/ui/Card.vue';
import CardContent from '@/components/ui/CardContent.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';

const router = useRouter();
const fullName = ref('');
const email = ref('');
const password = ref('');
const error = ref(null);

const handleRegister = async () => {
  // Объект с данными для отправки
  const userData = {
    full_name: fullName.value,
    email: email.value,
    password: password.value,
  };

  // !!! ВОТ КЛЮЧЕВАЯ СТРОКА ДЛЯ ДИАГНОСТИКИ !!!
  console.log('Отправляю на сервер:', userData);

  try {
    // Отправляем подготовленный объект
    await authService.register(userData);
    router.push('/login');
  } catch (err) {
    if (err.response && err.response.data) {
      console.error('Ошибка валидации от сервера:', err.response.data);
      const detail = err.response.data.detail || 'Проверьте введенные данные.';
      error.value = `Ошибка: ${detail}`;
    } else {
      error.value = 'Произошла сетевая ошибка. Попробуйте снова.';
      console.error(err);
    }
  }
};
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-background p-4">
    <Card class="w-full max-w-sm">
      <CardHeader>
        <CardTitle class="text-2xl">
          Создание аккаунта
        </CardTitle>
        <CardDescription>
          Введите ваши данные для начала работы.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form @submit.prevent="handleRegister" class="grid gap-4">
          <div class="grid gap-2">
            <Label for="full-name">Полное имя</Label>
            <Input id="full-name" v-model="fullName" placeholder="Иван Иванов" required />
          </div>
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
            Создать аккаунт
          </Button>
        </form>
         <div class="mt-4 text-center text-sm">
          Уже есть аккаунт?
          <router-link to="/login" class="underline">
            Войти
          </router-link>
        </div>
      </CardContent>
    </Card>
  </div>
</template>