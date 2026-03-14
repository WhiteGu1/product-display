<template>
  <div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="Buscar producto..." clearable style="width:220px" @keyup.enter="doSearch" />
      <el-button type="primary" :icon="Plus" @click="openCreate">Nuevo producto</el-button>
      <template v-if="selected.length">
        <el-button type="warning" @click="batchVisible(true)">Mostrar ({{ selected.length }})</el-button>
        <el-button type="info" @click="batchVisible(false)">Ocultar ({{ selected.length }})</el-button>
        <el-button type="danger" @click="batchDelete">Eliminar ({{ selected.length }})</el-button>
      </template>
    </div>

    <!-- Móvil -->
    <template v-if="isMobile">
      <div v-for="p in products" :key="p.id" class="mobile-card">
        <el-checkbox v-model="selected" :value="p.id" style="margin-right:8px" />
        <img :src="p.cover_url || placeholder" class="mobile-thumb" />
        <div class="mobile-info">
          <div class="mobile-name">{{ p.name }}</div>
          <div>{{ p.price ? '$ ' + p.price : 'Sin precio' }} | {{ p.category_name || 'Sin categoría' }}</div>
          <el-tag :type="p.is_visible ? 'success' : 'info'" size="small">{{ p.is_visible ? 'Publicado' : 'Oculto' }}</el-tag>
        </div>
        <div class="mobile-actions">
          <el-button size="small" @click="openEdit(p)">Editar</el-button>
          <el-button size="small" @click="openImages(p)">Imágenes</el-button>
          <el-button size="small" type="danger" @click="handleDelete(p)">Eliminar</el-button>
        </div>
      </div>
    </template>

    <el-table v-else :data="products" border stripe v-loading="loading" @selection-change="selected = $event.map(r => r.id)">
      <el-table-column type="selection" width="48" />
      <el-table-column prop="id" label="ID" width="65" />
      <el-table-column label="Portada" width="80">
        <template #default="{row}">
          <el-image :src="row.cover_url || placeholder" style="width:50px;height:50px;border-radius:6px" fit="cover" />
        </template>
      </el-table-column>
      <el-table-column prop="name" label="Producto" min-width="140" />
      <el-table-column prop="price" label="Precio" width="100">
        <template #default="{row}">{{ row.price ? '$ ' + row.price : '-' }}</template>
      </el-table-column>
      <el-table-column prop="category_name" label="Categoría" width="110" />
      <el-table-column label="Estado" width="100">
        <template #default="{row}">
          <el-tag :type="row.is_visible ? 'success' : 'info'" size="small">{{ row.is_visible ? 'Publicado' : 'Oculto' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sort_order" label="Orden" width="70" />
      <el-table-column label="Acciones" width="200" fixed="right">
        <template #default="{row}">
          <el-button size="small" @click="openEdit(row)">Editar</el-button>
          <el-button size="small" type="success" @click="openImages(row)">Imágenes</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">Eliminar</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="page" :page-size="pageSize" :total="total"
      :layout="isMobile ? 'prev, pager, next' : 'total, prev, pager, next, jumper'"
      style="margin-top:16px;justify-content:flex-end;display:flex"
      @current-change="fetchProducts"
    />

    <!-- Formulario producto -->
    <el-dialog v-model="dialogVisible" :title="editId ? 'Editar producto' : 'Nuevo producto'" width="600px" :close-on-click-modal="false">
      <el-form :model="form" label-width="110px">
        <el-form-item label="Nombre" required><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="Descripción"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="Precio"><el-input v-model="form.price" placeholder="Dejar vacío para no mostrar" /></el-form-item>
        <el-form-item label="Categoría">
          <el-select v-model="form.category_id" clearable placeholder="Seleccionar categoría">
            <el-option v-for="c in categories" :key="c.id" :value="c.id" :label="c.name" />
          </el-select>
        </el-form-item>
        <el-form-item label="Orden"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
        <el-form-item label="Publicado"><el-switch v-model="form.is_visible" /></el-form-item>
        <el-form-item label="Imagen portada">
          <el-upload action="#" :auto-upload="false" :on-change="onCoverChange" :show-file-list="false" accept="image/*">
            <div class="upload-cover-preview" v-if="coverPreview"><img :src="coverPreview" /></div>
            <el-button v-else :icon="Upload">Seleccionar imagen</el-button>
          </el-upload>
          <el-button v-if="coverPreview" size="small" style="margin-left:8px" @click="coverPreview='';coverFile=null">Quitar</el-button>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancelar</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">Guardar</el-button>
      </template>
    </el-dialog>

    <!-- Gestión de imágenes -->
    <el-dialog v-model="imgDialogVisible" title="Gestión de imágenes" width="680px">
      <div class="img-manager">
        <p style="color:#909399;font-size:13px;margin-bottom:12px">Arrastrá las imágenes para reordenarlas. Pasá el cursor sobre una para eliminarla.</p>
        <div class="img-drag-list" ref="dragContainer">
          <div
            v-for="(img, i) in currentImages" :key="img.id"
            class="img-drag-item"
            :class="{ dragging: draggingIndex === i }"
            draggable="true"
            @dragstart="onDragStart(i)"
            @dragover.prevent="onDragOver(i)"
            @dragend="onDragEnd"
          >
            <img :src="img.url" :alt="`Imagen ${i+1}`" />
            <div class="img-drag-order">{{ i + 1 }}</div>
            <button class="img-del-btn" @click="deleteImage(img)">✕</button>
          </div>
        </div>
        <div style="margin-top:16px">
          <el-upload action="#" :auto-upload="false" :on-change="onAddImage" :show-file-list="false" accept="image/*" multiple>
            <el-button :icon="Plus">Agregar imágenes</el-button>
          </el-upload>
        </div>
      </div>
      <template #footer>
        <el-button @click="imgDialogVisible = false">Cerrar</el-button>
        <el-button type="primary" @click="saveImageOrder" :loading="savingOrder">Guardar orden</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, Upload } from '@element-plus/icons-vue'
import request from '../utils/request'

const placeholder = 'https://placehold.co/80x80/fdf0f5/ffb3d0?text=No+Img'
const products = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const keyword = ref('')
const loading = ref(false)
const categories = ref([])
const selected = ref([])
const windowWidth = ref(window.innerWidth)
const isMobile = computed(() => windowWidth.value < 768)
const onResize = () => { windowWidth.value = window.innerWidth }
onMounted(() => window.addEventListener('resize', onResize))
onUnmounted(() => window.removeEventListener('resize', onResize))

const dialogVisible = ref(false)
const editId = ref(null)
const saving = ref(false)
const coverFile = ref(null)
const coverPreview = ref('')
const form = ref({ name: '', description: '', price: '', category_id: null, is_visible: true, sort_order: 0 })

const imgDialogVisible = ref(false)
const currentProductId = ref(null)
const currentImages = ref([])
const draggingIndex = ref(null)
const savingOrder = ref(false)

async function fetchCategories() { categories.value = await request.get('/api/categories') }
async function fetchProducts() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    const res = await request.get('/api/products/admin/all', { params })
    products.value = res.items; total.value = res.total
  } finally { loading.value = false }
}
function doSearch() { page.value = 1; fetchProducts() }

