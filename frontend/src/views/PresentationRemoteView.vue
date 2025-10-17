<script setup>
import { onMounted, onUnmounted, ref } from 'vue';
import { ChevronLeft, ChevronRight, Wifi, WifiOff } from 'lucide-vue-next';
import websocketService from '@/services/websocketService';
import Button from '@/components/ui/Button.vue';

const isConnected = ref(websocketService.isConnected);

const sendCommand = (action) => {
  websocketService.sendMessage({ action });
};

onMounted(() => {
  websocketService.connect();
});

onUnmounted(() => {
  websocketService.disconnect();
});
</script>

<template>
  <div class="w-full h-screen bg-gray-900 text-white flex flex-col items-center justify-center p-4 touch-manipulation">
    <div class="text-center mb-12">
      <div class="flex items-center justify-center gap-2 mb-2 text-gray-400">
        <template v-if="isConnected">
          <Wifi class="h-5 w-5 text-green-400" />
          <span>Подключено</span>
        </template>
        <template v-else>
          <WifiOff class="h-5 w-5 text-red-400" />
          <span>Нет подключения</span>
        </template>
      </div>
      <h1 class="text-3xl font-bold">Пульт управления</h1>
      <p class="text-gray-400">Plotix-Agro</p>
    </div>

    <div class="w-full max-w-xs flex justify-between items-center">
      <Button 
        @click="sendCommand('presentation_prev')"
        class="w-32 h-32 rounded-full bg-gray-800 hover:bg-gray-700 active:bg-gray-600 transition-colors"
        aria-label="Previous Slide"
      >
        <ChevronLeft class="h-16 w-16" />
      </Button>
      
      <Button 
        @click="sendCommand('presentation_next')"
        class="w-32 h-32 rounded-full bg-gray-800 hover:bg-gray-700 active:bg-gray-600 transition-colors"
        aria-label="Next Slide"
      >
        <ChevronRight class="h-16 w-16" />
      </Button>
    </div>

    <div class="mt-12 text-center text-gray-500 text-sm">
      <p>Держите эту страницу открытой на телефоне для управления презентацией.</p>
    </div>
  </div>
</template>

<style scoped>
/* Предотвращает случайное выделение текста и другие нежелательные действия на мобильных устройствах */
.touch-manipulation {
  -webkit-touch-callout: none;
  -webkit-user-select: none;
  -khtml-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
  user-select: none;
  -webkit-tap-highlight-color: transparent;
}
</style>
