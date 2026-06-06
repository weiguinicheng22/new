<template>
  <div class="page-container">
    <el-card class="table-card" shadow="never">
      <template #header><span>操作日志</span></template>

      <el-form :model="searchForm" inline>
        <el-form-item label="操作模块">
          <el-select v-model="searchForm.module" placeholder="全部" clearable style="width: 140px">
            <el-option label="用户管理" value="user" />
            <el-option label="角色管理" value="role" />
            <el-option label="新闻管理" value="news" />
            <el-option label="分类管理" value="category" />
            <el-option label="评论管理" value="comment" />
            <el-option label="认证" value="auth" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作人">
          <el-input v-model="searchForm.username" placeholder="用户名" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="操作人" width="100" />
        <el-table-column prop="module" label="模块" width="100" />
        <el-table-column prop="action" label="操作" width="100" />
        <el-table-column prop="ip" label="IP" width="140" />
        <el-table-column prop="costTime" label="耗时(ms)" width="80" />
        <el-table-column prop="createTime" label="时间" width="170" />
        <el-table-column label="详情" width="60">
          <template #default="{ row }">
            <el-popover placement="left" width="400" trigger="click">
              <template #reference>
                <el-button size="small" link>查看</el-button>
              </template>
              <div>
                <p><strong>请求参数:</strong></p>
                <p style="word-break: break-all; font-size: 12px;">{{ row.requestParams || '无' }}</p>
                <p style="margin-top: 8px;"><strong>响应结果:</strong></p>
                <p style="word-break: break-all; font-size: 12px;">{{ row.responseResult || '无' }}</p>
                <p style="margin-top: 8px;"><strong>UA:</strong></p>
                <p style="word-break: break-all; font-size: 12px;">{{ row.userAgent || '无' }}</p>
              </div>
            </el-popover>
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
import { ref, reactive } from 'vue'
import { getAuditLogList } from '@/api/auditLog'

const loading = ref(false)
const tableData = ref([])

const searchForm = reactive({
  module: '',
  username: ''
})

const pagination = reactive({
  page: 1, pageSize: 10, total: 0
})

async function fetchData() {
  loading.value = true
  try {
    const res = await getAuditLogList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      ...searchForm
    })
    tableData.value = res.data.records
    pagination.total = res.data.total
  } finally { loading.value = false }
}

fetchData()
</script>
