import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: 'http://192.168.0.109:8001',
  timeout: 10000
})

request.interceptors.response.use(
  res => res.data,
  err => {
    ElMessage.error(err.response?.data?.detail || '请求失败')
    return Promise.reject(err)
  }
)

export default request
