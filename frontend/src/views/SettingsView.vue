<script setup>
import { ref, onMounted } from 'vue';
import { User, Shield, CreditCard, Users } from 'lucide-vue-next';
import Button from '@/components/ui/Button.vue';
import Card from '@/components/ui/Card.vue';
import CardContent from '@/components/ui/CardContent.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';
import userService from '@/services/userService';

const activeTab = ref('profile');
const user = ref({
  full_name: '',
  email: ''
});
const isLoading = ref(true);

const fetchUser = async () => {
  try {
    isLoading.value = true;
    const response = await userService.getMe();
    user.value = response.data;
  } catch (error) {
    console.error("Не удалось получить данные пользователя:", error);
  } finally {
    isLoading.value = false;
  }
};

onMounted(fetchUser);

const tabs = [
  { id: 'profile', name: 'Профиль', icon: User },
  { id: 'security', name: 'Безопасность', icon: Shield },
  { id: 'subscription', name: 'Подписка', icon: CreditCard },
  { id: 'team', name: 'Команда', icon: Users },
];

const tabClass = (tabId) => {
  return [
    'flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors w-full',
    activeTab.value === tabId
      ? 'bg-muted text-primary'
      : 'text-muted-foreground hover:bg-muted/50'
  ];
};
</script>

<template>
  <div class="flex h-full flex-col gap-6">
    <h1 class="text-3xl font-bold">Настройки</h1>

    <div class="grid grid-cols-1 md:grid-cols-4 gap-6 flex-grow">
      <!-- Settings Menu -->
      <aside class="md:col-span-1">
        <nav class="flex flex-row md:flex-col gap-1 overflow-x-auto md:overflow-x-visible pb-2 md:pb-0">
          <button v-for="tab in tabs" :key="tab.id" @click="activeTab = tab.id" :class="tabClass(tab.id)">
            <component :is="tab.icon" class="h-4 w-4 flex-shrink-0" />
            <span class="whitespace-nowrap">{{ tab.name }}</span>
          </button>
        </nav>
      </aside>

      <!-- Settings Content -->
      <main class="md:col-span-3">
        <!-- Profile Section -->
        <div v-if="activeTab === 'profile'">
          <Card>
            <CardHeader>
              <CardTitle>Профиль</CardTitle>
            </CardHeader>
            <CardContent class="space-y-6">
              <div class="flex items-center gap-4">
                <div class="w-16 h-16 sm:w-20 sm:h-20 rounded-full bg-secondary flex items-center justify-center font-bold text-xl sm:text-2xl text-primary">
                  {{ user.full_name.charAt(0) }}
                </div>
                <Button variant="outline">Изменить фото</Button>
              </div>
              <div class="space-y-2">
                <Label for="fullName">Полное имя</Label>
                <Input id="fullName" v-model="user.full_name" />
              </div>
              <div class="space-y-2">
                <Label for="email">Email</Label>
                <div class="relative">
                  <Input id="email" :value="user.email" disabled class="pr-8" />
                  <span class="absolute inset-y-0 right-2 flex items-center text-muted-foreground">*</span>
                </div>
              </div>
              <Button>Сохранить изменения</Button>
            </CardContent>
          </Card>
        </div>

        <!-- Security Section -->
        <div v-if="activeTab === 'security'">
          <Card>
            <CardHeader>
              <CardTitle>Безопасность</CardTitle>
            </CardHeader>
            <CardContent class="space-y-6">
              <div class="space-y-2">
                <Label for="currentPassword">Текущий пароль</Label>
                <Input id="currentPassword" type="password" />
              </div>
              <div class="space-y-2">
                <Label for="newPassword">Новый пароль</Label>
                <Input id="newPassword" type="password" />
              </div>
              <div class="space-y-2">
                <Label for="confirmPassword">Подтвердите новый пароль</Label>
                <Input id="confirmPassword" type="password" />
              </div>
              <Button>Изменить пароль</Button>
            </CardContent>
          </Card>
        </div>

        <!-- Subscription Section -->
        <div v-if="activeTab === 'subscription'" class="space-y-6">
           <Card>
              <CardHeader>
                <CardTitle>Текущий тариф</CardTitle>
              </CardHeader>
              <CardContent class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                <div>
                  <p class="font-semibold text-lg">Профессиональный</p>
                  <p class="text-muted-foreground">$99/месяц - До 50 полей</p>
                </div>
                <Button>Сменить тариф</Button>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Платежные данные</CardTitle>
              </CardHeader>
              <CardContent class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                <div class="flex items-center gap-4">
                    <CreditCard class="h-8 w-8 text-muted-foreground"/>
                    <div>
                        <p class="font-mono">**** **** **** 4242</p>
                        <p class="text-sm text-muted-foreground">Истекает 12/25</p>
                    </div>
                </div>
                <Button variant="outline">Изменить</Button>
              </CardContent>
            </Card>

             <Card>
              <CardHeader>
                <CardTitle>История платежей</CardTitle>
              </CardHeader>
              <CardContent class="space-y-4">
                <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2" v-for="i in 3" :key="i">
                    <div>
                        <p class="font-medium">$99.00</p>
                        <p class="text-sm text-muted-foreground">1 мая 2024</p>
                    </div>
                    <Button variant="link">Скачать инвойс</Button>
                </div>
              </CardContent>
            </Card>
        </div>

        <!-- Team Section -->
        <div v-if="activeTab === 'team'">
           <Card>
            <CardHeader class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
              <CardTitle>Команда</CardTitle>
               <Button>Пригласить пользователя</Button>
            </CardHeader>
            <CardContent class="space-y-4">
                <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 p-2 rounded-md hover:bg-muted/50">
                    <div class="flex items-center gap-4">
                        <div class="w-10 h-10 rounded-full bg-secondary flex items-center justify-center font-semibold flex-shrink-0">ИИ</div>
                        <div>
                            <p class="font-medium">Иван Иванов</p>
                            <p class="text-sm text-muted-foreground">ivan@example.com</p>
                        </div>
                    </div>
                    <p class="text-sm font-medium mt-2 sm:mt-0">Администратор</p>
                </div>
                 <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2 p-2 rounded-md hover:bg-muted/50">
                    <div class="flex items-center gap-4">
                        <div class="w-10 h-10 rounded-full bg-secondary flex items-center justify-center font-semibold flex-shrink-0">МП</div>
                        <div>
                            <p class="font-medium">Мария Петрова</p>
                            <p class="text-sm text-muted-foreground">maria@example.com</p>
                        </div>
                    </div>
                    <p class="text-sm text-muted-foreground mt-2 sm:mt-0">Агроном</p>
                </div>
            </CardContent>
          </Card>
        </div>

      </main>
    </div>
  </div>
</template>