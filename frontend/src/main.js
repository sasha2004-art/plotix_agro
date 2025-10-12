import { createApp } from 'vue'
import App from './App.vue'
import router from './router' // <-- импортируем роутер

const app = createApp(App)

app.use(router) // <-- используем роутер

app.mount('#app')