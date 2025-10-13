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

const mapContainer = ref(null);
let map = null;
let draw = null;

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

onMounted(() => {
  map = new mapboxgl.Map({
    container: mapContainer.value,
    style: 'mapbox://styles/mapbox/satellite-streets-v12',
    center: [-98.5795, 39.8283], // центр США
    zoom: 3,
  });

  draw = new MapboxDraw({
    displayControlsDefault: false,
    controls: {
      polygon: true,
      trash: true,
    },
    defaultMode: 'draw_polygon',
  });

  map.addControl(draw, 'top-right');
  map.addControl(new mapboxgl.NavigationControl(), 'top-right');


  map.on('draw.create', (e) => {
    const geometry = e.features[0].geometry;
    emit('polygon-drawn', geometry);
    draw.deleteAll(); // Очищаем инструмент рисования
  });
  
  // Добавляем существующие поля при загрузке карты
  map.on('load', () => {
    drawExistingFields(props.fields);
  });
});

const drawExistingFields = (fieldsToDraw) => {
  if (!map || !map.isStyleLoaded()) return;

  // Удаляем старые слои, если они есть, чтобы избежать дублирования
  const existingSource = map.getSource('user-fields');
  if (existingSource) {
    map.removeLayer('user-fields-layer-fill');
    map.removeLayer('user-fields-layer-outline');
    map.removeSource('user-fields');
  }

  if (fieldsToDraw.length === 0) return;

  const geojson = {
    type: 'FeatureCollection',
    features: fieldsToDraw.map(field => ({
      type: 'Feature',
      geometry: field.geometry,
      properties: { id: field.id, name: field.name },
    })),
  };

  map.addSource('user-fields', {
    type: 'geojson',
    data: geojson,
  });

  map.addLayer({
    id: 'user-fields-layer-fill',
    type: 'fill',
    source: 'user-fields',
    paint: {
      'fill-color': '#088',
      'fill-opacity': 0.4,
    },
  });
  
  map.addLayer({
    id: 'user-fields-layer-outline',
    type: 'line',
    source: 'user-fields',
    paint: {
      'line-color': '#000',
      'line-width': 2,
    },
  });
};

// Перерисовываем поля при изменении пропа
watch(() => props.fields, (newFields) => {
  drawExistingFields(newFields);
}, { deep: true });


onUnmounted(() => {
  if (map) {
    map.remove();
  }
});
</script>

<style>
/* Убираем лишние отступы у mapbox */
.mapboxgl-ctrl-group:not(:empty) {
    box-shadow: 0 0 0 2px rgba(0,0,0,.1);
}
.mapboxgl-ctrl-group button {
    width: 30px;
    height: 30px;
}
</style>