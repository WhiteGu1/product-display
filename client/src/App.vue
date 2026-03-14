<template>
  <el-config-provider :locale="esAr">
    <div class="app-wrap">
      <header class="nav">
        <div class="nav-inner">
          <router-link to="/" class="nav-logo" @click="menuOpen = false">
            <span class="logo-icon">🛍️</span>
            <span class="logo-text">Tienda</span>
          </router-link>

          <!-- 桌面端导航 -->
          <nav class="nav-links desktop-only">
            <router-link to="/" class="nav-link" exact-active-class="active">Inicio</router-link>
            <router-link to="/all" class="nav-link" active-class="active">Ver todo</router-link>
            <router-link to="/new" class="nav-link" active-class="active">Novedades</router-link>
          </nav>

          <!-- 搜索栏 -->
          <div class="nav-search">
            <div class="search-box">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" class="search-icon">
                <circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>
              </svg>
              <input v-model="searchKeyword" placeholder="Buscar..." @keyup.enter="doSearch" />
              <button v-if="searchKeyword" class="search-clear" @click="searchKeyword = ''">✕</button>
            </div>
          </div>

          <!-- 社交图标（桌面端） -->
          <div class="nav-social desktop-only" v-if="hasSocial">
            <a v-if="social.tiktok_url" :href="social.tiktok_url" target="_blank" class="nav-social-btn tiktok" title="TikTok">
              <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-2.88 2.5 2.89 2.89 0 0 1-2.89-2.89 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1V9.01a6.33 6.33 0 0 0-.79-.05 6.34 6.34 0 0 0-6.34 6.34 6.34 6.34 0 0 0 6.34 6.34 6.34 6.34 0 0 0 6.33-6.34V8.69a8.18 8.18 0 0 0 4.79 1.52V6.76a4.85 4.85 0 0 1-1.02-.07z"/></svg>
            </a>
            <a v-if="social.facebook_url" :href="social.facebook_url" target="_blank" class="nav-social-btn facebook" title="Facebook">
              <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>
            </a>
            <a v-if="social.instagram_url" :href="social.instagram_url" target="_blank" class="nav-social-btn instagram" title="Instagram">
              <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"/></svg>
            </a>
          </div>

          <!-- 汉堡菜单按钮（手机端） -->
          <button class="hamburger mobile-only" @click="menuOpen = !menuOpen" :class="{ open: menuOpen }">
            <span></span><span></span><span></span>
          </button>
        </div>

        <!-- 手机端下拉菜单 -->
        <transition name="menu-slide">
          <div class="mobile-menu" v-if="menuOpen" @click="menuOpen = false">
            <router-link to="/" class="mobile-link" exact-active-class="active">🏠 Inicio</router-link>
            <router-link to="/all" class="mobile-link" active-class="active">🛍️ Ver todo</router-link>
            <router-link to="/new" class="mobile-link" active-class="active">✨ Novedades</router-link>
            <div class="mobile-social" v-if="hasSocial">
              <a v-if="social.tiktok_url" :href="social.tiktok_url" target="_blank" class="nav-social-btn tiktok">
                <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M19.59 6.69a4.83 4.83 0 0 1-3.77-4.25V2h-3.45v13.67a2.89 2.89 0 0 1-2.88 2.5 2.89 2.89 0 0 1-2.89-2.89 2.89 2.89 0 0 1 2.89-2.89c.28 0 .54.04.79.1V9.01a6.33 6.33 0 0 0-.79-.05 6.34 6.34 0 0 0-6.34 6.34 6.34 6.34 0 0 0 6.34 6.34 6.34 6.34 0 0 0 6.33-6.34V8.69a8.18 8.18 0 0 0 4.79 1.52V6.76a4.85 4.85 0 0 1-1.02-.07z"/></svg>
              </a>
              <a v-if="social.facebook_url" :href="social.facebook_url" target="_blank" class="nav-social-btn facebook">
                <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.47h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.47h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>
              </a>
              <a v-if="social.instagram_url" :href="social.instagram_url" target="_blank" class="nav-social-btn instagram">
                <svg viewBox="0 0 24 24" fill="currentColor" width="17" height="17"><path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"/></svg>
              </a>
            </div>
          </div>
        </transition>
      </header>

      <main><router-view /></main>

      <footer class="footer">
        <p class="footer-copy">© 2025 Tienda · Productos seleccionados, vida de calidad</p>
      </footer>

      <transition name="fade">
        <button v-if="showBackTop" class="back-top" @click="scrollToTop" title="Volver arriba">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="20" height="20">
            <path d="M18 15l-6-6-6 6"/>
          </svg>
        </button>
      </transition>
    </div>
  </el-config-provider>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import request from './utils/request'

