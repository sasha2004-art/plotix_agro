<template>
  <div ref="mapContainer" class="w-full h-full rounded-lg" />
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import mapboxgl from 'mapbox-gl';
import MapboxDraw from '@mapbox/mapbox-gl-draw';
import 'mapbox-gl/dist/mapbox-gl.css';
import '@mapbox/mapbox-gl-draw/dist/mapbox-gl-draw.css';

const props = defineProps({
  fields: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(['polygon-drawn']);

// Эта ref будет ссылаться на DOM-элемент для карты
const mapContainer = ref(null);

// Здесь будут храниться экземпляры карты и инструмента рисования
let map = null;
let draw = null;

// Устанавливаем токен доступа Mapbox
mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

// Пользовательские стили для инструмента рисования
const drawStyles = [
    { "id": "gl-draw-line", "type": "line", "filter": ["all", ["==", "$type", "LineString"], ["!=", "mode", "static"]], "layout": { "line-cap": "round", "line-join": "round" }, "paint": { "line-color": "#D20C0C", "line-dasharray": [0.2, 2], "line-width": 2 } },
    { "id": "gl-draw-polygon-and-line-vertex-stroke-inactive", "type": "circle", "filter": ["all", ["==", "meta", "vertex"], ["==", "$type", "Point"], ["!=", "mode", "static"]], "paint": { "circle-radius": 5, "circle-color": "#fff" } },
    { "id": "gl-draw-polygon-and-line-vertex-inactive", "type": "circle", "filter": ["all", ["==", "meta", "vertex"], ["==", "$type", "Point"], ["!=", "mode", "static"]], "paint": { "circle-radius": 3, "circle-color": "#D20C0C" } },
    { "id": "gl-draw-polygon-fill", "type": "fill", "filter": ["all", ["==", "$type", "Polygon"], ["!=", "mode", "static"]], "paint": { "fill-color": "#D20C0C", "fill-outline-color": "#D20C0C", "fill-opacity": 0.1 } },
    { "id": "gl-draw-polygon-stroke-active", "type": "line", "filter": ["all", ["==", "$type", "Polygon"], ["!=", "mode", "static"]], "layout": { "line-cap": "round", "line-join": "round" }, "paint": { "line-color": "#D20C0C", "line-dasharray": [0.2, 2], "line-width": 2 } }
];

// onMounted - единственно правильное место для инициализации карты,
// так как он гарантирует, что DOM-дерево готово.
onMounted(() => {
  if (mapContainer.value) {
    map = new mapboxgl.Map({
      container: mapContainer.value, // Теперь это гарантированно HTMLElement
      style: 'mapbox://styles/mapbox/satellite-streets-v12',
      center: [-98.5795, 39.8283],
      zoom: 3,
    });

    draw = new MapboxDraw({
      displayControlsDefault: false,
      controls: { polygon: true, trash: true },
      defaultMode: 'draw_polygon',
      styles: drawStyles
    });

    map.addControl(draw, 'top-right');
    map.addControl(new mapboxgl.NavigationControl(), 'top-right');

    map.on('draw.create', (e) => {
      emit('polygon-drawn', e.features[0].geometry);
      draw.deleteAll();
    });

    // Ждем полной загрузки стилей карты, прежде чем добавлять слои
    map.on('load', () => {
      // Добавляем пустой источник данных для наших полей
      map.addSource('user-fields-source', {
        type: 'geojson',
        data: {
          type: 'FeatureCollection',
          features: []
        }
      });

      // Добавляем слои для визуализации данных из источника
      map.addLayer({
        id: 'user-fields-fill-layer',
        type: 'fill',
        source: 'user-fields-source',
        paint: { 'fill-color': '#088', 'fill-opacity': 0.4 },
      });
      map.addLayer({
        id: 'user-fields-outline-layer',
        type: 'line',
        source: 'user-fields-source',
        paint: { 'line-color': '#000', 'line-width': 2 },
      });

      // Делаем первичную отрисовку полей.
      // props.fields к этому моменту уже могут содержать данные.
      drawExistingFields(props.fields);
    });
  }
});

// Функция для обновления данных на карте
const drawExistingFields = (fieldsToDraw) => {
  // Защита: выполняем только если карта и источник данных уже созданы
  if (!map || !map.getSource('user-fields-source')) {
    return;
  }

  const geojson = {
    type: 'FeatureCollection',
    features: fieldsToDraw.map(field => ({
      type: 'Feature',
      geometry: field.geometry,
      properties: { id: field.id, name: field.name },
    })),
  };

  // Эффективно обновляем данные существующего источника
  map.getSource('user-fields-source').setData(geojson);
};

// Этот watcher теперь просто реагирует на изменение props
watch(() => props.fields, (newFields) => {
  // Он просто вызывает функцию отрисовки. Защита от ошибок находится внутри.
  drawExistingFields(newFields);
}, {
  deep: true // Важно для отслеживания изменений в массиве объектов
});

// Очищаем ресурсы карты при уничтожении компонента
onUnmounted(() => {
  if (map) {
    map.remove();
  }
});
</script>

<style>
/* Стили для кнопок можно оставить без изменений */
.mapboxgl-ctrl-group:not(:empty) {
    box-shadow: 0 0 0 2px rgba(0,0,0,.1);
}
.mapboxgl-ctrl-group button {
    width: 30px;
    height: 30px;
}
</style>