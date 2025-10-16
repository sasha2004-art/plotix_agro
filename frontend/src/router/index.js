// frontend/src/router/index.js

import { createRouter, createWebHistory } from 'vue-router';
import LandingView from '../views/LandingView.vue';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import DashboardView from '../views/DashboardView.vue';
import DashboardLayout from '../layouts/DashboardLayout.vue';
import NotFoundView from '../views/NotFoundView.vue';
import ServerErrorView from '../views/ServerErrorView.vue';

// --- ИМПОРТИРУЙТЕ НОВЫЙ КОМПОНЕНТ ---
import SettingsView from '../views/SettingsView.vue';

const routes = [
  // ... (существующие маршруты для Landing, Login, Register)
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
    component: DashboardLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: DashboardView,
      },
      // --- ДОБАВЬТЕ ЭТОТ ОБЪЕКТ В МАССИВ children ---
      {
        path: 'settings', // -> будет доступен по /dashboard/settings
        name: 'Settings',
        component: SettingsView,
      },
    ],
  },
  // ... (существующие маршруты для ошибок)
  {
    path: '/500',
    name: 'ServerError',
    component: ServerErrorView,
  },
  { 
    path: '/:pathMatch(.*)*',
    name: 'NotFound', 
    component: NotFoundView 
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// ... (существующий код router.beforeEach)
router.beforeEach((to, from, next) => {
  const loggedIn = localStorage.getItem('access_token');

  if (to.matched.some(record => record.meta.requiresAuth) && !loggedIn) {
    next('/login');
  } else {
    next();
  }
});


export default router;