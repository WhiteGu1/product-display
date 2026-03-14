<template>
  <div>
    <div class="page-header">
      <div>
        <div class="page-title">Productos Destacados</div>
        <p class="page-desc">Seleccioná los productos que aparecerán en la sección "Recomendados" de la página principal. Podés arrastrar para reordenar.</p>
      </div>
      <el-button type="primary" :icon="Plus" @click="pickerVisible = true">Agregar producto</el-button>
    </div>

    <!-- Lista de destacados actuales con drag -->
    <div v-if="featured.length" class="featured-list">
      <div
        v-for="(item, i) in featured" :key="item.featured_id"
        class="featured-item"
        :class="{ dragging: draggingIndex === i }"
        draggable="true"
        @dragstart="onDragStart(i)"
        @dragover.prevent="onDragOver(i)"
        @dragend="onDragEnd"
      >
        <div class="drag-handle">⠿</div>
        <img :src="item.cover_url || placeholder" class="feat-thumb" />
        <div class="feat-info">
          <div class="feat-name">{{ item.name }}</div>
          <div class="feat-meta">
            <el-tag v-if="item.category_name" size="small" type="info">{{ item.category_name }}</el-tag>
            <span v-if="item.price" class="feat-price">$ {{ item.price }}</span>
          </div>
        </div>
        <div class="feat-order"># {{ i + 1 }}</div>
        <el-button size="small" type="danger" circle @click="removeItem(item)">
          <el-icon><Delete /></el-icon>
        </el-button>
      </div>

      <div style="margin-top:16px">
        <el-button type="primary" @click="saveOrder" :loading="savingOrder">Guardar orden</el-button>
      </div>
    </div>
    <el-empty v-else description="No hay productos destacados aún. ¡Agregá algunos!" />

    <!-- Selector de productos -->
    <el-dialog v-model="pickerVisible" title="Agregar producto destacado" width="700px">
      <div class="picker-search">
        <el-input v-model="pickerKeyword" placeholder="Buscar producto..." clearable @input="fetchPickerProducts" />
      </div>
      <div class="picker-grid">
        <div
          v-for="p in pickerProducts" :key="p.id"
          class="picker-item"
          :class="{ selected: isAlreadyFeatured(p.id) }"
          @click="addProduct(p)"
        >
          <img :src="p.cover_url || placeholder" />
          <div class="picker-name">{{ p.name }}</div>
          <div class="picker-badge" v-if="isAlreadyFeatured(p.id)">✓ Agregado</div>
        </div>
      </div>
      <el-pagination
        v-model:current-page="pickerPage" :page-size="12" :total="pickerTotal"
        layout="prev, pager, next" style="margin-top:12px;justify-content:center;display:flex"
        @current-change="fetchPickerProducts"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Delete } from '@element-plus/icons-vue'
import request from '../utils/request'

const placeholder = 'https://placehold.co/80x80/fdf0f5/ffb3d0?text=Img'
const featured = ref([])
const pickerVisible = ref(false)
const pickerKeyword = ref('')
const pickerProducts = ref([])
const pickerPage = ref(1)
const pickerTotal = ref(0)
const draggingIndex = ref(null)
const savingOrder = ref(false)

async function fetchFeatured() {
  featured.value = await request.get('/api/featured/admin')
}

async function fetchPickerProducts() {
  const params = { page: pickerPage.value, page_size: 12 }
  if (pickerKeyword.value) params.keyword = pickerKeyword.value
  const res = await request.get('/api/products/admin/all', { params })
  pickerProducts.value = res.items
  pickerTotal.value = res.total
}

function isAlreadyFeatured(productId) {
  return featured.value.some(f => f.id === productId)
}

async function addProduct(p) {
  if (isAlreadyFeatured(p.id)) return
  await request.post('/api/featured', { product_id: p.id })
  ElMessage.success(`"${p.name}" agregado a destacados`)
  await fetchFeatured()
}

async function removeItem(item) {
  await ElMessageBox.confirm(`¿Quitar "${item.name}" de los destacados?`, 'Confirmar', { type: 'warning' })
  await request.delete(`/api/featured/${item.featured_id}`)
  ElMessage.success('Eliminado de destacados')
  fetchFeatured()
}

// Drag reorder
function onDragStart(i) { draggingIndex.value = i }
function onDragOver(i) {
  if (draggingIndex.value === null || draggingIndex.value === i) return
  const items = [...featured.value]
  const [moved] = items.splice(draggingIndex.value, 1)
  items.splice(i, 0, moved)
  featured.value = items
  draggingIndex.value = i
}
function onDragEnd() { draggingIndex.value = null }

async function saveOrder() {
  savingOrder.value = true
  try {
    await request.put('/api/featured/reorder', featured.value.map(f => f.featured_id))
    ElMessage.success('Orden guardado')
  } finally { savingOrder.value = false }
}

onMounted(() => { fetchFeatured(); fetchPickerProducts() })
</script>

<style scoped>
.page-header { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 24px; gap: 16px; }
.page-title { font-size: 20px; font-weight: 700; color: #303133; margin-bottom: 4px; }
.page-desc { font-size: 13px; color: #909399; max-width: 500px; }

.featured-list { background: #fff; border-radius: 10px; padding: 8px; }
.featured-item { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-radius: 8px; cursor: grab; transition: background .15s; user-select: none; }
.featured-item:hover { background: #fafafa; }
.featured-item.dragging { opacity: .5; background: #f0f5ff; }
.drag-handle { font-size: 18px; color: #c0c4cc; cursor: grab; padding: 0 4px; }
.feat-thumb { width: 56px; height: 56px; object-fit: cover; border-radius: 8px; border: 1px solid #f0f0f0; flex-shrink: 0; }
.feat-info { flex: 1; min-width: 0; }
.feat-name { font-weight: 600; font-size: 14px; color: #303133; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.feat-meta { display: flex; align-items: center; gap: 8px; margin-top: 4px; }
.feat-price { font-size: 13px; font-weight: 700; color: #ff6b9d; }
.feat-order { font-size: 13px; color: #c0c4cc; font-weight: 700; width: 32px; text-align: center; }

.picker-search { margin-bottom: 16px; }
.picker-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 12px; max-height: 400px; overflow-y: auto; }
.picker-item { border: 2px solid #f0f0f0; border-radius: 10px; overflow: hidden; cursor: pointer; transition: all .2s; position: relative; }
.picker-item:hover { border-color: #ff6b9d; transform: translateY(-2px); }
.picker-item.selected { border-color: #67c23a; opacity: .7; cursor: default; }
.picker-item img { width: 100%; aspect-ratio: 1; object-fit: cover; }
.picker-name { font-size: 12px; font-weight: 600; color: #303133; padding: 6px 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.picker-badge { position: absolute; top: 6px; right: 6px; background: #67c23a; color: #fff; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 10px; }
</style>
