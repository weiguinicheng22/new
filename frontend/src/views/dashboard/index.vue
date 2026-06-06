<template>
  <div class="page-container">
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" v-for="stat in stats" :key="stat.label">
        <el-card class="stat-card" shadow="hover" @click="handleStatClick(stat)">
          <div class="stat-content">
            <div>
              <div class="stat-label">{{ stat.label }}</div>
              <div class="stat-value">{{ stat.value }}</div>
            </div>
            <el-icon :size="48" :color="stat.color">
              <component :is="stat.icon" />
            </el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="16">
        <el-card shadow="never">
          <template #header><span>新闻发布趋势</span></template>
          <LineChart :data="trendData" height="350px" />
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="never">
          <template #header><span>分类占比</span></template>
          <PieChart :data="categoryData" height="350px" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="24">
        <el-card shadow="never">
          <template #header><span>最新评论</span></template>
          <el-table :data="recentComments" style="width: 100%" v-loading="loading">
            <el-table-column prop="username" label="用户" width="120" />
            <el-table-column prop="content" label="评论内容" show-overflow-tooltip />
            <el-table-column prop="newsTitle" label="所属新闻" width="200" show-overflow-tooltip />
            <el-table-column prop="createTime" label="时间" width="180" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getDashboardStats } from '@/api/dashboard'
import LineChart from '@/components/charts/LineChart.vue'
import PieChart from '@/components/charts/PieChart.vue'

const router = useRouter()

const loading = ref(false)

const stats = ref([
  { label: '新闻总数', value: 0, icon: 'Document', color: '#409EFF' },
  { label: '今日发布', value: 0, icon: 'Edit', color: '#67C23A' },
  { label: '待审核', value: 0, icon: 'Clock', color: '#E6A23C' },
  { label: '用户数', value: 0, icon: 'User', color: '#F56C6C' }
])

const trendData = ref({
  xAxis: [],
  series: [{ name: '发布数', data: [] }]
})

const categoryData = ref([])
const recentComments = ref([])

function handleStatClick(stat) {
  const routeMap = {
    '新闻总数': '/news',
    '今日发布': '/news?status=published',
    '待审核': '/news?status=pending',
    '用户数': '/user'
  }
  const target = routeMap[stat.label]
  if (target) router.push(target)
}

onMounted(async () => {
  loading.value = true
  try {
    const res = await getDashboardStats()
    const d = res.data
    stats.value = [
      { label: '新闻总数', value: d.totalNews, icon: 'Document', color: '#409EFF' },
      { label: '今日发布', value: d.todayNews, icon: 'Edit', color: '#67C23A' },
      { label: '待审核', value: d.pendingNews, icon: 'Clock', color: '#E6A23C' },
      { label: '用户数', value: d.totalUsers, icon: 'User', color: '#F56C6C' }
    ]
    if (d.trend && d.trend.length > 0) {
      trendData.value = {
        xAxis: d.trend.map(t => t.d),
        series: [{ name: '发布数', data: d.trend.map(t => t.cnt) }]
      }
    }
    if (d.categoryDistribution && d.categoryDistribution.length > 0) {
      categoryData.value = d.categoryDistribution.map(c => ({ name: c.name, value: c.cnt }))
    }
    recentComments.value = d.recentComments || []
  } catch (e) {
    console.error('获取仪表盘数据失败', e)
  } finally {
    loading.value = false
  }
})
</script>

<style lang="scss" scoped>
.stats-row {
  .stat-card {
    cursor: pointer;
    transition: all 0.25s ease;
    border: none;
    position: relative;
    overflow: hidden;

    &::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 4px;
      height: 100%;
      opacity: 0;
      transition: opacity 0.25s ease;
    }

    &:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1) !important;

      &::before {
        opacity: 1;
      }
    }

    &:active {
      transform: translateY(0);
    }

    .stat-content {
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .stat-label {
      font-size: 13px;
      color: var(--color-text-secondary);
      margin-bottom: 8px;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.025em;
    }

    .stat-value {
      font-size: 32px;
      font-weight: 700;
      color: var(--color-text);
      letter-spacing: -0.02em;
      line-height: 1;
    }
  }
}
</style>
