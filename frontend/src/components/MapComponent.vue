<template>
  <div ref="mapContainer" class="w-full h-full" />
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue';
import mapboxgl from 'mapbox-gl';
import MapboxDraw from '@mapbox/mapbox-gl-draw';
import 'mapbox-gl/dist/mapbox-gl.css';
import '@mapbox/mapbox-gl-draw/dist/mapbox-gl-draw.css';
// НОВОЕ: импортируем стили
import drawStyles from './mapbox-draw-styles';

const props = defineProps({
  fields: { type: Array, default: () => [] },
  selectedFieldId: { type: [Number, String, null], default: null },
  readOnly: { type: Boolean, default: false },
  editGeometry: { type: Object, default: null },
});

const emit = defineEmits(['polygon-drawn', 'field-clicked', 'geometry-updated']);

const mapContainer = ref(null);
let map = null;
let draw = null;

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

const zoomToFeatures = (features) => {
  if (!map || features.length === 0) return;
  nextTick(() => {
    map.resize();
    const bounds = new mapboxgl.LngLatBounds();
    features.forEach(feature => {
      const coordinates = feature.geometry.coordinates[0];
      coordinates.forEach(coord => bounds.extend(coord));
    });
    map.fitBounds(bounds, { padding: 80, maxZoom: 15, duration: 0 });
  });
};

onMounted(() => {
  if (mapContainer.value) {
    map = new mapboxgl.Map({
      container: mapContainer.value,
      style: 'mapbox://styles/mapbox/satellite-streets-v12',
      center: [-98.5795, 39.8283],
      zoom: 3,
    });

    draw = new MapboxDraw({
      displayControlsDefault: false,
      controls: {
        polygon: !props.readOnly && !props.editGeometry,
        trash: !props.readOnly
      },
      // ИЗМЕНЕНИЕ: Передаем кастомные стили для исправления ошибки
      styles: drawStyles,
    });
    map.addControl(draw, 'top-right');

    map.on('draw.create', (e) => emit('polygon-drawn', e.features[0].geometry));
    // НОВОЕ СОБЫТИЕ: отслеживаем обновление геометрии
    map.on('draw.update', (e) => {
      if (e.features.length > 0) {
        emit('geometry-updated', e.features[0].geometry);
      }
    });

    map.addControl(new mapboxgl.NavigationControl(), 'top-right');

    map.on('load', () => {
      map.addSource('user-fields-source', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
      map.addLayer({ id: 'user-fields-fill-layer', type: 'fill', source: 'user-fields-source', paint: { 'fill-color': '#4ade80', 'fill-opacity': 0.5 } });
      map.addLayer({ id: 'user-fields-outline-layer', type: 'line', source: 'user-fields-source', paint: { 'line-color': '#16a34a', 'line-width': 2 } });
      map.addSource('selected-field-source', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
      map.addLayer({ id: 'selected-field-highlight-layer', type: 'line', source: 'selected-field-source', paint: { 'line-color': '#facc15', 'line-width': 4 } });

      map.on('click', 'user-fields-fill-layer', (e) => {
        if (e.features?.length > 0) {
          emit('field-clicked', e.features[0].properties.id);
        }
      });

      map.on('mouseenter', 'user-fields-fill-layer', () => { map.getCanvas().style.cursor = 'pointer'; });
      map.on('mouseleave', 'user-fields-fill-layer', () => { map.getCanvas().style.cursor = ''; });
      
      if (props.fields.length > 0) {
        drawExistingFields(props.fields);
        zoomToFeatures(props.fields);
      }
      
      // НОВАЯ ЛОГИКА: если передана геометрия для редактирования, загружаем ее
      if (props.editGeometry) {
        const featureId = draw.add(props.editGeometry)[0];
        draw.changeMode('direct_select', { featureId });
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

watch(() => props.fields, (newFields, oldFields) => {
  if (map && oldFields) {
    drawExistingFields(newFields);
    if (newFields.length > 0 && oldFields.length === 0) {
      zoomToFeatures(newFields);
    }
  }
}, { deep: true });

watch(() => props.selectedFieldId, (newId) => {
  if (!map || !map.getSource('selected-field-source')) return;
  const selectedFieldSource = map.getSource('selected-field-source');
  if (newId === null) {
    selectedFieldSource.setData({ type: 'FeatureCollection', features: [] });
    if(!props.readOnly) zoomToFeatures(props.fields);
  } else {
    const selectedField = props.fields.find(f => f.id === newId);
    if (selectedField) {
      const feature = { type: 'Feature', geometry: selectedField.geometry, properties: {} };
      selectedFieldSource.setData({ type: 'FeatureCollection', features: [feature] });
      zoomToFeatures([selectedField]);
    }
  }
});

onUnmounted(() => map?.remove());
</script>