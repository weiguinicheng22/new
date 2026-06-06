<template>
  <div class="page-container">
    <el-card class="search-card" shadow="never">
      <el-form :model="searchForm" inline>
        <el-form-item label="关键字">
          <el-input v-model="searchForm.keyword" placeholder="标题/作者" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 140px">
            <el-option label="草稿" value="draft" />
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
            <el-option label="已发布" value="published" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="searchForm.categoryId" placeholder="全部分类" clearable style="width: 160px">
            <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="table-card" shadow="never">
      <template #header>
        <div class="flex-between">
          <span>新闻列表</span>
          <el-button type="primary" v-permission="'news:create'" @click="$router.push('/news/create')">
            创建新闻
          </el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="categoryName" label="分类" width="100" />
        <el-table-column prop="authorName" label="作者" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="viewCount" label="浏览量" width="80" />
        <el-table-column prop="isTop" label="置顶" width="60">
          <template #default="{ row }">
            <el-tag v-if="row.isTop" type="danger" size="small">是</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="创建时间" width="170" />
        <el-table-column label="操作" width="240" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="$router.push(`/news/${row.id}`)">查看</el-button>
            <el-button size="small" v-permission="'news:update'" @click="$router.push(`/news/${row.id}/edit`)">编辑</el-button>
            <el-button v-if="row.status === 'draft' || row.status === 'rejected'" size="small" type="warning" v-permission="'news:update'" @click="handleSubmit(row)">提交审核</el-button>
            <el-button v-if="row.status === 'pending'" size="small" type="success" v-permission="'news:approve'" @click="handleApprove(row)">通过</el-button>
            <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger" v-permission="'news:delete'">删除</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div style="margin-top: 16px; text-align: right">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getNewsList, deleteNews, approveNews, submitNews } from '@/api/news'
import { getAllCategories } from '@/api/category'
import { ElMessage } from 'element-plus'

const route = useRoute()

const loading = ref(false)
const tableData = ref([])
const categories = ref([])

const searchForm = reactive({
  keyword: '',
  status: '',
  categoryId: null
})

const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

const statusMap = {
  draft: '草稿',
  pending: '待审核',
  approved: '已通过',
  rejected: '已驳回',
  published: '已发布'
}

function statusLabel(s) { return statusMap[s] || s }
function statusType(s) {
  const map = { draft: 'info', pending: 'warning', approved: 'success', rejected: 'danger', published: '' }
  return map[s] || 'info'
}

async function fetchData() {
  loading.value = true
  try {
    const res = await getNewsList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      ...searchForm
    })
    tableData.value = res.data.records
    pagination.total = res.data.total
  } finally {
    loading.value = false
  }
}

function resetSearch() {
  searchForm.keyword = ''
  searchForm.status = ''
  searchForm.categoryId = null
  fetchData()
}

async function handleDelete(id) {
  await deleteNews(id)
  ElMessage.success('删除成功')
  fetchData()
}

async function handleApprove(row) {
  await approveNews(row.id, {})
  ElMessage.success('审核通过')
  fetchData()
}

async function handleSubmit(row) {
  await submitNews(row.id)
  ElMessage.success('已提交审核')
  fetchData()
}

onMounted(async () => {
  if (route.query.status) searchForm.status = route.query.status
  if (route.query.categoryId) searchForm.categoryId = Number(route.query.categoryId)
  fetchData()
  try {
    const res = await getAllCategories()
    categories.value = res.data
  } catch (e) { /* ignore */ }
})
</script>
