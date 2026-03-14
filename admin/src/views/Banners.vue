<template>
  <div>
    <div class="toolbar">
      <el-button type="primary" :icon="Plus" @click="dialogVisible = true">Subir publicidad</el-button>
      <span style="color:#909399;font-size:13px">Tamaño recomendado: 1200×460px · JPG / PNG / WebP</span>
    </div>

    <div class="banner-grid">
      <div v-for="b in banners" :key="b.id" class="banner-card">
        <div class="banner-img">
          <img :src="b.url" alt="Publicidad" />
          <div class="banner-status">
            <el-tag :type="b.is_active ? 'success' : 'info'" size="small">
              {{ b.is_active ? 'Publicado' : 'Oculto' }}
            </el-tag>
          </div>
        </div>
        <div class="banner-info">
          <div class="banner-meta">
            <span>Orden: {{ b.sort_order }}</span>
            <span v-if="b.link_url" class="banner-link">🔗 {{ b.link_url }}</span>
          </div>
          <div class="banner-actions">
            <el-button size="small" @click="openEdit(b)">Editar</el-button>
            <el-button size="small" :type="b.is_active ? 'warning' : 'success'" @click="toggleActive(b)">
              {{ b.is_active ? 'Ocultar' : 'Publicar' }}
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(b)">Eliminar</el-button>
          </div>
        </div>
      </div>
    </div>

    <el-empty v-if="!banners.length" description="No hay publicidades. ¡Subí la primera!" />

    <!-- Subir publicidad -->
    <el-dialog v-model="dialogVisible" title="Subir publicidad" width="480px" @close="resetForm">
      <el-form :model="form" label-width="110px">
        <el-form-item label="Imagen" required>
          <el-upload action="#" :auto-upload="false" :on-change="onFileChange" :show-file-list="false" accept="image/*">
            <div v-if="preview" class="upload-preview"><img :src="preview" /></div>
            <el-button v-else :icon="Upload">Seleccionar imagen</el-button>
          </el-upload>
          <div v-if="preview" style="margin-top:8px">
            <el-button size="small" @click="preview = ''; imageFile = null">Cambiar imagen</el-button>
          </div>
        </el-form-item>
        <el-form-item label="Enlace (opcional)">
          <el-input v-model="form.link_url" placeholder="URL al hacer clic en la publicidad" />
        </el-form-item>
        <el-form-item label="Orden">
          <el-input-number v-model="form.sort_order" :min="0" />
          <span style="margin-left:8px;color:#909399;font-size:12px">Menor número = más adelante</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancelar</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">Subir</el-button>
      </template>
    </el-dialog>

    <!-- Editar publicidad -->
    <el-dialog v-model="editVisible" title="Editar publicidad" width="400px">
      <el-form :model="editForm" label-width="110px">
        <el-form-item label="Enlace (opcional)">
          <el-input v-model="editForm.link_url" placeholder="Opcional" />
        </el-form-item>
        <el-form-item label="Orden">
          <el-input-number v-model="editForm.sort_order" :min="0" />
        </el-form-item>
        <el-form-item label="Estado">
          <el-switch v-model="editForm.is_active" active-text="Publicado" inactive-text="Oculto" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">Cancelar</el-button>
        <el-button type="primary" @click="handleEdit">Guardar</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus, Upload } from '@element-plus/icons-vue'
import request from '../utils/request'

const banners = ref([])
const dialogVisible = ref(false)
const editVisible = ref(false)
const saving = ref(false)
const preview = ref('')
const imageFile = ref(null)
const form = ref({ link_url: '', sort_order: 0 })
const editForm = ref({ id: null, link_url: '', sort_order: 0, is_active: true })

async function fetchBanners() { banners.value = await request.get('/api/banners/admin/all') }

function onFileChange(file) { imageFile.value = file.raw; preview.value = URL.createObjectURL(file.raw) }
function resetForm() { form.value = { link_url: '', sort_order: 0 }; preview.value = ''; imageFile.value = null }

async function handleSave() {
  if (!imageFile.value) return ElMessage.warning('Seleccioná una imagen')
  saving.value = true
  try {
    const fd = new FormData()
    fd.append('image', imageFile.value)
    if (form.value.link_url) fd.append('link_url', form.value.link_url)
    fd.append('sort_order', form.value.sort_order)
    await request.post('/api/banners', fd)
    ElMessage.success('¡Publicidad subida!')
    dialogVisible.value = false
    fetchBanners()
  } finally { saving.value = false }
}

function openEdit(b) {
  editForm.value = { id: b.id, link_url: b.link_url || '', sort_order: b.sort_order, is_active: b.is_active }
  editVisible.value = true
}

async function handleEdit() {
  const fd = new FormData()
  fd.append('link_url', editForm.value.link_url || '')
  fd.append('sort_order', editForm.value.sort_order)
  fd.append('is_active', editForm.value.is_active)
  await request.put(`/api/banners/${editForm.value.id}`, fd)
  ElMessage.success('¡Guardado!')
  editVisible.value = false
  fetchBanners()
}

async function toggleActive(b) {
  const fd = new FormData()
  fd.append('link_url', b.link_url || '')
  fd.append('sort_order', b.sort_order)
  fd.append('is_active', !b.is_active)
  await request.put(`/api/banners/${b.id}`, fd)
  fetchBanners()
}

async function handleDelete(b) {
  await ElMessageBox.confirm('¿Eliminar esta publicidad?', 'Confirmar', { type: 'warning' })
  await request.delete(`/api/banners/${b.id}`)
  ElMessage.success('Publicidad eliminada')
  fetchBanners()
}

onMounted(fetchBanners)
</script>

<style scoped>
.toolbar { display: flex; gap: 16px; align-items: center; margin-bottom: 20px; flex-wrap: wrap; }
.banner-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; }
.banner-card { background: #fff; border-radius: 10px; overflow: hidden; border: 1px solid #f0f0f0; }
.banner-img { position: relative; height: 160px; background: #f5f5f5; }
.banner-img img { width: 100%; height: 100%; object-fit: cover; }
.banner-status { position: absolute; top: 8px; right: 8px; }
.banner-info { padding: 12px; }
.banner-meta { font-size: 12px; color: #909399; margin-bottom: 10px; display: flex; gap: 12px; flex-wrap: wrap; }
.banner-link { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 200px; }
.banner-actions { display: flex; gap: 8px; }
.upload-preview img { width: 100%; max-height: 180px; object-fit: cover; border-radius: 6px; }
</style>
