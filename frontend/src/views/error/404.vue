<template>
  <div class="error-page">
    <h1>404</h1>
    <p>页面未找到</p>
    <div class="error-actions">
      <el-button type="primary" @click="$router.push('/dashboard')">返回首页</el-button>
      <el-button @click="handleLogout">退出登录</el-button>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

function handleLogout() {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.error-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
}
.error-page h1 { font-size: 72px; color: #409eff; margin-bottom: 16px; }
.error-page p { font-size: 18px; color: #909399; margin-bottom: 24px; }
.error-actions { display: flex; gap: 12px; }
</style>
