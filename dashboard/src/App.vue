<template>
  <div class="app-container">
    <h1>Vue.js Frontend Page</h1>
    <section class="button-section">
      <h2>Buttons</h2>
      <button @click="handleClick('Primary')" class="btn btn-primary">Primary</button>
      <button @click="handleClick('Secondary')" class="btn btn-secondary">Secondary</button>
      <button @click="reset" class="btn btn-reset">Reset</button>
    </section>
    <section class="checkbox-section">
      <h2>Checkboxes</h2>
      <label v-for="(option, index) in options" :key="index" class="checkbox-item">
        <input type="checkbox" v-model="selected" :value="option" />
        {{ option }}
      </label>
      <p class="selected-items">
        ✅ Selected: <strong>{{ selected.join(', ') || 'None' }}</strong>
      </p>
    </section>
    <section class="chart-section">
      <h2>{{ chartType === 'pie' ? 'Pie Chart Example' : 'Bar Chart Example' }}</h2>
      <canvas ref="chartCanvas" width="300" height="300"></canvas>
    </section>
    <section class="dropdown-section">
  <label for="chart">Select graph: </label>
  <select id="chart" name="chart" v-model="chartType">
    <option value="pie">Pie chart</option>
    <option value="bar">Bar graph</option>
  </select>
</section>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import Chart from 'chart.js/auto'

const selected = ref([])
const options = ['Option A', 'Option B', 'Option C']
const chartCanvas = ref(null)
const chartType = ref('pie')  // NEW: Track selected chart type
let myChart = null  // RENAMED: Changed from pieChart to myChart

const handleClick = (type) => {
  alert(`${type} button clicked!`)
}

const reset = () => {
  selected.value = []
  updateChart()
}

const getChartData = () => {
  return [
    selected.value.includes('Option A') ? 20 : 10,
    selected.value.includes('Option B') ? 20 : 10,
    selected.value.includes('Option C') ? 20 : 10
  ]
}

const updateChart = () => {
  if (myChart) {
    myChart.data.datasets[0].data = getChartData()
    myChart.update()
  }
}


// NEW: Function to recreate chart when type changes
const recreateChart = () => {
  // Destroy existing chart
  if (myChart) {
    myChart.destroy()
  }

  // Create new chart with selected type
  myChart = new Chart(chartCanvas.value, {
    type: chartType.value,  // Use the selected chart type
    data: {
      labels: ['Option A', 'Option B', 'Option C'],
      datasets: [
        {
          label: 'Selections',
          data: getChartData(),
          backgroundColor: ['#007bff', '#28a745', '#ffc107'],
          borderColor: '#fff',
          borderWidth: 2
        }
      ]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { position: 'bottom' },
        title: { display: true, text: 'Selections Overview' }
      }
    }
  })
}

onMounted(() => {
  recreateChart()  // Initial chart creation
})

// Watch for checkbox changes
watch(selected, updateChart)

// NEW: Watch for chart type changes
watch(chartType, recreateChart)
</script>

<style scoped>
.app-container {
  font-family: 'Segoe UI', sans-serif;
  max-width: 600px;
  margin: 2rem auto;
  padding: 1.5rem;
  border-radius: 12px;
  background: #f8f9fa;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
}
h1 {
  text-align: center;
  color: #333;
  margin-bottom: 1.5rem;
}
section {
  margin-bottom: 2rem;
}
.btn {
  border: none;
  padding: 0.6rem 1.2rem;
  margin-right: 0.5rem;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: 0.2s;
}
.btn-primary {
  background: #007bff;
  color: white;
}
.btn-secondary {
  background: #6c757d;
  color: white;
}
.btn-reset {
  background: #dc3545;
  color: white;
}
.btn:hover {
  opacity: 0.85;
}
.checkbox-item {
  display: block;
  margin: 0.4rem 0;
  cursor: pointer;
}
.selected-items {
  margin-top: 1rem;
  color: #555;
}
canvas {
  display: block;
  max-width: 100%;
  margin: 0 auto;
}
</style>