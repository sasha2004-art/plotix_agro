<template>
  <div class="min-h-screen bg-white">
    <!-- Header -->
    <header class="border-b border-gray-200 bg-white sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <div class="flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-8 h-8 text-green-600"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path></svg>
            <span class="text-xl font-bold text-gray-900">Plotix-Agro</span>
          </div>
          <nav class="hidden md:flex items-center gap-8">
            <a href="#features" class="text-gray-600 hover:text-gray-900">Возможности</a>
            <a href="#pricing" class="text-gray-600 hover:text-gray-900">Тарифы</a>
            <a href="#about" class="text-gray-600 hover:text-gray-900">О нас</a>
            <a href="#contact" class="text-gray-600 hover:text-gray-900">Контакты</a>
          </nav>
          <div class="flex items-center gap-3">
            <router-link to="/login" class="px-4 py-2 text-gray-700 hover:text-gray-900 text-sm sm:text-base">Войти</router-link>
            <router-link to="/register" class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 text-sm sm:text-base">
              Попробовать
            </router-link>
          </div>
        </div>
      </div>
    </header>

    <!-- Hero Section -->
    <section class="py-16 sm:py-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto">
        <div class="grid lg:grid-cols-2 gap-12 items-center">
          <div class="text-center lg:text-left">
            <h1 class="text-4xl sm:text-5xl font-bold text-gray-900 leading-tight mb-6">
              Мониторинг полей с помощью ИИ и спутниковых данных
            </h1>
            <p class="text-lg sm:text-xl text-gray-600 mb-8 leading-relaxed">
              Отслеживайте состояние посевов, получайте точные прогнозы и принимайте обоснованные решения для вашего агробизнеса.
            </p>
            <div class="flex flex-col sm:flex-row gap-4 justify-center lg:justify-start">
              <router-link to="/register" class="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium text-center">
                Начать бесплатно
              </router-link>
              <button class="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium flex items-center justify-center gap-2">
                <Play class="w-5 h-5" />
                Смотреть демо
              </button>
            </div>
          </div>
          <div class="relative">
            <div class="aspect-video bg-gradient-to-br from-green-100 to-green-50 rounded-2xl shadow-2xl overflow-hidden">
              <img src="/static/page1.png" alt="Dashboard Preview" class="w-full h-full object-cover" />
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section (Chess Layout) -->
    <section id="features" class="py-16 sm:py-20 px-4 sm:px-6 lg:px-8 bg-gray-50">
      <div class="max-w-7xl mx-auto">
        <div class="text-center mb-12 sm:mb-16">
          <h2 class="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">Возможности платформы</h2>
          <p class="text-lg sm:text-xl text-gray-600">Все инструменты для эффективного управления полями</p>
        </div>

        <!-- Feature 1 -->
        <div class="grid lg:grid-cols-2 gap-12 items-center mb-16 sm:mb-20">
          <div>
            <div class="inline-flex items-center justify-center w-12 h-12 bg-green-100 rounded-lg mb-4">
              <Satellite class="w-6 h-6 text-green-600" />
            </div>
            <h3 class="text-2xl sm:text-3xl font-bold text-gray-900 mb-4">Спутниковый мониторинг</h3>
            <p class="text-base sm:text-lg text-gray-600 mb-6 leading-relaxed">
              Получайте актуальные снимки ваших полей каждые 3-5 дней. Анализируйте индекс NDVI для оценки состояния растительности и выявления проблемных зон на ранних стадиях.
            </p>
            <ul class="space-y-3">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Автоматическое обновление данных</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Исторические данные за 5 лет</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Высокое разрешение снимков</span>
              </li>
            </ul>
          </div>
          <div class="order-first lg:order-last">
            <div class="aspect-video bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-200">
              <img src="/static/satelit_image.png" alt="Satellite Monitoring" class="w-full h-full object-cover" />
            </div>
          </div>
        </div>

        <!-- Feature 2 -->
        <div class="grid lg:grid-cols-2 gap-12 items-center mb-16 sm:mb-20">
          <div class="order-last lg:order-first">
            <div class="aspect-video bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-200 p-4">
              <img src="/static/ai-static.png" alt="AI Analytics" class="w-full h-full object-contain" />
            </div>
          </div>
          <div>
            <div class="inline-flex items-center justify-center w-12 h-12 bg-green-100 rounded-lg mb-4">
              <Brain class="w-6 h-6 text-green-600" />
            </div>
            <h3 class="text-2xl sm:text-3xl font-bold text-gray-900 mb-4">ИИ-аналитика</h3>
            <p class="text-base sm:text-lg text-gray-600 mb-6 leading-relaxed">
              Искусственный интеллект анализирует данные и предоставляет точные прогнозы урожайности, рекомендации по уходу за посевами и предупреждения о потенциальных проблемах.
            </p>
            <ul class="space-y-3">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Прогноз урожайности с точностью 92%</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Раннее обнаружение болезней</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Персонализированные рекомендации</span>
              </li>
            </ul>
          </div>
        </div>

        <!-- Feature 3 -->
        <div class="grid lg:grid-cols-2 gap-12 items-center">
          <div>
            <div class="inline-flex items-center justify-center w-12 h-12 bg-green-100 rounded-lg mb-4">
              <BarChart3 class="w-6 h-6 text-green-600" />
            </div>
            <h3 class="text-2xl sm:text-3xl font-bold text-gray-900 mb-4">Детальная аналитика</h3>
            <p class="text-base sm:text-lg text-gray-600 mb-6 leading-relaxed">
              Визуализируйте данные в удобных графиках и отчетах. Отслеживайте динамику изменений, сравнивайте поля между собой и принимайте решения на основе фактов.
            </p>
            <ul class="space-y-3">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Интерактивные графики и карты</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Экспорт отчетов в PDF/Excel</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-1 flex-shrink-0" />
                <span class="text-gray-700">Подробная инструкция по улучшению качества полей</span>
              </li>
            </ul>
          </div>
          <div class="order-first lg:order-last">
            <div class="aspect-video bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-200 p-4">
              <img src="/static/deep-static.png" alt="Analytics" class="w-full h-full object-contain" />
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Pricing Section -->
    <section id="pricing" class="py-16 sm:py-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto">
        <div class="text-center mb-12 sm:mb-16">
          <h2 class="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">Выберите подходящий тариф</h2>
          <p class="text-lg sm:text-xl text-gray-600">Гибкие планы для любого масштаба бизнеса</p>
        </div>

        <div class="grid md:grid-cols-3 gap-8">
          <!-- Basic Plan -->
          <div class="bg-white border border-gray-200 rounded-2xl p-8 hover:shadow-xl transition-shadow">
            <h3 class="text-2xl font-bold text-gray-900 mb-2">Базовый</h3>
            <p class="text-gray-600 mb-6">Для небольших хозяйств</p>
            <div class="mb-6">
              <span class="text-4xl font-bold text-gray-900">$29</span>
              <span class="text-gray-600">/месяц</span>
            </div>
            <ul class="space-y-4 mb-8">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">До 5 полей</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Спутниковый мониторинг</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Базовая аналитика</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Email поддержка</span>
              </li>
            </ul>
            <button class="w-full px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium">
              Выбрать план
            </button>
          </div>

          <!-- Pro Plan -->
          <div class="bg-green-600 text-white rounded-2xl p-8 shadow-2xl transform md:scale-105 relative">
            <div class="absolute -top-4 left-1/2 -translate-x-1/2 bg-yellow-400 text-gray-900 px-4 py-1 rounded-full text-sm font-medium">
              Популярный
            </div>
            <h3 class="text-2xl font-bold mb-2">Профессиональный</h3>
            <p class="text-green-100 mb-6">Для средних хозяйств</p>
            <div class="mb-6">
              <span class="text-4xl font-bold">$79</span>
              <span class="text-green-100">/месяц</span>
            </div>
            <ul class="space-y-4 mb-8">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-white mt-0.5 flex-shrink-0" />
                <span>До 20 полей</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-white mt-0.5 flex-shrink-0" />
                <span>Спутниковый мониторинг</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-white mt-0.5 flex-shrink-0" />
                <span>ИИ-аналитика и прогнозы</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-white mt-0.5 flex-shrink-0" />
                <span>Приоритетная поддержка</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-white mt-0.5 flex-shrink-0" />
                <span>API доступ</span>
              </li>
            </ul>
            <button class="w-full px-6 py-3 bg-white text-green-600 rounded-lg hover:bg-gray-50 font-medium">
              Выбрать план
            </button>
          </div>

          <!-- Enterprise Plan -->
          <div class="bg-white border border-gray-200 rounded-2xl p-8 hover:shadow-xl transition-shadow">
            <h3 class="text-2xl font-bold text-gray-900 mb-2">Корпоративный</h3>
            <p class="text-gray-600 mb-6">Для крупных хозяйств</p>
            <div class="mb-6">
              <span class="text-4xl font-bold text-gray-900">$199</span>
              <span class="text-gray-600">/месяц</span>
            </div>
            <ul class="space-y-4 mb-8">
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Неограниченно полей</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Все возможности Pro</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Персональный менеджер</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">Кастомизация</span>
              </li>
              <li class="flex items-start gap-3">
                <Check class="w-5 h-5 text-green-600 mt-0.5 flex-shrink-0" />
                <span class="text-gray-700">SLA 99.9%</span>
              </li>
            </ul>
            <button class="w-full px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium">
              Связаться с нами
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer id="contact" class="bg-gray-900 text-gray-300 py-12 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto">
        <div class="grid md:grid-cols-4 gap-8 mb-8">
          <div>
            <div class="flex items-center gap-2 mb-4">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="w-6 h-6 text-green-500"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"></path><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"></path></svg>
              <span class="text-xl font-bold text-white">Plotix-Agro</span>
            </div>
            <p class="text-sm leading-relaxed">
              Современная платформа для мониторинга сельскохозяйственных полей с помощью ИИ и спутниковых данных
            </p>
          </div>
          <div>
            <h4 class="font-semibold text-white mb-4">Продукт</h4>
            <ul class="space-y-2 text-sm">
              <li><a href="#features" class="hover:text-white">Возможности</a></li>
              <li><a href="#pricing" class="hover:text-white">Тарифы</a></li>
              <li><a href="#" class="hover:text-white">API</a></li>
              <li><a href="#" class="hover:text-white">Документация</a></li>
            </ul>
          </div>
          <div id="about">
            <h4 class="font-semibold text-white mb-4">Компания</h4>
            <ul class="space-y-2 text-sm">
              <li><a href="#" class="hover:text-white">О нас</a></li>
              <li><a href="#" class="hover:text-white">Блог</a></li>
              <li><a href="#" class="hover:text-white">Карьера</a></li>
              <li><a href="#" class="hover:text-white">Контакты</a></li>
            </ul>
          </div>
          <div>
            <h4 class="font-semibold text-white mb-4">Поддержка</h4>
            <ul class="space-y-2 text-sm">
              <li><a href="#" class="hover:text-white">Центр помощи</a></li>
              <li><a href="#" class="hover:text-white">Условия использования</a></li>
              <li><a href="#" class="hover:text-white">Политика конфиденциальности</a></li>
            </ul>
          </div>
        </div>
        <div class="border-t border-gray-800 pt-8 flex flex-col md:flex-row justify-between items-center gap-4">
          <p class="text-sm">© 2025 Plotix-Agro. Все права защищены.</p>
          <div class="flex items-center gap-4">
            <a href="#" class="hover:text-white"><Mail class="w-5 h-5" /></a>
            <a href="#" class="hover:text-white"><Phone class="w-5 h-5" /></a>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { Play, Satellite, Brain, BarChart3, Check, Mail, Phone } from 'lucide-vue-next'
</script>

<style scoped>
html {
  scroll-behavior: smooth;
}
</style>