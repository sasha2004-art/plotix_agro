<template
  ><div ref="mapContainer" class="w-full h-full" />
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue';
import mapboxgl from 'mapbox-gl';
import MapboxDraw from '@mapbox/mapbox-gl-draw';
import 'mapbox-gl/dist/mapbox-gl.css';
import '@mapbox/mapbox-gl-draw/dist/mapbox-gl-draw.css';

const props = defineProps({
  fields: { type: Array, default: () => [] },
  selectedFieldId: { type: [Number, String, null], default: null },
  readOnly: { type: Boolean, default: false },
  activeLayers: { type: Array, default: () => [] },
});

const emit = defineEmits(['polygon-drawn', 'field-clicked']);

const mapContainer = ref(null);
let map = null;
let draw = null;
const currentLayerIds = new Set();

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_ACCESS_TOKEN;

const getBoundingBox = (geometry) => {
  const coords = geometry.coordinates[0];
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const [x, y] of coords) {
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  return [[minX, maxY], [maxX, maxY], [maxX, minY], [minX, minY]];
};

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
      center: [37.3810, 55.6390], // Солнцево, Москва
      zoom: 12,
    });

    if (!props.readOnly) {
      draw = new MapboxDraw({
        displayControlsDefault: false,
        controls: { polygon: true, trash: true },
      });
      map.addControl(draw, 'top-right');
      map.on('draw.create', (e) => emit('polygon-drawn', e.features[0].geometry));
    }
    
    map.addControl(new mapboxgl.NavigationControl(), 'top-right');

    map.on('load', () => {
      map.addSource('user-fields-source', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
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
      map.addSource('selected-field-source', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
      map.addLayer({
        id: 'selected-field-highlight-layer',
        type: 'line',
        source: 'selected-field-source',
        paint: { 'line-color': '#facc15', 'line-width': 4 },
      });

      map.on('click', 'user-fields-fill-layer', (e) => {
        if (e.features && e.features.length > 0) {
          emit('field-clicked', e.features[0].properties.id);
        }
      });
      map.on('mouseenter', 'user-fields-fill-layer', () => { map.getCanvas().style.cursor = 'pointer'; });
      map.on('mouseleave', 'user-fields-fill-layer', () => { map.getCanvas().style.cursor = ''; });
      
      if (props.fields.length > 0) {
        drawExistingFields(props.fields);
        // На главной карте оставляем вид по умолчанию (Солнцево, Москва).
        // В карточке поля приближаемся к выбранному полю.
        if (props.selectedFieldId !== null && props.selectedFieldId !== undefined) {
          const selectedField = props.fields.find(f => f.id === props.selectedFieldId);
          if (selectedField) zoomToFeatures([selectedField]);
        }
      }
      
      updateActiveLayers(props.activeLayers);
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

const updateActiveLayers = (layers) => {
  if (!map || !map.isStyleLoaded()) return;

  currentLayerIds.forEach(id => {
    if (map.getLayer(id)) map.removeLayer(id);
    if (map.getSource(id)) map.removeSource(id);
  });
  currentLayerIds.clear();

  layers.forEach(layer => {
    if (layer.type === 'image' && layer.url && layer.geometry) {
      const sourceId = layer.id;
      const layerId = layer.id;
      
      if (map.getSource(sourceId)) return;

      const coordinates = getBoundingBox(layer.geometry);

      map.addSource(sourceId, {
        type: 'image',
        url: layer.url,
        coordinates: coordinates,
      });

      map.addLayer({
        id: layerId,
        type: 'raster',
        source: sourceId,
        paint: { 'raster-opacity': 0.85, 'raster-fade-duration': 200 },
      });
      currentLayerIds.add(sourceId);
    }
  });
};

watch(() => props.fields, (newFields, oldFields) => {
  if (map && oldFields) {
    drawExistingFields(newFields);
    // Не приближаем карту автоматически при появлении полей,
    // чтобы на главной сохранялся вид по умолчанию (Солнцево, Москва).
  }
}, { deep: true });

watch(() => props.selectedFieldId, (newId) => {
  if (!map || !map.getSource('selected-field-source')) return;
  const selectedFieldSource = map.getSource('selected-field-source');
  if (newId === null) {
    selectedFieldSource.setData({ type: 'FeatureCollection', features: [] });
    if(!props.readOnly && props.fields.length > 0) zoomToFeatures(props.fields);
  } else {
    const selectedField = props.fields.find(f => f.id === newId);
    if (selectedField) {
      const feature = { type: 'Feature', geometry: selectedField.geometry, properties: {} };
      selectedFieldSource.setData({ type: 'FeatureCollection', features: [feature] });
      zoomToFeatures([selectedField]);
    }
  }
});

watch(() => props.activeLayers, (newLayers) => {
  updateActiveLayers(newLayers);
}, { deep: true });


onUnmounted(() => map?.remove());
</script>