const esAr = {
  name: 'es',
  el: {
    pagination: { goto: 'Ir a', pagesize: '/pág.', total: 'Total {total}', pageClassifier: '' },
    select: { loading: 'Cargando', noMatch: 'Sin coincidencias', noData: 'Sin datos', placeholder: 'Seleccionar' },
    table: { emptyText: 'Sin datos', confirmFilter: 'Confirmar', resetFilter: 'Restablecer', clearFilter: 'Todo', sumText: 'Total' },
    messagebox: { title: 'Mensaje', confirm: 'Aceptar', cancel: 'Cancelar', error: 'Entrada inválida' },
    upload: { deleteTip: 'Presione eliminar para borrar', delete: 'Eliminar', preview: 'Vista previa', continue: 'Continuar' },
    popconfirm: { confirmButtonText: 'Sí', cancelButtonText: 'No' },
  }
}

const router = useRouter()
const searchKeyword = ref('')
const showBackTop = ref(false)
const menuOpen = ref(false)
const social = ref({})
const hasSocial = computed(() => social.value.tiktok_url || social.value.facebook_url || social.value.instagram_url)

function doSearch() {
  if (searchKeyword.value.trim()) {
    menuOpen.value = false
    router.push({ path: '/all', query: { keyword: searchKeyword.value.trim() } })
  }
}
function scrollToTop() { window.scrollTo({ top: 0, behavior: 'smooth' }) }
function onScroll() { showBackTop.value = window.scrollY > 400 }

onMounted(async () => {
  window.addEventListener('scroll', onScroll)
  try { social.value = await request.get('/api/settings') } catch {}
})
onUnmounted(() => window.removeEventListener('scroll', onScroll))
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&display=swap');
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
:root {
  --primary: #ff6b9d; --primary-light: #ffb3d0;
  --bg: #fdf6f9; --text: #2d2235; --text-muted: #9b8da4; --border: #f0e6ec;
  --radius: 16px;
  --font-display: 'Nunito', sans-serif;
  --font-body: 'Nunito', sans-serif;
}
body { font-family: var(--font-body); background: var(--bg); color: var(--text); min-height: 100vh; }
a { text-decoration: none; color: inherit; }

/* NAV */
.nav { position: sticky; top: 0; z-index: 200; background: rgba(255,255,255,0.95); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); box-shadow: 0 2px 16px rgba(255,107,157,0.08); }
.nav-inner { max-width: 1200px; margin: 0 auto; padding: 0 20px; height: 60px; display: flex; align-items: center; gap: 16px; }

.nav-logo { display: flex; align-items: center; gap: 8px; font-family: var(--font-display); font-weight: 900; font-size: 20px; color: var(--primary); white-space: nowrap; flex-shrink: 0; }
.logo-icon { font-size: 24px; }

.nav-links { display: flex; gap: 2px; flex-shrink: 0; }
.nav-link { padding: 6px 12px; border-radius: 20px; font-family: var(--font-display); font-weight: 700; font-size: 14px; color: var(--text-muted); transition: all .2s; white-space: nowrap; }
.nav-link:hover, .nav-link.active { color: var(--primary); background: rgba(255,107,157,0.1); }

