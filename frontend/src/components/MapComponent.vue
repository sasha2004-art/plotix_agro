<template>
  <div ref="mapContainer" class="w-full h-full" />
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

const mapContainer = ref(null);
let map = null;
let draw = null;

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

// --- НОВАЯ ФУНКЦИЯ: Приближение к полям ---
const zoomToFields = (fieldsToZoom) => {
  if (!map || fieldsToZoom.length === 0) return;

  // Создаем объект границ
  const bounds = new mapboxgl.LngLatBounds();

  // Расширяем границы, чтобы включить каждое поле
  fieldsToZoom.forEach(field => {
    // GeoJSON полигон состоит из массива колец, где первое кольцо - внешняя граница.
    // Каждое кольцо - это массив точек [lng, lat].
    const coordinates = field.geometry.coordinates[0];
    coordinates.forEach(coord => {
      bounds.extend(coord);
    });
  });

  // Применяем границы к карте
  map.fitBounds(bounds, {
    padding: 100, // Отступ в пикселях, чтобы поля не прилипали к краям
    maxZoom: 15,   // Максимальный уровень приближения
    duration: 1000 // Длительность анимации в мс
  });
};

onMounted(() => {
  if (mapContainer.value) {
    map = new mapboxgl.Map({
      container: mapContainer.value,
      style: 'mapbox://styles/mapbox/satellite-streets-v12',
      center: [-98.5795, 39.8283], // Начальный центр, будет изменен
      zoom: 3,
    });

    draw = new MapboxDraw({
      displayControlsDefault: false,
      controls: { polygon: true, trash: true },
      defaultMode: 'draw_polygon',
    });

    map.addControl(draw, 'top-right');
    map.addControl(new mapboxgl.NavigationControl(), 'top-right');

    map.on('draw.create', (e) => {
      emit('polygon-drawn', e.features[0].geometry);
      draw.deleteAll();
    });
    
    map.on('load', () => {
      map.addSource('user-fields-source', {
        type: 'geojson',
        data: { type: 'FeatureCollection', features: [] }
      });
      map.addLayer({
        id: 'user-fields-fill-layer',
        type: 'fill',
        source: 'user-fields-source',
        paint: { 'fill-color': '#4ade80', 'fill-opacity': 0.5 },
      });
      map.addLayer({
        id: 'user-fields-outline-layer',
        type: 'line',
        source: 'user-fields-source',
        paint: { 'line-color': '#16a34a', 'line-width': 2 },
      });

      // Если поля уже были загружены к моменту инициализации карты,
      // сразу отрисовываем и приближаемся к ним.
      if (props.fields.length > 0) {
        drawExistingFields(props.fields);
        zoomToFields(props.fields);
      }
    });
  }
});

const drawExistingFields = (fieldsToDraw) => {
  if (!map || !map.getSource('user-fields-source')) return;

  const geojson = {
    type: 'FeatureCollection',
    features: fieldsToDraw.map(field => ({
      type: 'Feature',
      geometry: field.geometry,
      properties: { id: field.id, name: field.name },
    })),
  };

  map.getSource('user-fields-source').setData(geojson);
};

// --- ОБНОВЛЕННЫЙ WATCHER ---
watch(() => props.fields, (newFields, oldFields) => {
  drawExistingFields(newFields);
  
  // Приближаемся к полям только если это первая загрузка данных (oldFields был пуст)
  if (newFields.length > 0 && oldFields.length === 0) {
    zoomToFields(newFields);
  }
}, { deep: true });

onUnmounted(() => {
  if (map) {
    map.remove();
  }
});
</script>