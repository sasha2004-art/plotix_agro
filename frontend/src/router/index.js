import { createRouter, createWebHistory } from 'vue-router';
import LandingView from '../views/LandingView.vue';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import DashboardView from '../views/DashboardView.vue';
import DashboardLayout from '../layouts/DashboardLayout.vue'; // <-- Импортируем лейаут

const routes = [
  {
    path: '/',
    name: 'Landing',
    component: LandingView,
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterView,
  },
  {
    path: '/dashboard',
    component: DashboardLayout, // <-- Используем лейаут как родительский компонент
    meta: { requiresAuth: true }, // <-- Защищаем все дочерние роуты
    children: [
      {
        path: '', // <-- Пустой path означает, что это /dashboard
        name: 'Dashboard',
        component: DashboardView,
      },
      // Другие страницы дашборда можно будет добавить сюда
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Navigation Guard
router.beforeEach((to, from, next) => {
  const loggedIn = localStorage.getItem('access_token');

  if (to.matched.some(record => record.meta.requiresAuth) && !loggedIn) {
    // Если роут требует авторизации и токена нет, перенаправляем на /login
    next('/login');
  } else {
    // В противном случае, продолжаем навигацию
    next();
  }
});

export default router;