<template>
  <div ref="chartRef" :style="{ height: height }"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Object, default: () => ({ xAxis: [], series: [] }) },
  height: { type: String, default: '300px' }
})

const chartRef = ref(null)
let chart = null

onMounted(() => {
  chart = echarts.init(chartRef.value)
  renderChart()
  window.addEventListener('resize', () => chart?.resize())
})

onUnmounted(() => {
  chart?.dispose()
})

function renderChart() {
  if (!chart) return
  chart.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: props.data.xAxis },
    yAxis: { type: 'value' },
    series: props.data.series.map(s => ({
      ...s, type: 'bar', barMaxWidth: 40
    })),
    grid: { top: 20, right: 20, bottom: 30, left: 50 }
  })
}

watch(() => props.data, renderChart, { deep: true })
</script>
