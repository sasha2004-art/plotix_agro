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

const drawStyles = [
    { "id": "gl-draw-line", "type": "line", "filter": ["all", ["==", "$type", "LineString"], ["!=", "mode", "static"]], "layout": { "line-cap": "round", "line-join": "round" }, "paint": { "line-color": "#D20C0C", "line-dasharray": [0.2, 2], "line-width": 2 } },
    { "id": "gl-draw-polygon-and-line-vertex-stroke-inactive", "type": "circle", "filter": ["all", ["==", "meta", "vertex"], ["==", "$type", "Point"], ["!=", "mode", "static"]], "paint": { "circle-radius": 5, "circle-color": "#fff" } },
    { "id": "gl-draw-polygon-and-line-vertex-inactive", "type": "circle", "filter": ["all", ["==", "meta", "vertex"], ["==", "$type", "Point"], ["!=", "mode", "static"]], "paint": { "circle-radius": 3, "circle-color": "#D20C0C" } },
    { "id": "gl-draw-polygon-fill", "type": "fill", "filter": ["all", ["==", "$type", "Polygon"], ["!=", "mode", "static"]], "paint": { "fill-color": "#D20C0C", "fill-outline-color": "#D20C0C", "fill-opacity": 0.1 } },
    { "id": "gl-draw-polygon-stroke-active", "type": "line", "filter": ["all", ["==", "$type", "Polygon"], ["!=", "mode", "static"]], "layout": { "line-cap": "round", "line-join": "round" }, "paint": { "line-color": "#D20C0C", "line-dasharray": [0.2, 2], "line-width": 2 } }
];

onMounted(() => {
  map = new mapboxgl.Map({
    container: mapContainer.value,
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

  // ГАРАНТИРУЕМ, ЧТО КАРТА ЗАГРУЖЕНА, ПРЕЖДЕ ЧЕМ РИСОВАТЬ
  map.on('load', () => {
    // Создаем пустой источник данных для полей
    map.addSource('user-fields', {
      type: 'geojson',
      data: {
        type: 'FeatureCollection',
        features: [],
      },
    });
    // Создаем слои для этого источника
    map.addLayer({
      id: 'user-fields-layer-fill',
      type: 'fill',
      source: 'user-fields',
      paint: { 'fill-color': '#088', 'fill-opacity': 0.4 },
    });
    map.addLayer({
      id: 'user-fields-layer-outline',
      type: 'line',
      source: 'user-fields',
      paint: { 'line-color': '#000', 'line-width': 2 },
    });

    // После того как все готово, рисуем поля, если они уже есть
    drawExistingFields(props.fields);
  });
});

const drawExistingFields = (fieldsToDraw) => {
  // Проверяем, что карта и источник данных существуют
  if (!map || !map.getSource('user-fields')) {
    return;
  }

  const newGeoJSON = {
    type: 'FeatureCollection',
    features: fieldsToDraw.map(field => ({
      type: 'Feature',
      geometry: field.geometry,
      properties: { id: field.id, name: field.name },
    })),
  };

  // Просто обновляем данные в существующем источнике
  map.getSource('user-fields').setData(newGeoJSON);
};

// watch теперь очень простой: он просто вызывает функцию отрисовки
// без лишних проверок. Опция `immediate` убрана.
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