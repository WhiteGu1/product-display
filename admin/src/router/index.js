import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Layout from '../views/Layout.vue'
import Dashboard from '../views/Dashboard.vue'
import Products from '../views/Products.vue'
import Featured from '../views/Featured.vue'
import Categories from '../views/Categories.vue'
import Banners from '../views/Banners.vue'
import Settings from '../views/Settings.vue'

const routes = [
  { path: '/login', component: Login },
  {
    path: '/',
    component: Layout,
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', component: Dashboard },
      { path: 'products', component: Products },
      { path: 'featured', component: Featured },
      { path: 'categories', component: Categories },
      { path: 'banners', component: Banners },
      { path: 'settings', component: Settings },
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('admin_token')
  if (to.meta.requiresAuth && !token) next('/login')
  else if (to.path === '/login' && token) next('/')
  else next()
})

export default router
