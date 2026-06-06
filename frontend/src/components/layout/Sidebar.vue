<template>
  <div class="sidebar-container">
    <div class="sidebar-logo">
      <span v-if="!collapsed">新闻管理系统</span>
      <span v-else>新闻</span>
    </div>
    <el-menu
      :default-active="activeMenu"
      :collapse="collapsed"
      :collapse-transition="false"
      background-color="transparent"
      text-color="#a5b4fc"
      active-text-color="#e0e7ff"
      router
    >
      <el-menu-item v-if="hasPerm('system')" index="/dashboard">
        <el-icon><Odometer /></el-icon>
        <template #title>仪表盘</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('news:page')" index="/news">
        <el-icon><Document /></el-icon>
        <template #title>新闻管理</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('category:page')" index="/category">
        <el-icon><Grid /></el-icon>
        <template #title>分类管理</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('user:page')" index="/user">
        <el-icon><User /></el-icon>
        <template #title>用户管理</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('role:page')" index="/role">
        <el-icon><Lock /></el-icon>
        <template #title>角色管理</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('comment:page')" index="/comment">
        <el-icon><ChatLineSquare /></el-icon>
        <template #title>评论管理</template>
      </el-menu-item>
      <el-menu-item v-if="hasPerm('audit:page')" index="/audit">
        <el-icon><DocumentChecked /></el-icon>
        <template #title>操作日志</template>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const appStore = useAppStore()
const userStore = useUserStore()
const collapsed = computed(() => appStore.sidebarCollapsed)

const activeMenu = computed(() => {
  if (route.path.startsWith('/news')) return '/news'
  if (route.path.startsWith('/user')) return '/user'
  return route.path
})

function hasPerm(permission) {
  return userStore.hasPermission(permission)
}
</script>

<style lang="scss" scoped>
.sidebar-logo {
  height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #e0e7ff;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.05em;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(255, 255, 255, 0.03);
}

.el-menu {
  border-right: none;

  :deep(.el-menu-item) {
    margin: 4px 8px;
    border-radius: 0.5rem;
    transition: all 0.2s ease;

    &:hover {
      background-color: rgba(255, 255, 255, 0.08) !important;
    }

    &.is-active {
      background: linear-gradient(135deg, rgba(99,102,241,0.35), rgba(139,92,246,0.3)) !important;
      border-left: 3px solid #818cf8;
      color: #e0e7ff !important;
    }
  }
}
</style>
