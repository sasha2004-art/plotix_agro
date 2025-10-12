import { createRouter, createWebHistory } from 'vue-router';
import LandingView from '../views/LandingView.vue';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import DashboardView from '../views/DashboardView.vue';
import NotFoundView from '../views/NotFoundView.vue';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'landing', component: LandingView },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/register', name: 'register', component: RegisterView },
    { 
      path: '/dashboard', 
      name: 'dashboard', 
      component: DashboardView,
      // В дальнейшем здесь будет meta: { requiresAuth: true }
    },
    // Страница 404
    { path: '/:catchAll(.*)', name: 'NotFound', component: NotFoundView }
  ],
});

export default router;