<template>
  <div style="max-width:560px">
    <div class="page-title">Redes sociales</div>
    <p style="color:#909399;font-size:13px;margin-bottom:24px">Una vez configurados, los íconos de redes sociales aparecerán en el pie de página del sitio.</p>
    <el-form :model="form" label-width="130px" v-loading="loading">
      <el-form-item label="TikTok">
        <el-input v-model="form.tiktok_url" placeholder="https://www.tiktok.com/@tunombre" clearable>
          <template #prefix><span style="font-size:16px">🎵</span></template>
        </el-input>
      </el-form-item>
      <el-form-item label="Facebook">
        <el-input v-model="form.facebook_url" placeholder="https://www.facebook.com/tupagina" clearable>
          <template #prefix><span style="font-size:16px">📘</span></template>
        </el-input>
      </el-form-item>
      <el-form-item label="Instagram">
        <el-input v-model="form.instagram_url" placeholder="https://www.instagram.com/tunombre" clearable>
          <template #prefix><span style="font-size:16px">📸</span></template>
        </el-input>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="saving" @click="handleSave">Guardar</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '../utils/request'
const form = ref({ tiktok_url: '', facebook_url: '', instagram_url: '' })
const loading = ref(true)
const saving = ref(false)
onMounted(async () => {
  try { const d = await request.get('/api/settings'); form.value.tiktok_url = d.tiktok_url || ''; form.value.facebook_url = d.facebook_url || ''; form.value.instagram_url = d.instagram_url || '' }
  finally { loading.value = false }
})
async function handleSave() {
  saving.value = true
  try { await request.put('/api/settings', form.value); ElMessage.success('¡Guardado!') }
  finally { saving.value = false }
}
</script>
<style scoped>
.page-title { font-size: 20px; font-weight: 700; color: #303133; margin-bottom: 8px; }
</style>
