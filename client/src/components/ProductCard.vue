<template>
  <router-link :to="`/product/${product.id}`" class="card">
    <div class="card-img">
      <img :src="product.cover_url || placeholder" :alt="product.name" loading="lazy" />
      <span class="badge-new" v-if="isNew">NUEVO</span>
    </div>
    <div class="card-body">
      <div class="card-cat" v-if="product.category_name">{{ product.category_name }}</div>
      <div class="card-name">{{ product.name }}</div>
      <div class="card-price" v-if="product.price">$ {{ product.price }}</div>
    </div>
  </router-link>
</template>

<script setup>
import { computed } from 'vue'
const props = defineProps({ product: Object })
const placeholder = 'https://placehold.co/400x400/fdf0f5/ffb3d0?text=Imagen'
const isNew = computed(() => {
  if (!props.product.created_at) return false
  return Date.now() - new Date(props.product.created_at) < 7 * 86400000
})
</script>

<style scoped>
.card { display: block; background: #fff; border-radius: 14px; overflow: hidden; border: 1.5px solid var(--border); transition: transform .2s, box-shadow .2s; text-decoration: none; }
.card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(255,107,157,0.15); }
.card-img { position: relative; aspect-ratio: 1; overflow: hidden; background: var(--bg); }
.card-img img { width: 100%; height: 100%; object-fit: cover; transition: transform .3s; }
.card:hover .card-img img { transform: scale(1.05); }
.badge-new { position: absolute; top: 8px; left: 8px; background: var(--primary); color: #fff; font-size: 10px; font-weight: 800; padding: 3px 8px; border-radius: 8px; letter-spacing: .5px; }
.card-body { padding: 10px 12px 12px; }
.card-cat { font-size: 11px; font-weight: 700; color: var(--primary); text-transform: uppercase; letter-spacing: .4px; margin-bottom: 4px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.card-name { font-family: var(--font-display); font-weight: 700; font-size: 14px; color: var(--text); line-height: 1.3; margin-bottom: 6px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.card-price { font-family: var(--font-display); font-weight: 900; font-size: 16px; color: var(--primary); }
</style>
