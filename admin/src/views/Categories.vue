<template>
  <div style="max-width:600px">
    <div class="toolbar">
      <el-button type="primary" :icon="Plus" @click="openCreate">Nueva categoría</el-button>
    </div>
    <el-table :data="categories" border stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="name" label="Nombre" />
      <el-table-column prop="sort_order" label="Orden" width="100" />
      <el-table-column label="Acciones" width="150">
        <template #default="{row}">
          <el-button size="small" @click="openEdit(row)">Editar</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">Eliminar</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editId ? 'Editar categoría' : 'Nueva categoría'" width="360px">
      <el-form :model="form" label-width="90px">
        <el-form-item label="Nombre" required><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="Orden"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">Cancelar</el-button>
        <el-button type="primary" @click="handleSave">Guardar</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import request from '../utils/request'

const categories = ref([])
const dialogVisible = ref(false)
const editId = ref(null)
const form = ref({ name: '', sort_order: 0 })

async function fetchCategories() { categories.value = await request.get('/api/categories') }

function openCreate() { editId.value = null; form.value = { name: '', sort_order: 0 }; dialogVisible.value = true }
function openEdit(c) { editId.value = c.id; form.value = { name: c.name, sort_order: c.sort_order }; dialogVisible.value = true }

async function handleSave() {
  if (!form.value.name) return ElMessage.warning('Ingresá el nombre de la categoría')
  if (editId.value) await request.put(`/api/categories/${editId.value}`, form.value)
  else await request.post('/api/categories', form.value)
  ElMessage.success('¡Guardado!')
  dialogVisible.value = false
  fetchCategories()
}

async function handleDelete(c) {
  await ElMessageBox.confirm(`¿Eliminar la categoría "${c.name}"?`, 'Confirmar', { type: 'warning' })
  await request.delete(`/api/categories/${c.id}`)
  ElMessage.success('Categoría eliminada')
  fetchCategories()
}

onMounted(fetchCategories)
</script>

<style scoped>
.toolbar { margin-bottom: 16px; }
</style>
