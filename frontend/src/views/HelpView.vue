<template>
  <div class="max-w-4xl mx-auto space-y-6">
    <div>
      <h1 class="text-2xl sm:text-3xl font-bold">Помощь</h1>
      <p class="text-muted-foreground mt-2 text-sm sm:text-base">
        Короткое руководство по работе с Plotix-Agro: как добавить поле, запустить спутниковый
        анализ, проверить посевы по фото и правильно читать рекомендации.
      </p>
    </div>

    <Card>
      <CardHeader>
        <CardTitle>Быстрый старт</CardTitle>
      </CardHeader>
      <CardContent class="space-y-3 text-sm text-muted-foreground">
        <ol class="list-decimal pl-5 space-y-2">
          <li>Войдите в аккаунт или зарегистрируйтесь на странице входа.</li>
          <li>В разделе <b class="text-foreground">«Мониторинг»</b> нажмите <b class="text-foreground">«Создать»</b> и обведите поле на карте инструментом «Полигон».</li>
          <li>Укажите название и культуру поля — оно появится в списке слева, а границы отобразятся на карте.</li>
          <li>Нажмите на поле в списке, чтобы открыть карточку и запустить анализ.</li>
          <li>Для проверки по фотографии используйте раздел <b class="text-foreground">«Анализ по фото»</b> в левом меню.</li>
        </ol>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>Спутниковый анализ поля</CardTitle>
      </CardHeader>
      <CardContent class="space-y-4 text-sm text-muted-foreground">
        <p>
          В карточке поля откройте блок <b class="text-foreground">«Детальный AI-анализ»</b>.
          Можно выбрать дату снимка (необязательно) и нажать <b class="text-foreground">«Запустить детальный анализ»</b>.
        </p>
        <ul class="list-disc pl-5 space-y-2">
          <li><b class="text-foreground">Без даты</b> — используется самый свежий доступный снимок Sentinel-2.</li>
          <li><b class="text-foreground">С датой</b> — система подбирает ближайший снимок к выбранной дате (сначала в окне ±45 дней, затем шире).</li>
          <li>По полю рассчитываются индексы <b class="text-foreground">NDVI, EVI, NDWI, VARI</b>, их статистика и гистограммы.</li>
          <li>ИИ учитывает <b class="text-foreground">сезон и дату</b>: зимой низкие значения NDVI/NDWI естественны из-за снега и покоя растений — в этом случае система не ставит критический статус.</li>
          <li>Результат сохраняется в <b class="text-foreground">«Истории анализов»</b> — можно вернуться к прошлым отчётам.</li>
        </ul>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>Анализ по фото</CardTitle>
      </CardHeader>
      <CardContent class="space-y-4 text-sm text-muted-foreground">
        <p>
          Раздел <b class="text-foreground">«Анализ по фото»</b> использует мультимодальную модель ИИ:
          она смотрит на фотографию и даёт заключение о состоянии посевов.
        </p>
        <ul class="list-disc pl-5 space-y-2">
          <li>Загрузите фото поля, растений или всходов (JPEG, PNG, WebP) — можно перетащить файл.</li>
          <li>При желании укажите культуру и комментарий (например, «посевы после дождя»).</li>
          <li>Нажмите <b class="text-foreground">«Проанализировать фото»</b> и дождитесь отчёта.</li>
          <li>В отчёте: общее состояние, что замечено на фото, рекомендации и уверенность модели.</li>
          <li>Для лучшего результата фотографируйте поле при дневном свете, крупно и без сильного размытия.</li>
        </ul>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>Как читать статусы</CardTitle>
      </CardHeader>
      <CardContent class="space-y-3 text-sm">
        <div class="flex items-start gap-3">
          <span class="inline-flex px-3 py-1 rounded-full text-xs font-semibold bg-green-100 text-green-800 border border-green-300 whitespace-nowrap">Здоровое</span>
          <p class="text-muted-foreground">Показатели в норме для культуры и сезона, требуется плановое наблюдение.</p>
        </div>
        <div class="flex items-start gap-3">
          <span class="inline-flex px-3 py-1 rounded-full text-xs font-semibold bg-yellow-100 text-yellow-800 border border-yellow-300 whitespace-nowrap">Требует внимания</span>
          <p class="text-muted-foreground">Есть неоднородность или отклонения — стоит осмотреть поле и проверить влажность/питание.</p>
        </div>
        <div class="flex items-start gap-3">
          <span class="inline-flex px-3 py-1 rounded-full text-xs font-semibold bg-red-100 text-red-800 border border-red-300 whitespace-nowrap">Критическое</span>
          <p class="text-muted-foreground">Выраженный стресс растений или сильная неоднородность — нужна быстрая диагностика и меры.</p>
        </div>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>Частые вопросы</CardTitle>
      </CardHeader>
      <CardContent class="space-y-3 text-sm">
        <details class="border rounded-lg p-3">
          <summary class="font-medium cursor-pointer">Почему анализ зимой показывает низкий NDVI, но статус «Здоровое»?</summary>
          <p class="text-muted-foreground mt-2">
            Зимой растительность находится в покое, а снег сильно отражает свет — низкие NDVI/NDWI в этот период
            являются нормой. Система учитывает дату снимка и не считает это проблемой.
          </p>
        </details>
        <details class="border rounded-lg p-3">
          <summary class="font-medium cursor-pointer">Не видно границ поля на карте</summary>
          <p class="text-muted-foreground mt-2">
            Выберите поле в списке слева — карта приблизится к его границам. Если поле только что создано,
            обновите страницу.
          </p>
        </details>
        <details class="border rounded-lg p-3">
          <summary class="font-medium cursor-pointer">Анализ долго выполняется</summary>
          <p class="text-muted-foreground mt-2">
            Спутниковый анализ занимает несколько секунд: нужно найти подходящий снимок, скачать каналы
            и рассчитать индексы. Статус обновляется автоматически. Если что-то пошло не так, появится сообщение об ошибке.
          </p>
        </details>
        <details class="border rounded-lg p-3">
          <summary class="font-medium cursor-pointer">Можно ли использовать анализ как единственное решение?</summary>
          <p class="text-muted-foreground mt-2">
            Нет. Отчёт и рекомендации ИИ носят справочный характер — окончательные решения по обработке поля
            лучше принимать после осмотра и консультации со специалистом.
          </p>
        </details>
      </CardContent>
    </Card>
  </div>
</template>

<script setup>
import Card from '@/components/ui/Card.vue';
import CardHeader from '@/components/ui/CardHeader.vue';
import CardTitle from '@/components/ui/CardTitle.vue';
import CardContent from '@/components/ui/CardContent.vue';
</script>
