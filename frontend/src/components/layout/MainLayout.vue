<template>
  <el-container style="height: 100%">
    <el-aside :width="sidebarCollapsed ? '64px' : '220px'" class="app-aside">
      <Sidebar />
    </el-aside>
    <el-container>
      <el-header height="56px" class="app-header">
        <Header />
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useAppStore } from '@/stores/app'
import Sidebar from './Sidebar.vue'
import Header from './Header.vue'

const appStore = useAppStore()
const sidebarCollapsed = computed(() => appStore.sidebarCollapsed)
</script>

<style lang="scss" scoped>
.app-aside {
  background: linear-gradient(180deg, #1e1b4b 0%, #312e81 100%);
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
}

.app-header {
  background: #fff;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
  display: flex;
  align-items: center;
  padding: 0 24px;
  z-index: 10;
  position: relative;
}

.app-main {
  background: var(--color-bg);
  min-height: calc(100vh - 56px);
  overflow-y: auto;
}
</style>
