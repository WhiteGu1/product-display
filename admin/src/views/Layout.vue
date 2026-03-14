<template>
  <div class="layout">
    <!-- 手机端遮罩 -->
    <div class="overlay" v-if="sidebarOpen && isMobile" @click="sidebarOpen = false"></div>

    <!-- 侧边栏 -->
    <aside class="sidebar" :class="{ open: sidebarOpen }">
      <div class="aside-logo">
        🛍️ Panel de gestión
        <button class="sidebar-close mobile-only" @click="sidebarOpen = false">✕</button>
      </div>
      <nav>
        <router-link
          v-for="item in menuItems" :key="item.path"
          :to="item.path"
          class="menu-item"
          :class="{ active: $route.path === item.path }"
          @click="isMobile && (sidebarOpen = false)"
        >
          <span class="menu-icon">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
    </aside>

    <!-- 主体 -->
    <div class="main-wrap">
      <header class="topbar">
        <button class="hamburger" @click="sidebarOpen = !sidebarOpen">
          <span></span><span></span><span></span>
        </button>
        <span class="topbar-title">{{ currentTitle }}</span>
        <button class="logout-btn" @click="handleLogout">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18">
            <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/>
          </svg>
          <span class="desktop-only">Cerrar sesión</span>
        </button>
      </header>
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const sidebarOpen = ref(false)
const isMobile = ref(false)

const menuItems = [
  { path: '/dashboard', icon: '📊', label: 'Resumen' },
  { path: '/products',  icon: '📦', label: 'Productos' },
  { path: '/featured',  icon: '⭐', label: 'Destacados' },
  { path: '/categories',icon: '🗂️', label: 'Categorías' },
  { path: '/banners',   icon: '🖼️', label: 'Publicidades' },
  { path: '/settings',  icon: '⚙️', label: 'Redes sociales' },
]

const currentTitle = computed(() => menuItems.find(m => m.path === route.path)?.label || '')

function checkMobile() {
  isMobile.value = window.innerWidth < 768
  if (!isMobile.value) sidebarOpen.value = true
  else sidebarOpen.value = false
}

function handleLogout() { auth.logout(); router.push('/login') }

onMounted(() => { checkMobile(); window.addEventListener('resize', checkMobile) })
onUnmounted(() => window.removeEventListener('resize', checkMobile))
</script>

<style scoped>
.layout { display: flex; height: 100vh; overflow: hidden; }

/* 侧边栏 */
.sidebar { width: 210px; background: #001529; display: flex; flex-direction: column; flex-shrink: 0; overflow-y: auto; z-index: 300; transition: transform .3s; }
.aside-logo { color: #fff; font-size: 14px; font-weight: 700; padding: 18px 16px; border-bottom: 1px solid rgba(255,255,255,.1); display: flex; align-items: center; justify-content: space-between; line-height: 1.4; }
.sidebar-close { background: none; border: none; color: rgba(255,255,255,.6); font-size: 18px; cursor: pointer; padding: 0; }
.menu-item { display: flex; align-items: center; gap: 10px; padding: 13px 20px; color: rgba(255,255,255,.65); font-size: 14px; font-weight: 600; transition: all .15s; text-decoration: none; }
.menu-item:hover { color: #fff; background: rgba(255,255,255,.08); }
.menu-item.active { color: #fff; background: #1890ff; }
.menu-icon { font-size: 16px; flex-shrink: 0; }

/* 主体区域 */
.main-wrap { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.topbar { height: 56px; background: #fff; border-bottom: 1px solid #f0f0f0; display: flex; align-items: center; padding: 0 16px; gap: 12px; flex-shrink: 0; }
.hamburger { display: flex; flex-direction: column; justify-content: space-between; width: 24px; height: 18px; background: none; border: none; cursor: pointer; padding: 0; flex-shrink: 0; }
.hamburger span { display: block; height: 2px; background: #606266; border-radius: 2px; }
.topbar-title { font-weight: 700; font-size: 16px; color: #303133; flex: 1; }
.logout-btn { display: flex; align-items: center; gap: 6px; background: none; border: 1px solid #f0f0f0; border-radius: 8px; padding: 6px 12px; cursor: pointer; color: #606266; font-size: 13px; transition: all .2s; }
.logout-btn:hover { border-color: #ff6b9d; color: #ff6b9d; }
.content { flex: 1; overflow-y: auto; background: #f5f7fa; padding: 20px; }

/* 遮罩 */
.overlay { position: fixed; inset: 0; background: rgba(0,0,0,.45); z-index: 299; }

/* 桌面端 */
.desktop-only { display: inline; }
.mobile-only { display: none; }

@media (max-width: 768px) {
  .sidebar { position: fixed; top: 0; left: 0; height: 100vh; transform: translateX(-100%); }
  .sidebar.open { transform: translateX(0); }
  .desktop-only { display: none; }
  .mobile-only { display: flex; }
  .content { padding: 16px 12px; }
}
</style>
