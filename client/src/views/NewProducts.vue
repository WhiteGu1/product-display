<template>
  <div class="page-inner">
    <div class="page-title">
      <span class="new-badge">NUEVO</span>
      Novedades
      <span class="subtitle">Últimos 7 días</span>
    </div>
    <div class="product-grid" v-if="products.length">
      <ProductCard v-for="p in products" :key="p.id" :product="p" />
    </div>
    <div class="empty-hint" v-else>
      <div class="empty-icon">✨</div>
      <p>Por ahora no hay novedades, ¡volvé pronto!</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import ProductCard from '../components/ProductCard.vue'

const products = ref([])
onMounted(async () => {
  const res = await request.get('/api/products', { params: { page: 1, page_size: 40 } })
  const weekAgo = Date.now() - 7 * 86400000
  products.value = res.items.filter(p => new Date(p.created_at) >= weekAgo)
})
</script>

<style scoped>
.page-inner { max-width: 1200px; margin: 0 auto; padding: 40px 24px; }
.page-title { font-family: var(--font-display); font-size: 28px; font-weight: 900; color: var(--text); margin-bottom: 28px; display: flex; align-items: center; gap: 12px; }
.new-badge { background: var(--primary); color: #fff; font-size: 13px; font-weight: 800; padding: 4px 12px; border-radius: 12px; }
.subtitle { font-size: 14px; color: var(--text-muted); font-weight: 500; }
.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }
.empty-hint { text-align: center; padding: 80px 0; color: var(--text-muted); }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
@media (max-width: 640px) { .product-grid { grid-template-columns: repeat(2, 1fr); gap: 12px; } }
</style>