function openCreate() {
  editId.value = null
  form.value = { name: '', description: '', price: '', category_id: null, is_visible: true, sort_order: 0 }
  coverFile.value = null; coverPreview.value = ''
  dialogVisible.value = true
}
function openEdit(p) {
  editId.value = p.id
  form.value = { name: p.name, description: p.description || '', price: p.price || '', category_id: p.category_id, is_visible: p.is_visible, sort_order: p.sort_order }
  coverPreview.value = p.cover_url || ''; coverFile.value = null
  dialogVisible.value = true
}
function onCoverChange(file) { coverFile.value = file.raw; coverPreview.value = URL.createObjectURL(file.raw) }

async function handleSave() {
  if (!form.value.name) return ElMessage.warning('Ingresá el nombre del producto')
  saving.value = true
  try {
    const fd = new FormData()
    Object.entries(form.value).forEach(([k, v]) => { if (v !== null && v !== undefined) fd.append(k, v) })
    if (coverFile.value) fd.append('cover', coverFile.value)
    if (editId.value) await request.put(`/api/products/${editId.value}`, fd)
    else await request.post('/api/products', fd)
    ElMessage.success('¡Guardado!'); dialogVisible.value = false; fetchProducts()
  } finally { saving.value = false }
}

async function handleDelete(p) {
  await ElMessageBox.confirm(`¿Eliminar "${p.name}"?`, 'Confirmar', { type: 'warning' })
  await request.delete(`/api/products/${p.id}`)
  ElMessage.success('Producto eliminado'); fetchProducts()
}

