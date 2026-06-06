<template>
  <div class="page-container">
    <el-card class="table-card" shadow="never">
      <template #header><span>评论管理</span></template>

      <el-form :model="searchForm" inline>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 140px">
            <el-option label="待审核" :value="0" />
            <el-option label="已通过" :value="1" />
            <el-option label="已拒绝" :value="-1" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchData">查询</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column prop="content" label="评论内容" min-width="250" show-overflow-tooltip />
        <el-table-column prop="newsTitle" label="所属新闻" width="200" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="时间" width="170" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.status !== 1" size="small" type="success"
              v-permission="'comment:approve'" @click="handleApprove(row.id)">通过</el-button>
            <el-popconfirm title="确认删除?" @confirm="handleDelete(row.id)">
              <template #reference>
                <el-button size="small" type="danger" v-permission="'comment:delete'">删除</el-button>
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
import { ref, reactive } from 'vue'
import { getCommentList, approveComment, deleteComment } from '@/api/comment'
import { ElMessage } from 'element-plus'

const loading = ref(false)
const tableData = ref([])

const searchForm = reactive({ status: null })
const pagination = reactive({ page: 1, pageSize: 10, total: 0 })

function statusLabel(s) {
  const map = { 0: '待审核', 1: '已通过', '-1': '已拒绝' }
  return map[s] || '未知'
}
function statusType(s) {
  const map = { 0: 'warning', 1: 'success', '-1': 'danger' }
  return map[s] || 'info'
}

async function fetchData() {
  loading.value = true
  try {
    const res = await getCommentList({
      page: pagination.page,
      pageSize: pagination.pageSize,
      status: searchForm.status
    })
    tableData.value = res.data.records
    pagination.total = res.data.total
  } finally { loading.value = false }
}

async function handleApprove(id) {
  await approveComment(id)
  ElMessage.success('审核通过')
  fetchData()
}

async function handleDelete(id) {
  await deleteComment(id)
  ElMessage.success('删除成功')
  fetchData()
}

fetchData()
</script>
