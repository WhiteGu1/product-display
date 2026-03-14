<template>
  <div class="page-inner">
    <div class="breadcrumb" @click="$router.back()">← Volver</div>
    <div v-if="product" class="detail-wrap">
      <div class="detail-images">
        <div class="main-img" @click="openLightbox(activeIndex)">
          <img :src="allImages[activeIndex] || placeholder" :alt="product.name" />
          <div class="zoom-hint">🔍 Clic para ampliar</div>
        </div>
        <div class="thumb-list" v-if="allImages.length > 1">
          <img v-for="(img, i) in allImages" :key="i" :src="img" :class="{ active: activeIndex === i }" @click="activeIndex = i" />
        </div>
      </div>
      <div class="detail-info">
        <div class="detail-cat" v-if="product.category_name">{{ product.category_name }}</div>
        <h1 class="detail-name">{{ product.name }}</h1>
        <div class="detail-price" v-if="product.price"><span class="price-sym">$</span>{{ product.price }}</div>
        <div class="detail-divider" />
        <div class="share-row">
          <button class="share-btn" @click="copyLink">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16">
              <path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8"/><polyline points="16 6 12 2 8 6"/><line x1="12" y1="2" x2="12" y2="15"/>
            </svg>
            {{ copied ? '✅ ¡Enlace copiado!' : 'Compartir producto' }}
          </button>
        </div>
        <div class="detail-desc" v-if="product.description">
          <div class="desc-label">Descripción</div>
          <p>{{ product.description }}</p>
        </div>
      </div>
    </div>
    <div v-else-if="notFound" class="empty-hint">
      <div class="empty-icon">😔</div>
      <p>El producto no existe o fue dado de baja</p>
    </div>

    <teleport to="body">
      <div v-if="lightboxOpen" class="lightbox" @click.self="lightboxOpen = false">
        <button class="lb-close" @click="lightboxOpen = false">✕</button>
        <button class="lb-arrow left" @click="lbPrev" v-if="allImages.length > 1">‹</button>
        <div class="lb-img-wrap"><img :src="allImages[lbIndex]" /></div>
        <button class="lb-arrow right" @click="lbNext" v-if="allImages.length > 1">›</button>
        <div class="lb-counter" v-if="allImages.length > 1">{{ lbIndex + 1 }} / {{ allImages.length }}</div>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '../utils/request'

const route = useRoute()
const placeholder = 'https://placehold.co/600x600/fdf0f5/ffb3d0?text=Imagen'
const product = ref(null)
const notFound = ref(false)
const activeIndex = ref(0)
const lightboxOpen = ref(false)
const lbIndex = ref(0)
const copied = ref(false)

const allImages = computed(() => {
  if (!product.value) return []
  const imgs = []
  if (product.value.cover_url) imgs.push(product.value.cover_url)
  product.value.images.forEach(i => { if (i.url && !imgs.includes(i.url)) imgs.push(i.url) })
  return imgs
})

function openLightbox(i) { lbIndex.value = i; lightboxOpen.value = true }
function lbNext() { lbIndex.value = (lbIndex.value + 1) % allImages.value.length }
function lbPrev() { lbIndex.value = (lbIndex.value - 1 + allImages.value.length) % allImages.value.length }
function onKeydown(e) {
  if (!lightboxOpen.value) return
  if (e.key === 'ArrowRight') lbNext()
  if (e.key === 'ArrowLeft') lbPrev()
  if (e.key === 'Escape') lightboxOpen.value = false
}
async function copyLink() {
  try {
    await navigator.clipboard.writeText(window.location.href)
    copied.value = true
    ElMessage.success('¡Enlace copiado al portapapeles!')
    setTimeout(() => { copied.value = false }, 3000)
  } catch { ElMessage.error('No se pudo copiar. Copiá el enlace manualmente.') }
}