async function batchDelete() {
  await ElMessageBox.confirm(`¿Eliminar los ${selected.value.length} productos seleccionados?`, 'Eliminar en lote', { type: 'warning' })
  await request.post('/api/products/admin/batch-delete', selected.value)
  ElMessage.success('Eliminados correctamente'); selected.value = []; fetchProducts()
}
async function batchVisible(isVisible) {
  await request.post('/api/products/admin/batch-visibility', { ids: selected.value, is_visible: isVisible })
  ElMessage.success(isVisible ? 'Productos publicados' : 'Productos ocultados'); selected.value = []; fetchProducts()
}

function openImages(p) {
  currentProductId.value = p.id
  currentImages.value = [...p.images]
  imgDialogVisible.value = true
}

async function onAddImage(file) {
  const fd = new FormData(); fd.append('image', file.raw)
  const res = await request.post(`/api/products/${currentProductId.value}/images`, fd)
  currentImages.value.push({ id: res.id || Date.now(), filename: res.filename, url: res.url, sort_order: currentImages.value.length })
  fetchProducts()
}

async function deleteImage(img) {
  await ElMessageBox.confirm('¿Eliminar esta imagen?', 'Confirmar', { type: 'warning' })
  await request.delete(`/api/products/${currentProductId.value}/images/${img.id}`)
  currentImages.value = currentImages.value.filter(i => i.id !== img.id)
  ElMessage.success('Imagen eliminada'); fetchProducts()
}

function onDragStart(i) { draggingIndex.value = i }
function onDragOver(i) {
  if (draggingIndex.value === null || draggingIndex.value === i) return
  const imgs = [...currentImages.value]
  const [moved] = imgs.splice(draggingIndex.value, 1)
  imgs.splice(i, 0, moved)
  currentImages.value = imgs
  draggingIndex.value = i
}
function onDragEnd() { draggingIndex.value = null }

async function saveImageOrder() {
  savingOrder.value = true
  try {
    await request.put(`/api/products/${currentProductId.value}/images/reorder`, currentImages.value.map(i => i.id))
    ElMessage.success('Orden guardado'); fetchProducts()
  } finally { savingOrder.value = false }
}

onMounted(() => { fetchCategories(); fetchProducts() })
</script>

<style scoped>
.toolbar { display: flex; gap: 10px; margin-bottom: 16px; flex-wrap: wrap; align-items: center; }
.mobile-card { background: #fff; border-radius: 8px; padding: 12px; margin-bottom: 12px; display: flex; gap: 10px; align-items: center; }
.mobile-thumb { width: 64px; height: 64px; object-fit: cover; border-radius: 6px; flex-shrink: 0; }
.mobile-info { flex: 1; font-size: 13px; display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.mobile-name { font-weight: 600; font-size: 14px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mobile-actions { display: flex; flex-direction: column; gap: 6px; flex-shrink: 0; }
.upload-cover-preview img { width: 100px; height: 100px; object-fit: cover; border-radius: 6px; border: 1px solid #ddd; }
.img-drag-list { display: flex; flex-wrap: wrap; gap: 12px; min-height: 80px; }
.img-drag-item { position: relative; width: 120px; height: 120px; border-radius: 8px; overflow: hidden; cursor: grab; border: 2px solid #e8e8e8; transition: opacity .2s, border-color .2s; user-select: none; }
.img-drag-item.dragging { opacity: .5; border-color: #409eff; }
.img-drag-item img { width: 100%; height: 100%; object-fit: cover; pointer-events: none; }
.img-drag-order { position: absolute; top: 5px; left: 5px; background: rgba(0,0,0,.55); color: #fff; width: 22px; height: 22px; border-radius: 50%; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.img-del-btn { position: absolute; top: 5px; right: 5px; background: rgba(255,77,77,.85); color: #fff; border: none; width: 22px; height: 22px; border-radius: 50%; cursor: pointer; font-size: 12px; display: flex; align-items: center; justify-content: center; opacity: 0; transition: opacity .2s; }
.img-drag-item:hover .img-del-btn { opacity: 1; }
</style>