/* 搜索栏居中 */
.nav-search { flex: 1; display: flex; justify-content: center; }
.search-box { display: flex; align-items: center; gap: 8px; background: var(--bg); border: 2px solid var(--border); border-radius: 24px; padding: 0 14px; height: 36px; width: 100%; max-width: 260px; transition: border-color .2s; }
.search-box:focus-within { border-color: var(--primary-light); }
.search-icon { color: var(--text-muted); flex-shrink: 0; }
.search-box input { flex: 1; border: none; background: transparent; outline: none; font-size: 14px; color: var(--text); font-family: var(--font-body); min-width: 0; }
.search-box input::placeholder { color: var(--text-muted); }
.search-clear { background: none; border: none; cursor: pointer; color: var(--text-muted); font-size: 12px; padding: 0; flex-shrink: 0; transition: color .2s; }
.search-clear:hover { color: var(--primary); }

/* 社交图标 */
.nav-social { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
.nav-social-btn { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #fff; transition: transform .2s; flex-shrink: 0; }
.nav-social-btn:hover { transform: scale(1.12); }
.nav-social-btn.tiktok { background: #010101; }
.nav-social-btn.facebook { background: #1877f2; }
.nav-social-btn.instagram { background: linear-gradient(45deg, #f09433, #e6683c, #dc2743, #cc2366, #bc1888); }

/* 汉堡按钮 */
.hamburger { display: none; flex-direction: column; justify-content: space-between; width: 28px; height: 20px; background: none; border: none; cursor: pointer; padding: 0; flex-shrink: 0; }
.hamburger span { display: block; height: 2.5px; background: var(--text); border-radius: 2px; transition: all .3s; }
.hamburger.open span:nth-child(1) { transform: translateY(8.75px) rotate(45deg); }
.hamburger.open span:nth-child(2) { opacity: 0; }
.hamburger.open span:nth-child(3) { transform: translateY(-8.75px) rotate(-45deg); }

/* 手机端下拉菜单 */
.mobile-menu { background: #fff; border-top: 1px solid var(--border); padding: 12px 0; }
.mobile-link { display: block; padding: 13px 24px; font-family: var(--font-display); font-weight: 700; font-size: 16px; color: var(--text-muted); transition: all .15s; }
.mobile-link:hover, .mobile-link.active { color: var(--primary); background: rgba(255,107,157,0.06); }
.mobile-social { display: flex; gap: 10px; padding: 12px 24px 4px; }

/* 显示/隐藏 */
.desktop-only { display: flex; }
.mobile-only { display: none; }

/* 动画 */
.menu-slide-enter-active, .menu-slide-leave-active { transition: all .25s ease; overflow: hidden; }
.menu-slide-enter-from, .menu-slide-leave-to { opacity: 0; max-height: 0; }
.menu-slide-enter-to, .menu-slide-leave-from { opacity: 1; max-height: 300px; }

/* Footer */
.footer { border-top: 1px solid var(--border); margin-top: 60px; padding: 24px; text-align: center; }
.footer-copy { color: var(--text-muted); font-size: 13px; }

/* Back to top */
.back-top { position: fixed; bottom: 28px; right: 20px; z-index: 300; width: 44px; height: 44px; border-radius: 50%; background: var(--primary); color: #fff; border: none; cursor: pointer; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 16px rgba(255,107,157,0.4); transition: transform .2s; }
.back-top:hover { transform: translateY(-3px); }
.fade-enter-active, .fade-leave-active { transition: opacity .3s, transform .3s; }
.fade-enter-from, .fade-leave-to { opacity: 0; transform: translateY(10px); }

/* 手机端 */
@media (max-width: 768px) {
  .desktop-only { display: none !important; }
  .mobile-only { display: flex !important; }
  .nav-search { flex: 1; }
  .search-box { max-width: 100%; }
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: var(--primary-light); border-radius: 3px; }
</style>
