<template>
  <div>
    <div class="dash-title">Resumen general</div>
    <div class="stat-grid" v-loading="loading">
      <div class="stat-card pink"><div class="stat-icon">📦</div><div class="stat-num">{{ stats.total_products ?? '-' }}</div><div class="stat-label">Productos totales</div></div>
      <div class="stat-card green"><div class="stat-icon">✅</div><div class="stat-num">{{ stats.visible_products ?? '-' }}</div><div class="stat-label">Publicados</div></div>
      <div class="stat-card gray"><div class="stat-icon">🙈</div><div class="stat-num">{{ stats.hidden_products ?? '-' }}</div><div class="stat-label">Ocultos</div></div>
      <div class="stat-card blue"><div class="stat-icon">🆕</div><div class="stat-num">{{ stats.new_this_week ?? '-' }}</div><div class="stat-label">Esta semana</div></div>
      <div class="stat-card orange"><div class="stat-icon">🗂️</div><div class="stat-num">{{ stats.total_categories ?? '-' }}</div><div class="stat-label">Categorías</div></div>
      <div class="stat-card purple"><div class="stat-icon">🖼️</div><div class="stat-num">{{ stats.total_banners ?? '-' }}</div><div class="stat-label">Publicidades</div></div>
    </div>

    <div class="section-title" style="margin-top:32px">Productos por categoría</div>
    <div class="cat-bars" v-if="stats.category_stats?.length">
      <div v-for="c in stats.category_stats" :key="c.name" class="cat-bar-row">
        <div class="cat-bar-name">{{ c.name }}</div>
        <div class="cat-bar-wrap"><div class="cat-bar-fill" :style="{ width: barWidth(c.count) + '%' }"></div></div>
        <div class="cat-bar-count">{{ c.count }}</div>
      </div>
    </div>
    <el-empty v-else description="No hay datos de categorías aún" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../utils/request'
const stats = ref({})
const loading = ref(true)
const maxCount = computed(() => stats.value.category_stats?.length ? Math.max(...stats.value.category_stats.map(c => c.count), 1) : 1)
function barWidth(count) { return Math.max((count / maxCount.value) * 100, 2) }
onMounted(async () => { try { stats.value = await request.get('/api/stats') } finally { loading.value = false } })
</script>

<style scoped>
.dash-title { font-size: 20px; font-weight: 700; color: #303133; margin-bottom: 20px; }
.stat-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 16px; }
.stat-card { border-radius: 12px; padding: 20px; display: flex; flex-direction: column; align-items: center; gap: 6px; }
.stat-card.pink { background: #fff0f6; } .stat-card.green { background: #f0fff4; } .stat-card.gray { background: #f5f5f5; }
.stat-card.blue { background: #f0f5ff; } .stat-card.orange { background: #fff7e6; } .stat-card.purple { background: #f9f0ff; }
.stat-icon { font-size: 28px; } .stat-num { font-size: 32px; font-weight: 900; color: #303133; } .stat-label { font-size: 13px; color: #909399; font-weight: 500; }
.section-title { font-size: 16px; font-weight: 700; color: #303133; margin-bottom: 14px; }
.cat-bars { background: #fff; border-radius: 10px; padding: 16px; display: flex; flex-direction: column; gap: 12px; max-width: 600px; }
.cat-bar-row { display: flex; align-items: center; gap: 12px; }
.cat-bar-name { width: 90px; font-size: 13px; color: #606266; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cat-bar-wrap { flex: 1; height: 16px; background: #f5f5f5; border-radius: 8px; overflow: hidden; }
.cat-bar-fill { height: 100%; background: linear-gradient(90deg, #ff6b9d, #ffb3d0); border-radius: 8px; transition: width .6s; }
.cat-bar-count { width: 30px; font-size: 13px; color: #909399; font-weight: 700; }
</style>
