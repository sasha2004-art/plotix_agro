// frontend/src/router/index.js

import { createRouter, createWebHistory } from 'vue-router';
import LandingView from '../views/LandingView.vue';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import MonitoringView from '../views/MonitoringView.vue';
import PhotoAnalysisView from '../views/PhotoAnalysisView.vue';
import HelpView from '../views/HelpView.vue';
import MonitoringLayout from '../layouts/MonitoringLayout.vue';
import NotFoundView from '../views/NotFoundView.vue';
import ServerErrorView from '../views/ServerErrorView.vue';
import PresentationView from '../views/PresentationView.vue';
import PresentationRemoteView from '../views/PresentationRemoteView.vue'; // <-- ДОБАВЛЕНО
import SettingsView from '../views/SettingsView.vue';

const routes = [
  {
    path: '/presentation',
    name: 'Presentation',
    component: PresentationView,
    meta: { requiresAuth: true },
  },
  // --- НОВЫЙ МАРШРУТ ДЛЯ ПУЛЬТА ---
  {
    path: '/presentation/remote',
    name: 'PresentationRemote',
    component: PresentationRemoteView,
    meta: { requiresAuth: true },
  },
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
    path: '/monitoring',
    component: MonitoringLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Monitoring',
        component: MonitoringView,
      },
      {
        path: 'photo',
        name: 'PhotoAnalysis',
        component: PhotoAnalysisView,
      },
      {
        path: 'settings', // -> будет доступен по /dashboard/settings
        name: 'Settings',
        component: SettingsView,
      },
      {
        path: 'help',
        name: 'Help',
        component: HelpView,
      },
    ],
  },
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

router.beforeEach((to, from, next) => {
  const loggedIn = localStorage.getItem('access_token');

  if (to.matched.some(record => record.meta.requiresAuth) && !loggedIn) {
    next('/login');
  } else {
    next();
  }
});

export default router;