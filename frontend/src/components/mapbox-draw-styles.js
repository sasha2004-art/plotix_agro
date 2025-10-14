// Этот массив стилей является стандартным для mapbox-gl-draw и решает
// проблему с line-dasharray в новых версиях mapbox-gl.
export default [
  // ACTIVE (HOT)
  {
    "id": "gl-draw-polygon-fill-active",
    "type": "fill",
    "filter": ["all", ["==", "$type", "Polygon"], ["==", "active", "true"]],
    "paint": {
      "fill-color": "#fbb03b",
      "fill-outline-color": "#fbb03b",
      "fill-opacity": 0.1
    }
  },
  {
    "id": "gl-draw-polygon-stroke-active",
    "type": "line",
    "filter": ["all", ["==", "$type", "Polygon"], ["==", "active", "true"]],
    "layout": {
      "line-cap": "round",
      "line-join": "round"
    },
    "paint": {
      "line-color": "#fbb03b",
      "line-dasharray": [0.2, 2],
      "line-width": 2
    }
  },
  {
    "id": "gl-draw-line-active",
    "type": "line",
    "filter": ["all", ["==", "$type", "LineString"], ["==", "active", "true"]],
    "layout": {
      "line-cap": "round",
      "line-join": "round"
    },
    "paint": {
      "line-color": "#fbb03b",
      "line-dasharray": [0.2, 2],
      "line-width": 2
    }
  },
  {
    "id": "gl-draw-polygon-and-line-vertex-stroke-active",
    "type": "circle",
    "filter": ["all", ["==", "meta", "vertex"], ["==", "$type", "Point"], ["==", "active", "true"]],
    "paint": {
      "circle-radius": 5,
      "circle-color": "#fff",
      "circle-stroke-width": 2,
      "circle-stroke-color": "#fbb03b"
    }
  },
  {
    "id": "gl-draw-point-active",
    "type": "circle",
    "filter": ["all", ["==", "$type", "Point"], ["==", "active", "true"], ["!=", "meta", "midpoint"]],
    "paint": {
      "circle-radius": 5,
      "circle-color": "#fbb03b"
    }
  },
  // INACTIVE (COLD)
  {
    "id": "gl-draw-polygon-fill-inactive",
    "type": "fill",
    "filter": ["all", ["==", "$type", "Polygon"], ["==", "active", "false"]],
    "paint": {
      "fill-color": "#3bb2d0",
      "fill-outline-color": "#3bb2d0",
      "fill-opacity": 0.1
    }
  },
  {
    "id": "gl-draw-polygon-stroke-inactive",
    "type": "line",
    "filter": ["all", ["==", "$type", "Polygon"], ["==", "active", "false"]],
    "layout": {
      "line-cap": "round",
      "line-join": "round"
    },
    "paint": {
      "line-color": "#3bb2d0",
      "line-width": 2
    }
  },
  {
    "id": "gl-draw-line-inactive",
    "type": "line",
    "filter": ["all", ["==", "$type", "LineString"], ["==", "active", "false"]],
    "layout": {
      "line-cap": "round",
      "line-join": "round"
    },
    "paint": {
      "line-color": "#3bb2d0",
      "line-width": 2
    }
  }
];