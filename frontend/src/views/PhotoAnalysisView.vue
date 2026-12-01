<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold">Анализ по фото</h1>
      <p class="text-muted-foreground mt-2 text-sm sm:text-base">
        Загрузите фотографию поля, посевов или растений — ИИ-агроном оценит состояние,
        найдёт возможные проблемы и даст рекомендации.
      </p>
    </div>

    <Card>
      <CardHeader>
        <CardTitle>Фотография поля</CardTitle>
        <CardDescription>JPEG, PNG или WebP, до 15 МБ. Можно перетащить файл в область ниже.</CardDescription>
      </CardHeader>
      <CardContent class="space-y-5">
        <div
          class="border-2 border-dashed rounded-lg p-6 text-center cursor-pointer hover:bg-secondary/40 transition-colors"
          @click="fileInput?.click()"
          @dragover.prevent
          @drop.prevent="onDrop"
        >
          <input
            ref="fileInput"
            type="file"
            accept="image/*"
            class="hidden"
            @change="onFileChange"
          />
          <img
            v-if="previewUrl"
            :src="previewUrl"
            alt="Предпросмотр фото поля"
            class="mx-auto max-h-80 rounded-lg object-contain"
          />
          <div v-else class="flex flex-col items-center gap-2 text-muted-foreground">
            <Upload class="h-10 w-10" />
            <p class="font-medium text-foreground">Нажмите, чтобы выбрать фото</p>
            <p class="text-xs">или перетащите изображение сюда</p>
          </div>
        </div>

        <div class="grid sm:grid-cols-2 gap-4">
          <div>
            <Label for="photoCrop">Культура (необязательно)</Label>
            <Input id="photoCrop" v-model="crop" placeholder="Например, Пшеница" class="mt-1" />
          </div>
          <div>
            <Label for="photoNote">Комментарий (необязательно)</Label>
            <Input id="photoNote" v-model="note" placeholder="Что важно учесть?" class="mt-1" />
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-3">
          <Button @click="analyze" :disabled="!selectedFile || isLoading">
            {{ isLoading ? 'Анализируем...' : 'Проанализировать фото' }}
          </Button>
          <Button v-if="selectedFile" variant="ghost" @click="resetPhoto" :disabled="isLoading">
            Очистить
          </Button>
          <span v-if="isLoading" class="text-sm text-muted-foreground">ИИ изучает фотографию...</span>
        </div>

        <p v-if="error" class="text-sm text-destructive">{{ error }}</p>
      </CardContent>
    </Card>

    <Card v-if="report">
      <CardHeader>
        <div class="flex flex-wrap items-center justify-between gap-3">
          <CardTitle>Отчёт по фото</CardTitle>
          <span
            :class="['inline-flex items-center px-3 py-1 rounded-full text-sm font-semibold border', statusInfo.class]"
          >
            {{ statusInfo.text }}
          </span>
        </div>
      </CardHeader>
      <CardContent class="space-y-5">
        <div>
          <h3 class="font-semibold mb-1">Выводы:</h3>
          <p class="text-muted-foreground text-sm sm:text-base">{{ report.summary }}</p>
        </div>

        <div v-if="report.detected_issues?.length">
          <h3 class="font-semibold mb-2">Что замечено на фото:</h3>
          <ul class="list-disc pl-5 space-y-1 text-sm text-muted-foreground">
            <li v-for="(issue, i) in report.detected_issues" :key="i">{{ issue }}</li>
          </ul>
        </div>

        <div v-if="report.recommendations?.length">
          <h3 class="font-semibold mb-2">Рекомендации:</h3>
          <ul class="list-disc pl-5 space-y-1 text-sm text-muted-foreground">
            <li v-for="(rec, i) in report.recommendations" :key="i">{{ rec }}</li>
          </ul>
        </div>

        <p v-if="report.confidence" class="text-xs text-muted-foreground">
          Уверенность модели: {{ report.confidence }}
        </p>
      </CardContent>
    </Card>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue';
import { Upload } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardDescription from '@/components/ui/CardDescription.vue';
import CardContent from '@/components/ui/CardContent.vue';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Label from '@/components/ui/Label.vue';
import analysisService from '@/services/analysisService';

const fileInput = ref(null);
const selectedFile = ref(null);
const previewUrl = ref('');
const crop = ref('');
const note = ref('');
const isLoading = ref(false);
const error = ref('');
const report = ref(null);

const statusInfo = computed(() => {
  switch (report.value?.health_status) {
    case 'GOOD':
      return { text: 'Хорошее состояние', class: 'bg-green-100 text-green-800 border-green-300' };
    case 'POOR':
      return { text: 'Критическое состояние', class: 'bg-red-100 text-red-800 border-red-300' };
    case 'NEEDS_ATTENTION':
    default:
      return { text: 'Требует внимания', class: 'bg-yellow-100 text-yellow-800 border-yellow-300' };
  }
});

const setFile = (file) => {
  if (!file) return;
  if (!file.type.startsWith('image/')) {
    error.value = 'Пожалуйста, выберите файл изображения.';
    return;
  }
  error.value = '';
  report.value = null;
  selectedFile.value = file;
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
  previewUrl.value = URL.createObjectURL(file);
};

const onFileChange = (event) => {
  setFile(event.target.files?.[0]);
};

const onDrop = (event) => {
  setFile(event.dataTransfer?.files?.[0]);
};

const resetPhoto = () => {
  selectedFile.value = null;
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
  previewUrl.value = '';
  report.value = null;
  error.value = '';
  if (fileInput.value) fileInput.value.value = '';
};

const compressImage = (file) => new Promise((resolve) => {
  if (!file.type.startsWith('image/') || file.size < 900 * 1024) {
    resolve(file);
    return;
  }
  const img = new Image();
  const url = URL.createObjectURL(file);
  img.onload = () => {
    URL.revokeObjectURL(url);
    const maxSide = 1600;
    let { width, height } = img;
    if (width > maxSide || height > maxSide) {
      const scale = Math.min(maxSide / width, maxSide / height);
      width = Math.round(width * scale);
      height = Math.round(height * scale);
    }
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    canvas.getContext('2d').drawImage(img, 0, 0, width, height);
    canvas.toBlob((blob) => {
      if (!blob) {
        resolve(file);
        return;
      }
      const name = (file.name || 'photo').replace(/\.[^.]+$/, '') + '.jpg';
      resolve(new File([blob], name, { type: 'image/jpeg' }));
    }, 'image/jpeg', 0.85);
  };
  img.onerror = () => {
    URL.revokeObjectURL(url);
    resolve(file);
  };
  img.src = url;
});

const analyze = async () => {
  if (!selectedFile.value) return;
  isLoading.value = true;
  error.value = '';
  report.value = null;
  try {
    const fileToSend = await compressImage(selectedFile.value);
    const response = await analysisService.analyzePhoto(fileToSend, crop.value.trim(), note.value.trim());
    report.value = response.data;
  } catch (err) {
    const detail = err?.response?.data?.detail;
    error.value = typeof detail === 'string' ? detail : 'Не удалось проанализировать фото. Попробуйте ещё раз.';
  } finally {
    isLoading.value = false;
  }
};

onUnmounted(() => {
  if (previewUrl.value) URL.revokeObjectURL(previewUrl.value);
});
</script>
