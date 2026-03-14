<template>
  <div class="page-inner">
    <div class="page-title">Todos los productos</div>
    <div class="filter-bar">
      <div class="cat-tabs">
        <button
          v-for="cat in [{id: null, name: 'Todos'}, ...categories]" :key="cat.id"
          :class="['cat-tab', { active: selectedCat === cat.id }]"
          @click="selectCat(cat.id)"
        >{{ cat.name }}</button>
      </div>
    </div>
    <div class="product-grid" v-if="products.length">
      <ProductCard v-for="p in products" :key="p.id" :product="p" />
    </div>
    <div class="empty-hint" v-else>
      <div class="empty-icon">🔍</div>
      <p>{{ keyword ? `No se encontraron resultados para "${keyword}"` : 'No hay productos en esta categoría' }}</p>
    </div>
    <div class="pagination">
      <el-pagination
        v-model:current-page="page" :page-size="pageSize" :total="total"
        :layout="isMobile ? 'prev, pager, next' : 'total, prev, pager, next'"
        :hide-on-single-page="true"
        @current-change="fetchProducts"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '../utils/request'
import ProductCard from '../components/ProductCard.vue'

const route = useRoute()
const router = useRouter()
const products = ref([])
const categories = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const selectedCat = ref(null)
const isMobile = computed(() => window.innerWidth < 768)

function selectCat(id) {
  selectedCat.value = id; page.value = 1
  router.replace({ query: { ...route.query, category_id: id || undefined } })
  fetchProducts()
}

async function fetchProducts() {
  const params = { page: page.value, page_size: pageSize.value }
  if (selectedCat.value) params.category_id = selectedCat.value
  if (keyword.value) params.keyword = keyword.value
  const res = await request.get('/api/products', { params })
  products.value = res.items; total.value = res.total
}

onMounted(async () => {
  categories.value = await request.get('/api/categories')
  if (route.query.keyword) keyword.value = route.query.keyword
  if (route.query.category_id) selectedCat.value = Number(route.query.category_id)
  fetchProducts()
})

watch(() => route.query, (q) => {
  keyword.value = q.keyword || ''
  selectedCat.value = q.category_id ? Number(q.category_id) : null
  page.value = 1; fetchProducts()
})
</script>

<style scoped>
.page-inner { max-width: 1200px; margin: 0 auto; padding: 40px 24px; }
.page-title { font-family: var(--font-display); font-size: 28px; font-weight: 900; color: var(--text); margin-bottom: 24px; }
.filter-bar { margin-bottom: 24px; }
.cat-tabs { display: flex; gap: 8px; flex-wrap: wrap; }
.cat-tab { padding: 7px 18px; border-radius: 20px; border: 2px solid var(--border); background: #fff; font-family: var(--font-display); font-weight: 700; font-size: 13px; color: var(--text-muted); cursor: pointer; transition: all .2s; }
.cat-tab:hover, .cat-tab.active { border-color: var(--primary); color: var(--primary); background: rgba(255,107,157,.08); }
.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }
.empty-hint { text-align: center; padding: 80px 0; color: var(--text-muted); }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.pagination { display: flex; justify-content: center; margin-top: 32px; }
@media (max-width: 640px) { .product-grid { grid-template-columns: repeat(2, 1fr); gap: 12px; } }
</style>
