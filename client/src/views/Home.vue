<template>
  <div class="home">
    <!-- Banner carousel -->
    <section class="banner-section" v-if="banners.length">
      <div class="banner-wrap">
        <div class="banner-track" :style="{ transform: `translateX(-${bannerIndex * 100}%)` }">
          <div class="banner-slide" v-for="b in banners" :key="b.id">
            <a :href="b.link_url || '#'" :target="b.link_url ? '_blank' : '_self'">
              <img :src="b.url" alt="Publicidad" />
            </a>
          </div>
        </div>
        <div class="banner-dots">
          <span v-for="(_, i) in banners" :key="i" :class="{ active: i === bannerIndex }" @click="bannerIndex = i" />
        </div>
        <button class="banner-arrow left" @click="prevBanner">‹</button>
        <button class="banner-arrow right" @click="nextBanner">›</button>
      </div>
    </section>

    <div class="page-inner">

      <!-- Destacados (manual selection) -->
      <section class="section" v-if="featured.length">
        <div class="section-header">
          <div class="section-title">
            <span class="section-tag">⭐</span>
            Recomendados
          </div>
          <router-link to="/all" class="section-more">Ver todo →</router-link>
        </div>
        <div class="product-grid">
          <ProductCard v-for="p in featured" :key="p.id" :product="p" />
        </div>
      </section>

      <!-- Novedades -->
      <section class="section" v-if="newProducts.length">
        <div class="section-header">
          <div class="section-title">
            <span class="section-tag">NUEVO</span>
            Novedades
          </div>
          <router-link to="/new" class="section-more">Ver todo →</router-link>
        </div>
        <div class="product-grid">
          <ProductCard v-for="p in newProducts" :key="p.id" :product="p" />
        </div>
      </section>

      <!-- Por categoría -->
      <template v-for="cat in categorySections" :key="cat.id">
        <section class="section" v-if="cat.items.length">
          <div class="section-header">
            <div class="section-title">
              <span class="section-tag">{{ cat.name[0].toUpperCase() }}</span>
              {{ cat.name }}
            </div>
            <router-link :to="`/all?category_id=${cat.id}`" class="section-more">Ver todo →</router-link>
          </div>
          <div class="product-grid">
            <ProductCard v-for="p in cat.items" :key="p.id" :product="p" />
          </div>
        </section>
      </template>

      <div v-if="!featured.length && !newProducts.length && !categorySections.length" class="empty-hint">
        <div class="empty-icon">🛍️</div>
        <p>Todavía no hay productos. ¡Pronto habrá novedades!</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import request from '../utils/request'
import ProductCard from '../components/ProductCard.vue'

const banners = ref([])
const featured = ref([])
const newProducts = ref([])
const categorySections = ref([])
const bannerIndex = ref(0)
let bannerTimer = null

function startBannerTimer() {
  bannerTimer = setInterval(() => {
    if (banners.value.length) bannerIndex.value = (bannerIndex.value + 1) % banners.value.length
  }, 4000)
}
function nextBanner() { bannerIndex.value = (bannerIndex.value + 1) % banners.value.length }
function prevBanner() { bannerIndex.value = (bannerIndex.value - 1 + banners.value.length) % banners.value.length }

async function fetchAll() {
  try { banners.value = await request.get('/api/banners') } catch {}
  try { featured.value = await request.get('/api/featured') } catch {}
  try {
    const res = await request.get('/api/products', { params: { page: 1, page_size: 40 } })
    const weekAgo = Date.now() - 7 * 86400000
    newProducts.value = res.items.filter(p => new Date(p.created_at) >= weekAgo).slice(0, 8)
  } catch {}
  try {
    const cats = await request.get('/api/categories')
    const sections = []
    for (const cat of cats) {
      const res = await request.get('/api/products', { params: { page: 1, page_size: 8, category_id: cat.id } })
      if (res.items.length) sections.push({ ...cat, items: res.items })
    }
    categorySections.value = sections
  } catch {}
}

onMounted(() => { fetchAll(); startBannerTimer() })
onUnmounted(() => clearInterval(bannerTimer))
</script>

<style scoped>
.banner-section { width: 100%; background: #fff; }
.banner-wrap { position: relative; overflow: hidden; max-height: 460px; }
.banner-track { display: flex; transition: transform .5s cubic-bezier(.4,0,.2,1); }
.banner-slide { flex: 0 0 100%; }
.banner-slide img { width: 100%; max-height: 460px; object-fit: cover; display: block; }
.banner-dots { position: absolute; bottom: 14px; left: 50%; transform: translateX(-50%); display: flex; gap: 8px; }
.banner-dots span { width: 8px; height: 8px; border-radius: 50%; background: rgba(255,255,255,.5); cursor: pointer; transition: all .3s; }
.banner-dots span.active { background: #fff; width: 24px; border-radius: 4px; }
.banner-arrow { position: absolute; top: 50%; transform: translateY(-50%); width: 40px; height: 40px; border-radius: 50%; background: rgba(255,255,255,.85); border: none; font-size: 22px; cursor: pointer; color: var(--text); display: flex; align-items: center; justify-content: center; box-shadow: 0 2px 8px rgba(0,0,0,.12); transition: background .2s; }
.banner-arrow:hover { background: #fff; }
.banner-arrow.left { left: 16px; }
.banner-arrow.right { right: 16px; }
.page-inner { max-width: 1200px; margin: 0 auto; padding: 40px 24px; }
.section { margin-bottom: 48px; }
.section-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
.section-title { font-family: var(--font-display); font-size: 22px; font-weight: 900; color: var(--text); display: flex; align-items: center; gap: 10px; }
.section-tag { background: var(--primary); color: #fff; font-size: 11px; font-weight: 800; padding: 3px 10px; border-radius: 10px; }
.section-more { font-size: 13px; font-weight: 700; color: var(--primary); font-family: var(--font-display); transition: opacity .2s; }
.section-more:hover { opacity: .7; }
.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }
.empty-hint { text-align: center; padding: 80px 0; color: var(--text-muted); }
.empty-icon { font-size: 60px; margin-bottom: 16px; }
@media (max-width: 640px) {
  .product-grid { grid-template-columns: repeat(2, 1fr); gap: 12px; }
  .banner-wrap { max-height: 220px; }
  .banner-slide img { max-height: 220px; }
  .section-title { font-size: 18px; }
}
</style>
