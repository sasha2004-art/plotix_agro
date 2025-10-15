<script setup>
import { Bar } from 'vue-chartjs';
import { Chart as ChartJS, Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale } from 'chart.js';
import { computed } from 'vue';

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale);

const props = defineProps({
  histogramData: {
    type: Array,
    required: true,
    default: () => [],
  },
  label: {
    type: String,
    required: true,
  },
  color: {
    type: String,
    default: '#84cc16', // lime-500
  }
});

const chartData = computed(() => {
  if (!props.histogramData || props.histogramData.length === 0) {
    return { labels: [], datasets: [] };
  }
  return {
    labels: props.histogramData.map(d => d.range),
    datasets: [
      {
        label: props.label,
        backgroundColor: props.color,
        borderColor: props.color,
        borderWidth: 1,
        data: props.histogramData.map(d => d.pixels),
      },
    ],
  };
});

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false,
    },
  },
  scales: {
    y: {
      beginAtZero: true,
      title: {
        display: true,
        text: 'Количество пикселей',
      },
    },
    x: {
      title: {
        display: true,
        text: 'Значение индекса',
      },
    },
  },
};
</script>

<template>
  <div class="relative h-64">
    <Bar :data="chartData" :options="chartOptions" />
  </div>
</template>