onMounted(async () => {
  window.addEventListener('keydown', onKeydown)
  try { product.value = await request.get(`/api/products/${route.params.id}`) }
  catch { notFound.value = true }
})
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
.page-inner { max-width: 1100px; margin: 0 auto; padding: 32px 24px; }
.breadcrumb { font-family: var(--font-display); font-weight: 700; font-size: 14px; color: var(--text-muted); cursor: pointer; margin-bottom: 28px; display: inline-flex; align-items: center; gap: 6px; transition: color .2s; }
.breadcrumb:hover { color: var(--primary); }
.detail-wrap { display: flex; gap: 48px; flex-wrap: wrap; }
.detail-images { flex: 0 0 480px; }
.main-img { width: 100%; aspect-ratio: 1; border-radius: var(--radius); overflow: hidden; background: var(--bg); border: 1.5px solid var(--border); cursor: zoom-in; position: relative; }
.main-img img { width: 100%; height: 100%; object-fit: cover; transition: transform .3s; }
.main-img:hover img { transform: scale(1.03); }
.zoom-hint { position: absolute; bottom: 10px; right: 10px; background: rgba(0,0,0,.45); color: #fff; font-size: 12px; padding: 4px 10px; border-radius: 20px; opacity: 0; transition: opacity .2s; }
.main-img:hover .zoom-hint { opacity: 1; }
.thumb-list { display: flex; gap: 10px; margin-top: 12px; flex-wrap: wrap; }
.thumb-list img { width: 72px; height: 72px; object-fit: cover; border-radius: 10px; cursor: pointer; border: 2px solid var(--border); transition: border-color .2s; }
.thumb-list img.active { border-color: var(--primary); }
.detail-info { flex: 1; min-width: 280px; }
.detail-cat { font-size: 12px; font-weight: 800; color: var(--primary); text-transform: uppercase; letter-spacing: .5px; margin-bottom: 8px; }
.detail-name { font-family: var(--font-display); font-size: 26px; font-weight: 900; color: var(--text); line-height: 1.3; margin-bottom: 16px; }
.detail-price { font-family: var(--font-display); font-weight: 900; font-size: 36px; color: var(--primary); margin-bottom: 20px; }
.price-sym { font-size: 20px; }
.detail-divider { height: 1px; background: var(--border); margin: 20px 0; }
.share-row { margin-bottom: 20px; }
.share-btn { display: inline-flex; align-items: center; gap: 8px; padding: 10px 20px; border-radius: 24px; border: 2px solid var(--border); background: #fff; font-family: var(--font-display); font-weight: 700; font-size: 13px; color: var(--text-muted); cursor: pointer; transition: all .2s; }
.share-btn:hover { border-color: var(--primary); color: var(--primary); }
.desc-label { font-family: var(--font-display); font-weight: 800; font-size: 14px; color: var(--text-muted); margin-bottom: 10px; }
.detail-desc p { color: var(--text); line-height: 1.8; white-space: pre-line; }
.empty-hint { text-align: center; padding: 80px 0; color: var(--text-muted); }
.empty-icon { font-size: 48px; margin-bottom: 12px; }
.lightbox { position: fixed; inset: 0; z-index: 1000; background: rgba(0,0,0,.92); display: flex; align-items: center; justify-content: center; }
.lb-img-wrap { max-width: 90vw; max-height: 90vh; }
.lb-img-wrap img { max-width: 100%; max-height: 90vh; object-fit: contain; border-radius: 8px; }
.lb-close { position: absolute; top: 20px; right: 24px; background: rgba(255,255,255,.15); border: none; color: #fff; font-size: 20px; width: 40px; height: 40px; border-radius: 50%; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.lb-close:hover { background: rgba(255,255,255,.3); }
.lb-arrow { position: absolute; top: 50%; transform: translateY(-50%); background: rgba(255,255,255,.15); border: none; color: #fff; font-size: 32px; width: 50px; height: 50px; border-radius: 50%; cursor: pointer; display: flex; align-items: center; justify-content: center; }
.lb-arrow:hover { background: rgba(255,255,255,.3); }
.lb-arrow.left { left: 20px; }
.lb-arrow.right { right: 20px; }
.lb-counter { position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%); color: rgba(255,255,255,.7); font-size: 14px; }
@media (max-width: 768px) { .detail-images { flex: 0 0 100%; } }
</style>
